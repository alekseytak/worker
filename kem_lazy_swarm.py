#!/usr/bin/env python3
"""
KEM Lazy Swarm — агенты-глаголы поднимаются по требованию.

Вместо четырёх постоянно живых агентов координатор держит реестр глаголов
и спавнит того, кто нужен под конкретный акт. Пустой рой не тратит ничего.

Правило КЭМ: глаголы исполняют, KEM Core решает.
Здесь KEM Core — координатор (Октава 7).
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import time
from dataclasses import dataclass, field
from typing import Optional

WORKER = os.path.expanduser("~/worker")
KILO_ENV_FILE = os.path.expanduser("~/.config/jcode/kilo-free.env")


def _load_local_env(path: str) -> None:
    """Загрузить локальный env-файл для дочернего jcode процесса.

    Jcode знает env_file профиля, но subprocess получает только окружение
    родителя. Поэтому lazy swarm должен явно передать KILO_API_KEY дальше.
    Значения никогда не печатаются.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                if key and key not in os.environ:
                    os.environ[key] = value.strip().strip("'\"")
    except OSError:
        pass


_load_local_env(KILO_ENV_FILE)

# Порог доверия: ниже него результат уходит на эскалацию в октаву выше.
CONFIDENCE_FLOOR = 0.9

# ID каналов Buzz. Без них агент знает имя канала, но не может в него постить.
CHANNELS_FILE = os.path.join(WORKER, "buzz_channels.json")


