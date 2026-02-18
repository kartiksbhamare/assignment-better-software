from __future__ import annotations

import json
import os
import threading
from typing import Any, Dict, List, Optional, Protocol

from bson import ObjectId
from pymongo import MongoClient, errors

from .config import get_config


class TaskRepository(Protocol):
    def list_tasks(self) -> List[Dict[str, Any]]:
        ...

    def create_task(self, data: Dict[str, Any]) -> Dict[str, Any]:
        ...

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        ...

    def delete_task(self, task_id: str) -> bool:
        ...


class MongoTaskRepository:
    def __init__(self, client: MongoClient, db_name: str) -> None:
        self.db = client[db_name]
        self.collection = self.db["tasks"]

    def list_tasks(self) -> List[Dict[str, Any]]:
        return list(self.collection.find({}))

    def create_task(self, data: Dict[str, Any]) -> Dict[str, Any]:
        result = self.collection.insert_one(data)
        inserted = self.collection.find_one({"_id": result.inserted_id})
        assert inserted is not None
        return inserted

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            oid = ObjectId(task_id)
        except Exception:
            return None
        result = self.collection.find_one_and_update(
            {"_id": oid},
            {"$set": updates},
            return_document=True,
        )
        return result

    def delete_task(self, task_id: str) -> bool:
        try:
            oid = ObjectId(task_id)
        except Exception:
            return False
        result = self.collection.delete_one({"_id": oid})
        return result.deleted_count > 0


class JsonFileTaskRepository:
    """File-based JSON storage used when Mongo is not available."""

    def __init__(self, path: str) -> None:
        self.path = path
        self._lock = threading.Lock()
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"tasks": [], "next_id": 1}, f)

    def _load(self) -> Dict[str, Any]:
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: Dict[str, Any]) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def list_tasks(self) -> List[Dict[str, Any]]:
        with self._lock:
            data = self._load()
            return data.get("tasks", [])

    def create_task(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            data = self._load()
            next_id = int(data.get("next_id", 1))
            task = dict(payload)
            task["id"] = str(next_id)
            data["next_id"] = next_id + 1
            data.setdefault("tasks", []).append(task)
            self._save(data)
            return task

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self._lock:
            data = self._load()
            tasks = data.get("tasks", [])
            for task in tasks:
                if str(task.get("id")) == str(task_id):
                    task.update(updates)
                    self._save(data)
                    return task
        return None

    def delete_task(self, task_id: str) -> bool:
        with self._lock:
            data = self._load()
            tasks = data.get("tasks", [])
            new_tasks = [t for t in tasks if str(t.get("id")) != str(task_id)]
            if len(new_tasks) == len(tasks):
                return False
            data["tasks"] = new_tasks
            self._save(data)
            return True


_task_repo: TaskRepository | None = None


def get_task_repository() -> TaskRepository:
    """Return a singleton task repository using Mongo if available, else JSON."""
    global _task_repo
    if _task_repo is not None:
        return _task_repo

    cfg = get_config()

    try:
        client = MongoClient(cfg.MONGO_URI, serverSelectionTimeoutMS=1000)
        client.admin.command("ping")
        _task_repo = MongoTaskRepository(client, cfg.MONGO_DB_NAME)
    except errors.PyMongoError:
        _task_repo = JsonFileTaskRepository(cfg.JSON_DATA_PATH)

    return _task_repo

