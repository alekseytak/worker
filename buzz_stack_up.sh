#!/usr/bin/env bash
# Поднять весь стек Buzz после перезагрузки.
# Docker не нужен: postgres и redis через brew, minio бинарником.
set -uo pipefail

PG_BIN="/usr/local/opt/postgresql@14/bin"
export PATH="$HOME/bin:$HOME/buzz/bin:$PG_BIN:$PATH"

ok()   { printf "  ✓ %s\n" "$1"; }
fail() { printf "  ✗ %s\n" "$1"; }

echo "== Buzz stack =="

# --- Postgres ---
if pg_isready -h localhost -q 2>/dev/null; then
    ok "postgres уже слушает :5432"
else
    brew services start postgresql@14 >/dev/null 2>&1
    for _ in $(seq 1 30); do
        pg_isready -h localhost -q 2>/dev/null && break
        sleep 1
    done
    pg_isready -h localhost -q 2>/dev/null && ok "postgres запущен" || fail "postgres не поднялся"
fi

# --- Redis ---
if redis-cli ping >/dev/null 2>&1; then
    ok "redis уже отвечает"
else
    brew services start redis >/dev/null 2>&1
    for _ in $(seq 1 20); do
        redis-cli ping >/dev/null 2>&1 && break
        sleep 1
    done
    redis-cli ping >/dev/null 2>&1 && ok "redis запущен" || fail "redis не поднялся"
fi

# --- MinIO (S3 для медиа и git/CAS) ---
if lsof -nP -iTCP:9000 -sTCP:LISTEN >/dev/null 2>&1; then
    ok "minio уже слушает :9000"
else
    mkdir -p "$HOME/buzz/minio-data"
    MINIO_ROOT_USER=buzz_dev MINIO_ROOT_PASSWORD=buzz_dev_secret \
      nohup "$HOME/bin/minio" server "$HOME/buzz/minio-data" \
      --address ":9000" --console-address ":9001" > "$HOME/buzz/minio.log" 2>&1 &
    for _ in $(seq 1 25); do
        lsof -nP -iTCP:9000 -sTCP:LISTEN >/dev/null 2>&1 && break
        sleep 1
    done
    lsof -nP -iTCP:9000 -sTCP:LISTEN >/dev/null 2>&1 && ok "minio запущен" || fail "minio не поднялся"
fi

# --- Relay ---
if curl -sf --max-time 3 http://localhost:8080/_readiness >/dev/null 2>&1; then
    ok "relay уже здоров на :3000"
else
    if [[ ! -x "$HOME/buzz/target/debug/buzz-relay" ]]; then
        fail "buzz-relay не собран: cd ~/buzz && cargo build --bin buzz-relay"
        exit 1
    fi
    cd "$HOME/buzz" || exit 1
    set -a; source .env; set +a
    nohup ./target/debug/buzz-relay > "$HOME/buzz/relay.log" 2>&1 &
    for _ in $(seq 1 60); do
        curl -sf --max-time 2 http://localhost:8080/_readiness >/dev/null 2>&1 && break
        sleep 1
    done
    if curl -sf --max-time 3 http://localhost:8080/_readiness >/dev/null 2>&1; then
        ok "relay запущен: ws://localhost:3000"
    else
        fail "relay не поднялся, смотри ~/buzz/relay.log"
    fi
fi

echo ""
echo "Каналы: $HOME/worker/buzz_channels.json"
echo "Desktop: cd ~/buzz && just desktop-standalone"
echo "Глагол:  cd ~/worker && python3 kem_lazy_swarm.py \"<задача>\""
