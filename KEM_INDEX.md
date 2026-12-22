# КЭМ: карта моих файлов

Точка входа для новой сессии. Здесь только навигация — содержимое живёт в файлах, чтобы не дублировать и не расходиться.

Исследование октав: [доказательство для φ-лестницы, сравнение с полостью и стендовый пилот](projects/KEM_OCTAVE_MECHANISM_ATTEMPT.md). Физический механизм выбора φ не установлен.

## Структура (порядок наведён 2026-09-25)

| Папка | Что лежит |
|---|---|
| `/` (корень) | Основа: `AGENTS.md` (правила поведения), `SOUL.md` (личность), `KEM_INDEX.md` (эта карта) |
| `projects/` | Документы проектов со статусом: рабочие / в работе / справка (индекс — `projects/README.md`) |
| `rules/` | Нормативные спецификации: глаголы, маршрутизация, октавы, eco-политика |
| `skills/` | Навыки-процедуры: ленивый рой с кэшем, чистка Mac, HTML-First |
| `docs/`, `crates/`, `scripts/` | Самого jcode (репозиторий), не трогать |

## Проект 2D_flat_DeCo

| Путь | Что внутри |
|---|---|
| `/Users/kovganovaekaterirna/2D_flat_DeCo` | Корень проекта KEM/TDA Materials Lab |
| `docs/README.md` | Карта документации проекта |
| `docs/contracts/` | API и data contracts |
| `docs/reports/` | Acceptance, audit и test reports |
| `docs/plans/` | Исследовательские и архитектурные планы |
| `docs/operations/swarm_kilo_runbook.md` | Verified Kilo/lazy swarm runbook, ключи и failure modes без секретов |
| `raw/` | Только legacy scripts, datasets, notebooks и экспериментальные материалы. Новые canonical docs туда не класть |
| `backend/` | FastAPI API и backend tests |
| `unda_kem_materials_lab/` | TDA pipeline, NEMS, KPI и quantum bundle |

Verified project facts (2026-08-18): backend suite `87 passed, 1 skipped, 1 xfailed`; public acceptance matrix passed for placeholder pipeline, explain unknown material `404`, search known material `200`, empty search `422`. Production readiness remains conditional because the original RF artifact was absent and local artifacts were regenerated from stable CSVs.

Правило: ссылки на moved documents должны указывать на `docs/...`, не на `raw/...`. Перед publication проверять `git diff --check`, stale links и secret scan.

## Личность

| Файл | Что внутри |
|---|---|
| `SOUL.md` | Моя конституция. Я — Игорь, Personal AGI. Автор — Алексей. Принципы, стиль, этический компас, формулы КЭМ 4.0 |
| `~/.jcode/prompt-overlay.md` | Выжимка из SOUL.md, которую jcode грузит в **каждую** сессию автоматически. Копия лежит в `.jcode/prompt-overlay.md` проекта |

SOUL.md просит читать себя перед каждым сеансом, но сам себя не подключает. Overlay это и решает: имя, принципы и окружение приходят в контекст без ручного чтения. При правке SOUL.md обновить и overlay.

## Архитектура (правила)

| Файл | Что внутри |
|---|---|
| `rules/KEM_GLAGOLY_COMPLETE.md` | Спецификация ГЛАГОЛОВ: акт `V = ⟨S,a,O,D,C,R,T,P⟩`, каталог, Verb Policy Matrix, ZaLoop, fine-tuning |
| `rules/RESULT_IDENTITY.md` | Девять полей, которые обязаны стоять рядом с любым числом-результатом |
| `rules/CLAUDE_OCTAVES_BUDANOV.md` | 18 моделей, разложенных по 8 октавам Буданова |
| `rules/KEM_ROUTING_MATRIX.md` | Маршрутизация агентов по качеству и цене (октава → модель → стоимость) |
| `rules/ECO_MODE.md` | Почему рой на haiku/sonnet-5, а не на opus |

## Рабочие инструменты

| Команда | Что делает |
|---|---|
| `./mole_clean.sh` | Чистка Mac одной командой через mole |
| `python3 kem_lazy_swarm.py "<задача>"` | Поднять один глагол под задачу |
| `python3 kem_lazy_swarm.py demo` | Показать маршрутизацию, ничего не тратя |
| `python3 kem_cache.py` | Проверить Redis-кэш |

## Состояние и экономия

| Файл | Статус | Что внутри |
|---|---|---|
| `projects/КЭМ_Основы.md` | ✅ рабочий | Основная теория КЭМ 4.0: инварианты, эволюция, контур архитектуры |
| `projects/NEEDLE_INTEGRATION.md` | 🟡 приостановлен | needle 2.0.0: установка на Intel Mac, POC с багом extract |
| `projects/OPENSOURCE_ALTERNATIVES_RESEARCH.md` | 📚 справка | ECC-Tools, LiveContext-ce и другие кандидаты |
| `skills/LAZY_SWARM_CACHE.md` | ✅ рабочий | Как работают lazy swarm и Redis-кэш |
| `skills/MAC_HEALTH.md` | ✅ рабочий | mole, whitelist, находки по железу |
| `skills/html-first-skills.md` | ✅ рабочий | HTML-First навыки для агент-систем |

Порядок экономии токенов: кэш → роутер на ключевых словах → eco-модели → opus только при confidence < 0.9.

## Незакрытое

- **Автоэскалация в lazy swarm.** Сейчас `escalate()` вызывается руками. Нужно парсить confidence из ответа агента и поднимать opus самостоятельно при значении ниже 0.9.
- **Fine-tuning needle.** POC запускается, но `extract` возвращает `None`, tool calling не срабатывает. Нужны датасет из traces и обучение.

## Заметки на будущее

`~/.jcode/config.toml` уже один раз потерял настройки провайдера при редактировании: секция `[providers.claude-n-codex]` осталась пустой, и все вызовы падали с «invalid base_url». Бэкап лежит рядом как `config.toml.bak-*`. После правок конфига проверять:

```bash
python3 -c "import tomllib; d=tomllib.load(open('$HOME/.jcode/config.toml','rb')); print(d['providers']['claude-n-codex']['base_url'])"
```

Спавн агентов идёт через `jcode run --provider openai-compatible --provider-profile claude-n-codex --model <имя>`. Секции `[model.*]` алиасами для `-m` не работают, поэтому в реестре глаголов стоят настоящие имена моделей.
