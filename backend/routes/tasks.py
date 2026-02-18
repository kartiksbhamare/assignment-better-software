from __future__ import annotations

from flask import Blueprint, jsonify, request

from ..services.tasks_service import TasksService


tasks_bp = Blueprint("tasks", __name__)
service = TasksService()


@tasks_bp.get("/")
def list_tasks():
    tasks = service.list_tasks()
    return jsonify(tasks)


@tasks_bp.post("/")
def create_task():
    payload = request.get_json(force=True) or {}
    task = service.create_task(payload)
    return jsonify(task), 201


@tasks_bp.put("/<task_id>")
def update_task(task_id: str):
    payload = request.get_json(force=True) or {}
    task = service.update_task(task_id, payload)
    if task is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(task)


@tasks_bp.delete("/<task_id>")
def delete_task(task_id: str):
    deleted = service.delete_task(task_id)
    if not deleted:
        return jsonify({"error": "Task not found"}), 404
    return "", 204