def _load_channels() -> dict:
    try:
        with open(CHANNELS_FILE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


CHANNELS = _load_channels()


def channel_id(name: str) -> str:
    """ID канала по имени (с решёткой или без). Пустая строка, если не найден."""
    key = name.lstrip("#")
    return CHANNELS.get("channels", {}).get(key, {}).get("id", "")


@dataclass(frozen=True)
class VerbSpec:
    """Описание глагола: кто его исполняет и во что это обходится."""

    verb: str
    octave: int
    model: str          # eco-профиль для обычной работы
    escalation: str     # октава-профиль, куда эскалировать
    effort: str
    channel: str
    duty: str

    @property
    def label(self) -> str:
        return f"{self.verb} (O{self.octave})"


# Основные задачи координатора идут через основной провайдер и его ключ.
# Глаголы по умолчанию используют Kilo Gateway free, чтобы не расходовать
# основной лимит. Эскалация остаётся на основном провайдере.
PROVIDER_PROFILE = "claude-n-codex"
VERB_PROVIDER_PROFILE = "kilo-free"

# Free-модели Kilo Gateway для штатного пути. Основной провайдер
# используется только для эскалации и финальной проверки.
ECO_WORK = "kilo/cohere/north-mini-code:free"   # рутина, O1
ECO_THINK = "kilo/nvidia/nemotron-3-super-120b-a12b:free"  # аналитика, O3

# Явный бесплатный fallback Kilo Gateway. Автоматически не включается,
# чтобы координатор контролировал расход лимитов и качество.
FREE_PROVIDER_PROFILE = "kilo-free"
FREE_FALLBACK = "kilo-auto/free"

# Реестр глаголов. Модель по умолчанию — эконом; opus только через эскалацию.
VERBS: dict[str, VerbSpec] = {
    "извлекать": VerbSpec(
        verb="извлекать",
        octave=1,
        model=ECO_WORK,
        escalation="gpt-5.5",
        effort="none",
        channel="#data-intake",
        duty="Парсинг входящих данных в structured JSON, извлечение сущностей. "
        "Не решаешь, только извлекаешь.",
    ),
    "проверять": VerbSpec(
        verb="проверять",
        octave=4,
        model=ECO_THINK,
        escalation="gpt-5.6-luna",
        effort="low",
        channel="#policy-gate",
        duty="Проверка действий против Verb Policy Matrix, security-гейт. "
        "DENY-capable. Компетенция не равна полномочию.",
    ),
    "исследовать": VerbSpec(
        verb="исследовать",
        octave=5,
        model=ECO_THINK,
        escalation="gpt-5.6-sol",
        effort="medium",
        channel="#research-hub",
        duty="Deep research, анализ TDA-результатов (числа Бетти, persistence). "
        "Обязателен trace вывода.",
    ),
    "распознавать": VerbSpec(
        verb="распознавать",
        octave=6,
        model=ECO_WORK,
        escalation="gpt-5.6-terra",
        effort="low",
        channel="#research-hub",
        duty="Поиск паттернов в betti-профилях, мониторинг K_erg, "
        "сигнал о локальных оптимумах.",
    ),
}

# Признаки, по которым задача относится к глаголу. Дешёвый роутер:
# сначала пробуем ключевые слова, модель для выбора глагола не тратим.
ROUTING_HINTS: dict[str, tuple[str, ...]] = {
    "извлекать": (
        "парси", "распарс", "извлеки", "извлеч", "вытащи", "json", "логи",
        "структурируй", "сущност", "распарси",
    ),
    "проверять": (
        "провер", "валидир", "безопасн", "политик", "права", "доступ", "аудит",
        "этичн", "разреш", "допустим",
    ),
    "исследовать": (
        "исследу", "изучи", "разбер", "сравни", "tda", "бетти", "betti",
        "persistence", "теори", "научн", "гипотез",
    ),
    "распознавать": (
        "паттерн", "закономерн", "тренд", "аномали", "оптимиз", "k_erg",
        "застря", "плато", "профил",
    ),
}


def route(task: str) -> Optional[VerbSpec]:
    """Подобрать глагол под задачу по ключевым словам.

    Возвращает None, если ни один глагол явно не подходит: тогда решение
    остаётся за координатором, а не угадывается роутером.
    """
    text = task.lower()
    scores: dict[str, int] = {}
    for verb, hints in ROUTING_HINTS.items():
        hit = sum(1 for h in hints if h in text)
        if hit:
            scores[verb] = hit

    if not scores:
        return None

    best = max(scores, key=lambda v: scores[v])
    # Ничья означает неоднозначность: пусть решает координатор.
    top = [v for v, s in scores.items() if s == scores[best]]
    if len(top) > 1:
        return None
    return VERBS[best]


def build_prompt(spec: VerbSpec, task: str) -> str:
    """Промпт агента-глагола. Короткий: длинный системный текст на каждом
    спавне — это тоже деньги."""
    cid = channel_id(spec.channel)
    post = ""
    if cid:
        post = f"""
Отчитаться в канал:
  cd ~/buzz && BUZZ_RELAY_URL=http://localhost:3000 \\
  BUZZ_PRIVATE_KEY=3dbaebadb5dfd777ff25149ee230d907a15a9e1294b40b830661e65bb42f6c03 \\
  ./target/debug/buzz messages send --channel {cid} --content "<твой отчёт>"
"""

    return f"""ГЛАГОЛ: {spec.verb} (Октава {spec.octave})
Канал Buzz: {spec.channel}

Обязанность: {spec.duty}

ЗАДАЧА: {task}

Правила КЭМ:
- Логируй акт как V = <S, a, O, D, C, R, T, P>
- Порог доверия {CONFIDENCE_FLOOR}: ниже — не решай сам, верни на эскалацию
- Компетенция не равна полномочию
{post}
Ответ верни как JSON: {{"result": ..., "confidence": 0.0-1.0, "trace": [...]}}
Контекст при необходимости: {WORKER}/KEM_GLAGOLY_COMPLETE.md"""


@dataclass
class SpawnRecord:
    """Что было поднято и зачем."""

    verb: str
    model: str
    task: str
    dry_run: bool
    at: float = field(default_factory=time.time)
    command: str = ""
    ok: bool = True
    detail: str = ""


class LazySwarm:
    """Координатор. Держит реестр, поднимает агента только под конкретную задачу."""

    def __init__(self, dry_run: bool = False, use_cache: bool = True):
        self.dry_run = dry_run
        self.history: list[SpawnRecord] = []
        self.cache = None
        if use_cache:
            try:
                from kem_cache import get_cache

                self.cache = get_cache()
            except Exception:
                self.cache = None

    def dispatch(self, task: str, verb: Optional[str] = None) -> SpawnRecord:
        """Поднять нужного агента под задачу.

        verb задаётся явно, либо подбирается роутером. Если роутер не уверен,
        возвращаем запись с ok=False: решение за координатором.
        """
        spec = VERBS.get(verb) if verb else route(task)
        if spec is None:
            record = SpawnRecord(
                verb=verb or "?",
                model="-",
                task=task,
                dry_run=self.dry_run,
                ok=False,
                detail="глагол не определён однозначно, нужно решение координатора",
            )
            self.history.append(record)
            return record

        # Кэш проверяем до спавна: повтор задачи не стоит ничего.
        if self.cache is not None and self.cache.available:
            from kem_cache import cache_key

            key = cache_key(spec.model, task, verb=spec.verb)
            cached = self.cache.get(key)
            if cached is not None:
                record = SpawnRecord(
                    verb=spec.verb,
                    model=spec.model,
                    task=task,
                    dry_run=self.dry_run,
                    ok=True,
                    detail="взято из кэша, агент не поднимался",
                )
                self.history.append(record)
                return record

        return self._spawn(spec, task)

    def _spawn(self, spec: VerbSpec, task: str, model: Optional[str] = None) -> SpawnRecord:
        model = model or spec.model
        provider_profile = VERB_PROVIDER_PROFILE
        # Fallback не включается автоматически: он требует явного флага и
        # ключа в окружении, чтобы не тратить лимит OpenRouter неожиданно.
        if model in {FREE_FALLBACK, ECO_WORK, ECO_THINK} or model.startswith("kilo/"):
            provider_profile = FREE_PROVIDER_PROFILE
        elif model == spec.escalation:
            provider_profile = PROVIDER_PROFILE
        prompt = build_prompt(spec, task)
        # jcode run исполняет один акт и выходит. Постоянно живой агент не нужен:
        # глагол отработал, отчитался в канал, освободил ресурсы.
        argv = [
            "jcode", "run",
            "--provider", "openai-compatible",
            "--provider-profile", provider_profile,
            "--model", model,
            "-C", WORKER,
            prompt,
        ]
        printable = " ".join(shlex.quote(a) for a in argv)

        record = SpawnRecord(
            verb=spec.verb,
            model=model,
            task=task,
            dry_run=self.dry_run,
            command=printable,
        )

        if self.dry_run:
            record.detail = "dry-run, ничего не запускалось"
            self.history.append(record)
            return record

        try:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=600)
            record.ok = proc.returncode == 0
            record.detail = (proc.stdout or proc.stderr or "").strip()[:400]
        except FileNotFoundError:
            record.ok = False
            record.detail = "jcode не найден в PATH"
        except subprocess.TimeoutExpired:
            record.ok = False
            record.detail = "таймаут спавна"

        self.history.append(record)
        return record

    def escalate(self, task: str, verb: str) -> SpawnRecord:
        """Поднять тот же глагол на дорогой октаве. Только когда eco-агент
        вернул confidence ниже порога или упёрся в edge case."""
        spec = VERBS[verb]
        return self._spawn(spec, task, model=spec.escalation)

    def free_fallback(self, task: str, verb: str) -> SpawnRecord:
        """Явно запустить одну задачу на OpenRouter free-модели.

        Метод намеренно не вызывается из ``dispatch`` автоматически. Это
        защищает лимит OpenRouter и оставляет решение о fallback координатору.
        """
        if not os.environ.get("OPENROUTER_API_KEY"):
            record = SpawnRecord(
                verb=verb,
                model=FREE_FALLBACK,
                task=task,
                dry_run=self.dry_run,
                ok=False,
                detail="KILO_API_KEY отсутствует, free fallback не запускался",
            )
            self.history.append(record)
            return record
        spec = VERBS.get(verb)
        if spec is None:
            record = SpawnRecord(
                verb=verb,
                model=FREE_FALLBACK,
                task=task,
                dry_run=self.dry_run,
                ok=False,
                detail="неизвестный глагол для free fallback",
            )
            self.history.append(record)
            return record
        return self._spawn(spec, task, model=FREE_FALLBACK)

    def report(self) -> dict:
        """Что происходило: сколько спавнов, сколько сэкономлено кэшем."""
        spawned = [r for r in self.history if "кэш" not in r.detail and r.ok]
        from_cache = [r for r in self.history if "кэш" in r.detail]
        unresolved = [r for r in self.history if not r.ok]

        data = {
            "всего задач": len(self.history),
            "поднято агентов": len(spawned),
            "закрыто кэшем": len(from_cache),
            "требует координатора": len(unresolved),
        }
        if self.cache is not None:
            data["кэш"] = self.cache.stats()
        return data


def _demo() -> None:
    """Показать маршрутизацию без реальных спавнов."""
    swarm = LazySwarm(dry_run=True)
    tasks = [
        "распарси логи relay и извлеки коды ошибок",
        "проверь, есть ли у агента права на запись в прод",
        "изучи persistence diagram и объясни числа Бетти",
        "найди паттерн в betti-профилях за неделю",
        "сделай что-нибудь полезное",
    ]

    print("=== Lazy Swarm: маршрутизация ===\n")
    for task in tasks:
        rec = swarm.dispatch(task)
        mark = "→" if rec.ok else "✗"
        print(f"{mark} {task[:48]:<50} {rec.verb:<14} {rec.model}")
        if not rec.ok:
            print(f"   {rec.detail}")

    print("\n=== Итог ===")
    for key, value in swarm.report().items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        _demo()
    elif len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        swarm = LazySwarm()
        rec = swarm.dispatch(task)
        print(json.dumps(rec.__dict__, ensure_ascii=False, indent=2, default=str))
    else:
        print("использование: kem_lazy_swarm.py demo | <задача>")
