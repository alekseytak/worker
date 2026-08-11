#!/usr/bin/env bash
# Чистка Mac одной командой: mole clean + purge.
# Whitelist (~/.config/mole/whitelist) защищает hermit и buzz-desktop.
set -uo pipefail

MOLE="$HOME/mole"
[[ -x "$MOLE/mole" ]] || { echo "mole не найден в $MOLE"; exit 1; }

before=$(df -g /System/Volumes/Data | tail -1 | awk '{print $4}')

cd "$MOLE" || exit 1
yes 2>/dev/null | ./mole clean 2>&1 | grep -E "Tracked cleanup|Cleanup complete" || true
yes 2>/dev/null | ./mole purge 2>&1 | grep -E "Space freed|Purge complete" || true

after=$(df -g /System/Volumes/Data | tail -1 | awk '{print $4}')

echo ""
echo "Диск: было ${before}G → стало ${after}G свободно"

# Сервисы Buzz чистка не трогает, но проверим, что живы.
if curl -sf --max-time 3 http://localhost:8080/_readiness >/dev/null 2>&1; then
    echo "Buzz relay: работает"
else
    echo "Buzz relay: не отвечает (поднять: ~/worker/buzz_stack_up.sh)"
fi
