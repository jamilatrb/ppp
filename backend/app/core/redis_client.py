import json
from typing import Any

import redis

from app.core.config import get_settings

settings = get_settings()


class RedisCache:
    def __init__(self):
        self._client = None

        if settings.REDIS_ENABLED:
            try:
                self._client = redis.Redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                )
            except Exception:
                self._client = None

    @property
    def client(self):
        return self._client

    def is_available(self) -> bool:
        if not self._client:
            return False
        try:
            self._client.ping()
            return True
        except Exception:
            return False

    def get_json(self, key: str) -> Any | None:
        if not self.is_available():
            return None

        value = self._client.get(key)
        if not value:
            return None

        try:
            return json.loads(value)
        except Exception:
            return None

    def set_json(self, key: str, value: Any, ttl: int | None = None) -> None:
        if not self.is_available():
            return

        ttl = ttl or settings.REDIS_TTL_SECONDS
        self._client.setex(key, ttl, json.dumps(value))

    def delete(self, key: str) -> None:
        if not self.is_available():
            return
        self._client.delete(key)

    def delete_pattern(self, pattern: str) -> None:
        if not self.is_available():
            return

        for key in self._client.scan_iter(match=pattern):
            self._client.delete(key)


redis_cache = RedisCache()