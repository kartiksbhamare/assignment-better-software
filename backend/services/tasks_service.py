from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..db import get_task_repository


@dataclass
class Task:
    id: str
    title: str
    description: str | None
    status: str
    priority: str
    dueDate: str | None
    tags: list[str]
    createdAt: str
    updatedAt: str


class TasksService:
    """Business logic for working with tasks."""

    def __init__(self) -> None:
        self.repo = get_task_repository()

    def list_tasks(self) -> List[Dict[str, Any]]:
        return [self._serialize(task) for task in self.repo.list_tasks()]

    def create_task(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        now = datetime.utcnow().isoformat() + "Z"
        task_data = {
            "title": payload.get("title", "").strip() or "Untitled task",
            "description": payload.get("description"),
            "status": payload.get("status", "todo"),
            "priority": payload.get("priority", "medium"),
            "dueDate": payload.get("dueDate"),
            "tags": payload.get("tags") or [],
            "createdAt": now,
            "updatedAt": now,
        }
        task = self.repo.create_task(task_data)
        return self._serialize(task)

    def update_task(self, task_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        updates = dict(payload)
        updates["updatedAt"] = datetime.utcnow().isoformat() + "Z"
        task = self.repo.update_task(task_id, updates)
        if task is None:
            return None
        return self._serialize(task)

    def delete_task(self, task_id: str) -> bool:
        return self.repo.delete_task(task_id)

    def _serialize(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure the task matches the public schema and IDs are strings."""
        return {
            "id": str(raw.get("id") or raw.get("_id")),
            "title": raw.get("title", ""),
            "description": raw.get("description"),
            "status": raw.get("status", "todo"),
            "priority": raw.get("priority", "medium"),
            "dueDate": raw.get("dueDate"),
            "tags": raw.get("tags") or [],
            "createdAt": raw.get("createdAt"),
            "updatedAt": raw.get("updatedAt"),
        }

