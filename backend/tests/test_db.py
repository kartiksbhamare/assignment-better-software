from __future__ import annotations

from pathlib import Path

from backend.db import JsonFileTaskRepository


def test_json_repository_crud(tmp_path: Path) -> None:
  path = tmp_path / "tasks.json"
  repo = JsonFileTaskRepository(str(path))

  # create
  created = repo.create_task({"title": "Test task"})
  assert created["id"] == "1"
  assert created["title"] == "Test task"

  # list
  items = repo.list_tasks()
  assert len(items) == 1

  # update
  updated = repo.update_task("1", {"title": "Updated"})
  assert updated is not None
  assert updated["title"] == "Updated"

  # delete
  deleted = repo.delete_task("1")
  assert deleted is True
  assert repo.list_tasks() == []

