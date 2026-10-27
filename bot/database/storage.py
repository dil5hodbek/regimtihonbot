"""aiogram FSM ombori: SQLite + xotiradagi kesh.

Oʻqish xotiradan (har bir xabarda bir necha marta — bazaga murojaat yoʻq), yozish bazaga ham (bot qayta
ishga tushganda foydalanuvchi toʻldirayotgan ariza saqlanib qoladi). Bot bitta jarayonda ishlaydi — kesh doim toʻgʻri.
"""
import json
from typing import Any

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey

from .connection import db


def _key(key: StorageKey) -> str:
    return f"{key.bot_id}:{key.chat_id}:{key.user_id}"


class SQLiteStorage(BaseStorage):
    def __init__(self) -> None:
        self._cache: dict[str, dict] = {}

    def _read(self, key: StorageKey) -> dict:
        k = _key(key)
        if (value := self._cache.get(k)) is None:
            row = db.execute("SELECT value FROM sessions WHERE key = ?", (k,)).fetchone()
            value = self._cache[k] = json.loads(row["value"]) if row else {}
        return value

    def _write(self, key: StorageKey, value: dict) -> None:
        k = _key(key)
        if value.get("state") is None and not value.get("data"):
            self._cache.pop(k, None)
            db.execute("DELETE FROM sessions WHERE key = ?", (k,))
            return
        self._cache[k] = value
        db.execute(
            "INSERT INTO sessions (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (k, json.dumps(value, ensure_ascii=False)),
        )

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        value = dict(self._read(key))
        value["state"] = state.state if isinstance(state, State) else state
        self._write(key, value)

    async def get_state(self, key: StorageKey) -> str | None:
        return self._read(key).get("state")

    async def set_data(self, key: StorageKey, data: dict[str, Any]) -> None:
        value = dict(self._read(key))
        value["data"] = dict(data)
        self._write(key, value)

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        return dict(self._read(key).get("data", {}))

    async def close(self) -> None:
        pass
