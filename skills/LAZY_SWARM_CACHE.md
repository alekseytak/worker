# Lazy Swarm + Redis-кэш

Две меры экономии сверх eco-режима. Обе работают до того, как задача дойдёт до модели.

## Verified project routing update (2026-08-18)

Для `/Users/kovganovaekaterirna/2D_flat_DeCo` штатный путь lazy swarm использует `kilo-free` и free models `cohere/north-mini-code:free` / `nvidia/nemotron-3-super-120b-a12b:free`. `~/.config/jcode/kilo-free.env` загружается до дочернего `jcode` процесса; ручной запуск без source env даёт `KILO_API_KEY not found in environment`. Kilo Gateway может вернуть metadata `provider=openrouter`, но это внутренний transport Kilo, не доказательство прямого `OPENROUTER_API_KEY`.

Проверено: `kem_lazy_swarm.py demo` = 4 однозначных маршрута + 1 задача координатору; реальный Kilo smoke = `KILO_SMOKE_OK`. Provider failures при delegated free review считать blocker, а не PASS.


Раньше `buzz_swarm_init.sh` поднимал 4 агента сразу, и они висели независимо от нагрузки. Теперь координатор держит реестр глаголов и поднимает только того, кто нужен под конкретную задачу. Пустой рой не стоит ничего.

Реестр `VERBS`:

| Глагол | Октава | Модель | Эскалация | Канал |
|---|---|---|---|---|
| извлекать | 1 | eco-work (haiku) | octave-3 | #data-intake |
| проверять | 4 | eco-think (sonnet-5) | octave-4 (opus-4.6) | #policy-gate |
| исследовать | 5 | eco-think (sonnet-5) | octave-5 (opus-4.7) | #research-hub |
| распознавать | 6 | eco-work (haiku) | octave-6 (opus-4.8) | #research-hub |

Маршрутизация идёт по ключевым словам (`ROUTING_HINTS`), без обращения к модели: выбор исполнителя не должен сам стоить денег. Если совпадений нет или счёт по глаголам равный, `route()` возвращает `None` и решение остаётся за координатором. Это осознанно: угадывать глагол хуже, чем признать неопределённость.

```bash
python3 kem_lazy_swarm.py demo             # показать маршрутизацию, ничего не поднимая
python3 kem_lazy_swarm.py "распарси логи"   # поднять нужного агента
```

Эскалация в opus только через `escalate(task, verb)` — когда eco-агент вернул confidence ниже 0.9 или упёрся в этический edge case.

## 2. Redis-кэш (`kem_cache.py`)

Ключ = sha256 от `(model, prompt, context, verb)`. Глагол входит в хэш: один и тот же текст под разными глаголами — это разные акты, и путать их ответы нельзя.

```python
from kem_cache import get_cache
cache = get_cache()
result = cache.call("opus-4.6", prompt, fn=вызов_модели, verb="проверять")
result.hit        # True → модель не вызывалась
result.saved_usd  # оценка сэкономленного
cache.stats()     # {'hits': .., 'misses': .., 'hit_rate': .., 'saved_usd': ..}
```

TTL 24 часа, тот же Redis, что у Buzz relay (localhost:6379). Если Redis недоступен, кэш становится no-op и вызовы просто идут насквозь — падать из-за кэша нельзя.

`LazySwarm.dispatch()` проверяет кэш **до** спавна: повтор задачи не поднимает агента вообще.

## Проверено

- `python3 kem_cache.py` — второй одинаковый вызов не дошёл до модели (1 обращение на 2 вызова)
- разные глаголы при одинаковом тексте дают разные ключи (2 обращения на 3 вызова)
- `python3 kem_lazy_swarm.py demo` — 4 задачи разведены по глаголам, размытая формулировка ушла на координатора
- повтор задачи в `dispatch()` закрылся кэшем без спавна

## Порядок экономии

1. Кэш (0 токенов при попадании)
2. Роутер на ключевых словах (0 токенов на выбор исполнителя)
3. Eco-модели: haiku/sonnet-5 вместо opus
4. Эскалация в opus — только по факту низкого доверия
