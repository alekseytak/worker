# HANDOFF: Lazy Swarm + Redis-кэш + Desktop

**Дата:** 2026-08-11 (15:03 MSK)  
**Сессия:** продолжение работы над Buzz + КЭМ ГЛАГОЛЫ + октавы + эконом-режим

---

## Выполнено

### 1. **Redis-кэш** (`kem_cache.py`, 233 строки)
Перед каждым вызовом модели проверяем sha256-хэш от `(model, prompt, context, verb)`.
- HIT → возврат без запроса, 0 токенов
- MISS → вызов модели, запись с TTL 24h
- Разные глаголы дают разные ключи (один текст под двумя глаголами — два разных акта)
- No-op если Redis недоступен (падать из-за кэша нельзя)
- `cache.stats()` → hits, misses, hit_rate, saved_usd

Проверено: второй вызов с теми же параметрами не дошёл до модели, третий с другим глаголом прошёл.

### 2. **Lazy Swarm** (`kem_lazy_swarm.py`, 319 строк)
Вместо 4 постоянно живых агентов координатор держит реестр и поднимает только того, кто нужен под задачу. Пустой рой не стоит ничего.

Маршрутизация по ключевым словам (`ROUTING_HINTS`), без обращения к модели. Если роутер не уверен, возвращает `ok=False` и решение за координатором. Эскалация в opus только через `escalate(task, verb)` по факту `confidence < 0.9`.

Реестр глаголов:
| Глагол | Модель | Эскалация | Канал |
|---|---|---|---|
| извлекать | eco-work (haiku) | octave-3 | #data-intake |
| проверять | eco-think (sonnet-5) | octave-4 (opus-4.6) | #policy-gate |
| исследовать | eco-think (sonnet-5) | octave-5 (opus-4.7) | #research-hub |
| распознавать | eco-work (haiku) | octave-6 (opus-4.8) | #research-hub |

`dispatch()` проверяет кэш до спавна: повтор задачи не поднимает агента вообще.

Проверено: `python3 kem_lazy_swarm.py demo` — 4 из 5 задач разведены по глаголам, размытая формулировка ушла на координатора.

### 3. **Эконом-профили jcode** (`~/.jcode/config.toml`)
Добавлены `[model.eco-work]` (haiku-4.5) и `[model.eco-think]` (sonnet-5). Рой теперь работает на них. Старый `buzz_swarm_init.sh` переписан: все 4 агента теперь в eco, opus поднимается только при эскалации.

### 4. **pnpm-shim через corepack** (`~/bin/pnpm`)
Hermit-пакет pnpm-11.4.0 сломан (no source provided). Написал обёртку через corepack, который ставится вместе с hermit node: `exec corepack pnpm "$@"`.

### 5. **Desktop (Tauri) — в процессе** (фон, task_id 545740r7cp)
Запустил `just desktop-standalone` — компилируются 6 sidecar-бинарников (buzz-acp, buzz-agent, buzz-backend-kubernetes, buzz-dev-mcp, git-credential-nostr, buzz-cli) + само Tauri-приложение. Все sidecars готовы (223 МБ), идёт компиляция основного таска (rustc активен).

Relay (`ws://localhost:3000`) уже работает, MinIO :9000, Redis :6379, Postgres :5432 — всё поднято. Desktop подключится к ним.

---

## Коммиты (~/worker)

12 впереди origin/master (не пушили):
- `26a3f12` документация: LAZY_SWARM_CACHE.md
- `6330c7f` Redis-кэш + lazy swarm с маршрутизацией
- `534d391` HANDOFF_2026-08-11.md (первый)
- `798d9a7` ECO_MODE.md
- `62ccfc8` buzz_swarm_init.sh eco
- `ca12a68` BUZZ_SWARM_INTEGRATION.md
- `30a9500` октавы Буданова + jcode config
- `06bed00` needle POC
- `ff14801`+`ddb56b6` unda_kem_materials_lab
- `17c9274` KEM_GLAGOLY_COMPLETE.md

---

## Что дальше

1. **Дождаться desktop** (компилируется 51 мин, ещё идёт). После успешной сборки откроется окно Tauri, попросит community ID.

2. **Подключиться к локальному relay:**
   - В UI указать `ws://localhost:3000`
   - Community ID можно узнать: `grep 'Deployment community ensured' ~/buzz/relay.log | grep -oE '[0-9a-f-]{36}'`

3. **Создать каналы:** #data-intake, #policy-gate, #research-hub (через UI или API).

4. **Тест lazy swarm:**
   ```bash
   cd ~/worker
   python3 kem_lazy_swarm.py "изучи числа Бетти в persistence diagram"
   # Должен поднять только "исследовать (O5)" на eco-think
   ```

5. **Статистика кэша:**
   ```python
   from kem_cache import get_cache
   print(get_cache().stats())
   ```

6. **Push в GitHub:** `cd ~/worker && git push origin master` (12 коммитов).

---

## Траты оптимизированы

- **Кэш:** 0 токенов при попадании
- **Роутер на ключевых словах:** выбор исполнителя не стоит токенов
- **Eco-модели:** haiku/sonnet-5 вместо opus (экономия ~70%)
- **Lazy swarm:** агенты не висят постоянно, поднимаются только когда нужны
- **Эскалация в opus** только по факту confidence < 0.9 или edge case

---

**Текущий статус:** Buzz relay работает. Desktop компилируется. Kem-кэш и lazy swarm готовы к использованию.
