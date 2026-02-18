from __future__ import annotations

from typing import Any, Dict, List

from ..ai.client import AIClient


class AIService:
    """High-level AI features used by the application."""

    def __init__(self) -> None:
        self.client = AIClient()

    def generate_task_breakdown(self, goal: str) -> List[Dict[str, Any]]:
        """
        Ask the LLM to break a vague goal into concrete tasks.

        Returns a list of dicts with title/description/priority/estimatedDuration.
        """
        return self.client.generate_task_breakdown(goal)

    def summarize_day(self, completed_tasks: List[Dict[str, Any]], notes: str) -> Dict[str, Any]:
        """
        Summarize the user's day based on completed tasks and free-form notes.
        """
        return self.client.summarize_day(completed_tasks, notes)

