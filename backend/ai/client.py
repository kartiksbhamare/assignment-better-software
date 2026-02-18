from __future__ import annotations

from typing import Any, Dict, List

import requests

from ..config import get_config


class AIClient:
    """
    Thin wrapper around an external LLM API.

    For the real project you can wire this up to OpenAI, Gemini, etc.
    Here we structure prompts and responses; the actual HTTP call is
    isolated so it can be mocked or swapped easily.
    """

    def __init__(self) -> None:
        self.config = get_config()

    def _headers(self) -> Dict[str, str]:
        if not self.config.AI_API_KEY:
            return {}
        return {"Authorization": f"Bearer {self.config.AI_API_KEY}"}

    def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Placeholder HTTP call.

        Replace `AI_API_URL` with a concrete provider URL when wiring this up.
        If no API key is configured, return a deterministic mock response so
        the app keeps working for demos.
        """
        if not self.config.AI_API_KEY:
            # Mocked response for offline/demo use
            return {"mock": True, "choices": []}

        AI_API_URL = "https://api.openai.com/v1/chat/completions"
        resp = requests.post(AI_API_URL, json=payload, headers=self._headers(), timeout=30)
        resp.raise_for_status()
        return resp.json()

    def generate_task_breakdown(self, goal: str) -> List[Dict[str, Any]]:
        if not self.config.AI_API_KEY:
            # Simple heuristic fallback
            return [
                {
                    "title": goal,
                    "description": "Single-step task (mocked, no AI key configured).",
                    "priority": "medium",
                    "estimatedDurationMinutes": 60,
                }
            ]

        payload = {
            "model": self.config.AI_MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an assistant that turns vague productivity goals into a small "
                        "list of concrete, actionable tasks. Respond with JSON only."
                    ),
                },
                {"role": "user", "content": f"Break this goal into tasks:\n{goal}"},
            ],
            "response_format": {"type": "json_object"},
        }
        data = self._post(payload)
        # Expecting something like { "tasks": [ ... ] }
        try:
            import json

            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return list(parsed.get("tasks", []))
        except Exception:
            # Fallback: at least return the goal as one task
            return [
                {
                    "title": goal,
                    "description": "Could not parse AI response; using original goal as a single task.",
                    "priority": "medium",
                    "estimatedDurationMinutes": 60,
                }
            ]

    def summarize_day(
        self,
        completed_tasks: List[Dict[str, Any]],
        notes: str,
    ) -> Dict[str, Any]:
        if not self.config.AI_API_KEY:
            titles = [t.get("title", "") for t in completed_tasks]
            return {
                "summary": f"Completed {len(completed_tasks)} task(s): " + ", ".join(titles),
                "insights": [
                    "AI summary is mocked because no API key is configured.",
                    "You can still talk about the architecture and how this would call a real model.",
                ],
                "nextSteps": [],
            }

        # Real LLM call
        task_lines = "\n".join(f"- {t.get('title', '')}" for t in completed_tasks)
        user_content = (
            "Summarize my work day and suggest a few focus areas for tomorrow.\n\n"
            "Completed tasks:\n"
            f"{task_lines}\n\n"
            f"Notes:\n{notes}"
        )
        payload = {
            "model": self.config.AI_MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a concise productivity coach. Respond with a JSON object containing "
                        "`summary` (string), `insights` (string[]), and `nextSteps` (string[])."
                    ),
                },
                {"role": "user", "content": user_content},
            ],
            "response_format": {"type": "json_object"},
        }
        data = self._post(payload)
        try:
            import json

            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return {
                "summary": parsed.get("summary", ""),
                "insights": parsed.get("insights", []),
                "nextSteps": parsed.get("nextSteps", []),
            }
        except Exception:
            return {
                "summary": "Could not parse AI response, but your completed tasks look solid.",
                "insights": [],
                "nextSteps": [],
            }

