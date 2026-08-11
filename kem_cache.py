#!/usr/bin/env python3
"""
KEM Cache Layer — Redis-кэш для дорогих запросов к opus.

Идея: перед вызовом модели считаем хэш от (model, prompt, context).
  HIT  → отдаём сохранённый ответ, ноль токенов.
  MISS → вызываем модель, пишем результат с TTL.

Использует тот же Redis, что и Buzz relay (localhost:6379).
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

try:
    import redis  # type: ignore
except ImportError:  # pragma: no cover
    redis = None

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379")
DEFAULT_TTL = 24 * 60 * 60  # 24 часа
KEY_PREFIX = "kem:cache:v1"
STATS_KEY = f"{KEY_PREFIX}:stats"

# Примерная цена за 1M токенов (USD) для оценки экономии.
# Порядок величин важнее точности: нужна относительная картина.
PRICE_PER_MTOK = {
    "haiku-4.5": 1.0,
    "sonnet-4.6": 3.0,
    "sonnet-5": 3.0,
    "opus-4.6": 15.0,
    "opus-4.7": 15.0,
    "opus-4.8": 15.0,
    "opus-5": 15.0,
}


def _price(model: str) -> float:
    for name, value in PRICE_PER_MTOK.items():
        if name in model:
            return value
    return 15.0


def cache_key(model: str, prompt: str, context: str = "", verb: str = "") -> str:
    """Стабильный ключ. Глагол входит в хэш: один и тот же текст под разными
    глаголами — это разные акты, и смешивать их ответы нельзя."""
    payload = json.dumps(
        {"model": model, "prompt": prompt, "context": context, "verb": verb},
        sort_keys=True,
        ensure_ascii=False,
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:32]
    return f"{KEY_PREFIX}:{digest}"


@dataclass
class CacheResult:
    """Результат обращения к кэшу."""

    value: Any
    hit: bool
    key: str
    model: str
    age_seconds: float = 0.0
    saved_usd: float = 0.0
    meta: dict = field(default_factory=dict)

    def __repr__(self) -> str:  # pragma: no cover
        state = "HIT" if self.hit else "MISS"
        return f"<CacheResult {state} {self.model} saved=${self.saved_usd:.4f}>"


class KemCache:
    """Кэш поверх Redis. Если Redis недоступен, работает как no-op:
    вызовы просто проходят насквозь, ничего не падает."""

    def __init__(self, url: str = REDIS_URL, ttl: int = DEFAULT_TTL):
        self.ttl = ttl
        self.client = None
        if redis is None:
            return
        try:
            client = redis.Redis.from_url(url, decode_responses=True)
            client.ping()
            self.client = client
        except Exception:
            self.client = None

    @property
    def available(self) -> bool:
        return self.client is not None

    def get(self, key: str) -> Optional[dict]:
        if not self.client:
            return None
        try:
            raw = self.client.get(key)
            return json.loads(raw) if raw else None
        except Exception:
            return None

    def set(self, key: str, value: Any, model: str, tokens: int = 0) -> None:
        if not self.client:
            return
        entry = {
            "value": value,
            "model": model,
            "tokens": tokens,
            "stored_at": time.time(),
        }
        try:
            self.client.set(key, json.dumps(entry, ensure_ascii=False), ex=self.ttl)
        except Exception:
            pass

    def _bump(self, field_name: str, amount: float = 1) -> None:
        if not self.client:
            return
        try:
            self.client.hincrbyfloat(STATS_KEY, field_name, amount)
        except Exception:
            pass

    def call(
        self,
        model: str,
        prompt: str,
        fn: Callable[[], Any],
        context: str = "",
        verb: str = "",
        est_tokens: int = 2000,
        force: bool = False,
    ) -> CacheResult:
        """Основная точка входа.

        fn — то, что вызовет модель. Вызывается только при промахе.
        force=True обходит кэш и перезаписывает запись.
        """
        key = cache_key(model, prompt, context, verb)

        if not force:
            entry = self.get(key)
            if entry is not None:
                tokens = entry.get("tokens") or est_tokens
                saved = tokens / 1_000_000 * _price(model)
                self._bump("hits")
                self._bump("saved_usd", saved)
                return CacheResult(
                    value=entry["value"],
                    hit=True,
                    key=key,
                    model=model,
                    age_seconds=time.time() - entry.get("stored_at", time.time()),
                    saved_usd=saved,
                    meta={"verb": verb},
                )

        value = fn()
        self.set(key, value, model, est_tokens)
        self._bump("misses")
        return CacheResult(
            value=value, hit=False, key=key, model=model, meta={"verb": verb}
        )

    def stats(self) -> dict:
        """Счётчики попаданий и оценка сэкономленного."""
        if not self.client:
            return {"available": False}
        try:
            raw = self.client.hgetall(STATS_KEY) or {}
        except Exception:
            return {"available": False}

        hits = float(raw.get("hits", 0))
        misses = float(raw.get("misses", 0))
        total = hits + misses
        return {
            "available": True,
            "hits": int(hits),
            "misses": int(misses),
            "hit_rate": round(hits / total, 3) if total else 0.0,
            "saved_usd": round(float(raw.get("saved_usd", 0)), 4),
        }

    def clear(self) -> int:
        """Сбросить все записи кэша и счётчики. Возвращает число удалённых ключей."""
        if not self.client:
            return 0
        removed = 0
        try:
            for key in self.client.scan_iter(f"{KEY_PREFIX}:*", count=500):
                self.client.delete(key)
                removed += 1
        except Exception:
            pass
        return removed


_shared: Optional[KemCache] = None


def get_cache() -> KemCache:
    """Один общий экземпляр на процесс."""
    global _shared
    if _shared is None:
        _shared = KemCache()
    return _shared


if __name__ == "__main__":
    cache = get_cache()
    print(f"Redis доступен: {cache.available}")

    calls = {"n": 0}

    def expensive() -> str:
        calls["n"] += 1
        return "проверка пройдена, confidence 0.94"

    first = cache.call("opus-4.6", "проверь политику доступа", expensive, verb="проверять")
    second = cache.call("opus-4.6", "проверь политику доступа", expensive, verb="проверять")

    print(f"1-й вызов: {first}")
    print(f"2-й вызов: {second}")
    print(f"обращений к модели: {calls['n']} (ожидаем 1)")
    print(f"статистика: {cache.stats()}")
