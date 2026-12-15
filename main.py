from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Simple To-Do API",
    description="A beginner-friendly API for creating and completing tasks.",
    version="1.0.0",
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)


class Task(TaskCreate):
    id: int
    completed: bool = False


# This list stores tasks while the app is running.
# Tasks are cleared when the app restarts.
tasks: list[Task] = []
next_task_id = 1


@app.get("/")
def home():
    return {"message": "Welcome to the Simple To-Do API. Open /docs to try it."}


@app.get("/tasks", response_model=list[Task])
def list_tasks():
    return tasks


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate):
    global next_task_id

    task = Task(id=next_task_id, title=task_data.title, completed=False)
    tasks.append(task)
    next_task_id += 1
    return task


@app.patch("/tasks/{task_id}/complete", response_model=Task)
def complete_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            task.completed = True
            return task

    raise HTTPException(status_code=404, detail="Task not found")
