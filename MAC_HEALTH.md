Чистка и анализ этого MacBook делаются через mole (`~/mole`), а не руками через `rm -rf`.

## Команды

```bash
cd ~/mole
./mole clean --dry-run     # посмотреть, что будет удалено
./mole clean               # почистить кэши и логи
./mole purge --dry-run     # артефакты сборки в проектах
./mole analyze             # карта занятого места
./bin/status-go --json     # снимок здоровья железа
```

`status` и `analyze` требуют Go-бинарников. Если пишет «Bundled status binary not found» — собрать: `cd ~/mole && make build`.

## Защита от удаления

Файл `~/.config/mole/whitelist`. Уже защищены:

- `~/Library/Caches/hermit` (599 МБ) — toolchain для сборки Buzz: node, cargo, just. Удаление означает долгую перекачку.
- `~/Library/Caches/buzz-desktop` — кэш работающего приложения.

После правки whitelist прогнать `./mole clean --dry-run` и убедиться, что путь исчез из `~/.config/mole/clean-list.txt`.

## Освобождено 2026-08-11

Диск был забит под ноль, buzz-desktop падал с `No space left on device`.

| Шаг | Освобождено |
|---|---|
| incremental-кэши компиляции (buzz + jcode) | ~9 ГБ |
| `~/worker/target/selfdev` и `target/release` | 6.3 ГБ |
| `mole clean` | 1.21 ГБ |
| `mole purge` | 1.14 ГБ |

Итого свободно 13 ГБ из 113. Рабочий бинарник jcode лежит в `~/.jcode/builds/current`, поэтому сборки в `~/worker/target` для его работы не нужны и удаляются безопасно.

## Что нашёл status-go

Железо: MacBook Air, Dual-Core i5, 8 ГБ RAM, macOS 12.7.4. Здоровье 71/100, «Battery Service Soon» — батарея просит обслуживания.

Главная причина тормозов не диск, а вот это:

- **swap 4.9 ГБ** при 8 ГБ RAM — система активно ходит на диск за памятью
- **load average 32** на двух ядрах: очередь в 16 раз длиннее, чем машина способна обработать
- **Qoder: 35 процессов, 71% CPU, ~1.8 ГБ RAM.** Он непрерывно опрашивает git (`git diff --numstat` в цикле), эти вызовы всплывают в топе с 42-69% CPU

Закрытие Qoder — самое действенное, что можно сделать для скорости этой машины. Сам не закрываю: это рабочий редактор, решение за хозяйкой.

Сборка Rust на двух ядрах при таком load идёт часами. Если Buzz надо пересобрать, разумнее сначала освободить CPU.
