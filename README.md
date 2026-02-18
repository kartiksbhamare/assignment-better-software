## FocusFlow AI – AI-Assisted Productivity App

FocusFlow AI is a full‑stack productivity tool that turns vague goals into concrete, prioritized tasks and generates AI‑assisted daily summaries. It is designed to showcase clean architecture, AI integration, and robust storage (MongoDB with JSON fallback) for interviews.

### Stack

- **Backend**: Python, Flask, Flask-CORS, `pymongo`, `requests`
- **Frontend**: React (Vite + TypeScript), Material UI
- **Database**: MongoDB (primary) with JSON file fallback
- **AI**: External LLM API ready (OpenAI-style), with deterministic mock behaviour when no API key is configured

---

### Architecture Overview

- **Backend (`backend/`)**
  - `app.py`: Flask app factory, CORS, route registration.
  - `config.py`: environment‑driven configuration (Mongo URI, JSON path, AI keys, frontend origin).
  - `db.py`:
    - `MongoTaskRepository`: CRUD on a `tasks` collection using MongoDB.
    - `JsonFileTaskRepository`: file‑based JSON storage with a simple lock.
    - `get_task_repository()`: tries Mongo on startup; if ping fails, falls back to JSON seamlessly.
  - `services/tasks_service.py`: task business logic + API‑facing serialization.
  - `services/ai_service.py`: high‑level AI operations (task breakdown, day summary).
  - `ai/client.py`: isolated LLM client; can be wired to OpenAI/Gemini; returns mocked responses when no `AI_API_KEY` is set.
  - `routes/tasks.py`: REST endpoints: list/create/update/delete tasks.
  - `routes/ai.py`: AI endpoints: task breakdown and day summary.
  - `tests/test_db.py`: unit test validating JSON repository CRUD behaviour.

- **Frontend (`frontend/`)**
  - `src/App.tsx`: main layout (MUI theme, header, 2‑pane layout).
  - `src/hooks/useTasks.ts`: central hook for loading and mutating tasks against the Flask API.
  - `src/api/client.ts`: Axios instance pointing at `http://localhost:8000/api`.
  - `src/components/TaskBoard.tsx`: three‑column task board (Today, In Progress, Done) with basic workflow controls.
  - `src/components/TaskEditor.tsx`: dialog to create new tasks.
  - `src/components/AIAssistantPanel.tsx`: AI panel that turns natural‑language goals into suggested tasks you can add in one click.
  - `src/components/DailySummary.tsx`: end‑of‑day summary panel that calls the AI summary endpoint.
  - `src/components/TaskBoard.test.tsx`: simple Vitest/React Testing Library test for UI rendering.

#### Data Flow (high level)

```mermaid
flowchart LR
  userBrowser[UserBrowser] --> reactApp[ReactApp]
  reactApp --> tasksHook[useTasks]
  tasksHook --> flaskAPI[FlaskAPI]
  flaskAPI --> storage[StorageService]
  storage -->|"primary"| mongoDB[MongoDB]
  storage -->|"fallback"| jsonFile[JSONFile]
  flaskAPI --> aiService[AIServices]
  aiService --> aiProvider[LLMAPI]
```

---

### Mongo + JSON Fallback

- On first repository access, `get_task_repository()` in `backend/db.py`:
  - Creates a `MongoClient` using `MONGO_URI` and pings the server.
  - If ping succeeds, returns `MongoTaskRepository` (all CRUD via Mongo).
  - If ping fails (or Mongo isn’t running), returns `JsonFileTaskRepository` that persists to `backend/data/tasks.json` instead.
- Application code (routes/services) only knows about the `TaskRepository` interface; it doesn’t care whether Mongo or JSON is being used, which is a strong interview talking point for abstraction and resilience.

---

### AI Usage

The AI integration is intentionally wrapped to be swappable and testable:

- `backend/ai/client.py` is the only place that talks to the external LLM API.
  - Reads `AI_API_KEY` and `AI_MODEL_NAME` from the environment.
  - Uses an OpenAI‑style `chat/completions` payload and expects JSON output.
  - When no API key is configured, returns deterministic mocked responses so the app still demos well offline.
- `backend/services/ai_service.py` exposes:
  - `generate_task_breakdown(goal: str) -> list[dict]`
  - `summarize_day(completed_tasks, notes) -> dict`
- Frontend uses these via:
  - `POST /api/ai/task-breakdown` from `AIAssistantPanel.tsx`.
  - `POST /api/ai/day-summary` from `DailySummary.tsx`.

You can talk through prompts, response‑format choices, and how you’d extend this to multiple models in the interview.

---

### Running the Project

#### 1. Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Optional: set Mongo / AI env vars (PowerShell)
$env:MONGO_URI = "mongodb://localhost:27017"
$env:MONGO_DB_NAME = "focusflow_ai"
$env:JSON_DATA_PATH = "D:/assignment for better software/backend/data/tasks.json"
# $env:AI_API_KEY = "YOUR_KEY"  # optional

python -m backend.app
```

This starts Flask on `http://localhost:8000`. If MongoDB is not running, the app will automatically fall back to the JSON file backend.

#### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Vite will start on `http://localhost:5173`. The backend CORS configuration is already set to allow this origin.

---

### Testing

- **Backend** (JSON repository):

```bash
cd backend
pytest
```

- **Frontend** (component test via Vitest):

```bash
cd frontend
npm test
```

You can extend tests during the interview (e.g., more storage or AI client tests) to showcase TDD/coverage thinking.

---

### 10–15 Minute Walkthrough Outline

Use this as a script when presenting to an interviewer.

1. **High‑level product demo (3–4 min)**
   - Show creating tasks on the board and moving them between columns.
   - Type a vague goal in the AI assistant (e.g., *“Prepare for system design interview over 3 days”*) and add suggested tasks to the board.
   - Mark tasks as done and generate a daily summary with reflection notes.

2. **Backend architecture (4–5 min)**
   - Walk through `app.py`, `config.py`, and `routes/` to show clear separation of routing and business logic.
   - Explain `db.py` and the `TaskRepository` abstraction; highlight how Mongo and JSON share the same interface.
   - Show `ai/client.py` and talk about isolating third‑party dependencies for easier testing and swapping between providers.

3. **Frontend architecture (3–4 min)**
   - Explain `useTasks` as the single source of truth for task state and API calls.
   - Show `TaskBoard`, `AIAssistantPanel`, and `DailySummary` and how they map directly to backend endpoints.
   - Point out design choices: MUI theming, responsive layout, and UX around AI suggestions (one‑click “Add all”).

4. **Risks and trade‑offs (1–2 min)**
   - AI dependency: network latency, quota limits, and how the mock behaviour mitigates demo failures.
   - Data consistency: JSON fallback vs. Mongo; potential one‑time sync migration if Mongo becomes available later.
   - Security considerations: where you’d add auth, rate limiting, and input validation in a production setup.

5. **Extension roadmap (2–3 min)**
   - Add authentication and per‑user task boards.
   - Calendar integration and true time‑blocking (Google/Outlook).
   - Background jobs for heavier analytics and scheduled AI summaries (Celery/RQ).
   - More advanced analytics dashboards (focus time, completion rates, weekly AI reports).

These talking points are intentionally structured to demonstrate system design thinking, clean layering, and practical AI integration.

