from __future__ import annotations

from datetime import datetime

from .db import get_task_repository


def main() -> None:
    repo = get_task_repository()

    now = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

    existing = repo.list_tasks()
    if existing:
        # Avoid duplicating if tasks already seeded.
        return

    base = {
        "dueDate": None,
        "tags": [],
        "createdAt": now,
        "updatedAt": now,
    }

    repo.create_task(
        {
            **base,
            "title": "Plan my interview prep week",
            "description": "Outline topics (DSA, system design, projects) and pick 3–4 focus areas.",
            "status": "todo",
            "priority": "high",
            "tags": ["planning", "interview"],
        }
    )
    repo.create_task(
        {
            **base,
            "title": "Review FocusFlow AI codebase",
            "description": "Walk through backend (Flask, Mongo/JSON) and frontend (React) so I can explain it smoothly.",
            "status": "in_progress",
            "priority": "medium",
            "tags": ["project", "prep"],
        }
    )
    repo.create_task(
        {
            **base,
            "title": "Record a dry‑run walkthrough",
            "description": "Practice the 10–15 minute demo: product, architecture, AI usage, risks, and extensions.",
            "status": "done",
            "priority": "medium",
            "tags": ["presentation"],
        }
    )


if __name__ == "__main__":
    main()

