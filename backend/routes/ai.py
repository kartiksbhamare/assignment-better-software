from __future__ import annotations

from flask import Blueprint, jsonify, request

from ..services.ai_service import AIService


ai_bp = Blueprint("ai", __name__)
ai_service = AIService()


@ai_bp.post("/task-breakdown")
def task_breakdown():
    payload = request.get_json(force=True) or {}
    goal: str = payload.get("goal", "")
    if not goal.strip():
        return jsonify({"error": "goal is required"}), 400
    suggestions = ai_service.generate_task_breakdown(goal)
    return jsonify({"goal": goal, "suggestedTasks": suggestions})


@ai_bp.post("/day-summary")
def day_summary():
    payload = request.get_json(force=True) or {}
    completed_tasks = payload.get("completedTasks", [])
    notes = payload.get("notes", "")
    summary = ai_service.summarize_day(completed_tasks, notes)
    return jsonify(summary)

