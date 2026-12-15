# Simple To-Do API

A small beginner-friendly API built with FastAPI. It lets you add tasks, view all tasks, and mark a task as completed.

## Run it on Windows

1. Install Python 3.10 or newer.
2. Open PowerShell in this folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the API:

   ```powershell
   uvicorn main:app --reload
   ```

6. Open the interactive API page at <http://127.0.0.1:8000/docs>.

## Endpoints

- `GET /` — welcome message
- `GET /tasks` — list all tasks
- `POST /tasks` — add a task. Example JSON: `{"title": "Learn FastAPI"}`
- `PATCH /tasks/1/complete` — mark task 1 as completed

## Note

Tasks are stored in memory. They disappear when the API restarts. This keeps the first version simple; a database can be added later.
