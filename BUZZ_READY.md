# Buzz + рой глаголов: рабочее состояние

Обновлено: 2026-08-11, после перезагрузки машины.

## Что вписать в окно Buzz

```
Relay URL:    ws://localhost:3000
Community ID: 25b220a5-3e40-48bd-b6ef-9a2624cd814a
```

## Стек

Docker не используется: postgres и redis через brew, MinIO бинарником.

| Сервис | Порт | Состояние |
|---|---|---|
| PostgreSQL 14 (БД `buzz`, 53 таблицы) | 5432 | работает |
| Redis | 6379 | работает |
| MinIO (bucket `buzz-media`) | 9000, консоль 9001 | работает |
| buzz-relay | 3000, health 8080, metrics 9102 | работает, git A3 probe пройден |
| buzz-desktop (Tauri) | Vite из instance-env | окно открыто |

После перезагрузки поднимать одной командой:

```bash
~/worker/buzz_stack_up.sh          # идемпотентен, повторный запуск ничего не сломает
cd ~/buzz && just desktop-standalone
```

## Каналы

| Канал | ID | Глаголы |
|---|---|---|
| #data-intake | 25d349a3-882a-46bb-8641-c5a598880c29 | извлекать (О1) |
| #policy-gate | 7672b3b7-0335-4d4e-9de0-1837482e37b1 | проверять (О4) |
| #research-hub | 021f0f5d-2437-4573-830e-6101b2673c5e | исследовать (О5), распознавать (О6) |

ID лежат в `buzz_channels.json` и подставляются в промпт агента автоматически.

## Рой по требованию

```bash
cd ~/worker
python3 kem_lazy_swarm.py demo                    # маршрутизация без трат
python3 kem_lazy_swarm.py "извлеки уровни из лога" # поднять один глагол
```

Проверено живьём: задача ушла на глагол «извлекать», haiku-4.5 отработал за ~50 сек и отчитался в #data-intake в форме КЭМ (`ГЛАГОЛ извлекать (Окт.1, L1) | O=... RESULT: ...`).

Спавн идёт через `jcode run --provider openai-compatible --provider-profile claude-n-codex --model <имя>`. Секции `[model.eco-*]` в config.toml алиасами для `-m` не работают, поэтому в реестре стоят настоящие имена моделей: `haiku-4.5` для рутины, `sonnet-5` для аналитики. Эскалация в opus прописана в поле `escalation` и включается только при confidence < 0.9.

## Ключ API

Новый ключ `sk-myapi_JMPr...` прописан во всех секциях `~/.jcode/config.toml` (providers.claude-n-codex + 9 профилей октав и эконома). Проверен запросом к haiku-4.5: отвечает.

## Диск

Сборка Buzz и jcode заняла почти весь диск, приложение падало с `No space left on device`. Удалил incremental-кэши компиляции и неиспользуемые профили сборки jcode (`target/selfdev`, `target/release`) — свободно 11 ГБ. Рабочий бинарник jcode лежит в `~/.jcode/builds/current`, сборки в `target` для него не нужны.

## Ошибки в relay.log

21 ERROR `pool timed out while waiting for an open connection` — все относятся к моменту перезагрузки (17:57 и 18:14), когда Postgres был недоступен. После подъёма стека новых нет, Postgres держит 12 соединений из 100.
