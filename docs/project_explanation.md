# Simple To-Do API: Project Explanation

This document explains the purpose, design, behavior, and limitations of the Simple To-Do API. It describes the existing code in `main.py`; it does not add features to the API.

## 1. Why is this API useful?

A person can keep a short to-do list in a notebook or notes app. That works well for one person using one application, but another program cannot reliably add, retrieve, or complete those tasks unless there is a defined way to communicate with the task list.

An API provides that defined communication. A client sends an HTTP request, the API performs the requested task, and the API returns a predictable response. This project is useful as a small example of how a Python backend receives requests, validates input, changes data, and returns results. It can also serve as the backend for a future website or mobile app.

This API is not required for every personal to-do list. A notes app or spreadsheet may be simpler if there is no need for another program to communicate with the list.

## 2. What other solutions could we use?

| Option | How it could solve the problem | Trade-off |
| --- | --- | --- |
| Notes app or spreadsheet | Store and edit tasks manually | Simple for a person, but other programs do not get a clear API to use |
| Command-line Python script | Add or list tasks from a terminal | Small and direct, but a website or mobile app cannot call it over HTTP in a standard way |
| Full web application | Provide screens, user accounts, and task management together | Useful for end users, but requires more code and setup than this demonstration |
| API backed by a database | Let clients use HTTP and save tasks persistently | Data survives restarts, but a database adds configuration and concepts |
| This FastAPI project | Provide a few HTTP endpoints and keep data in memory | Easy to run and explain, but data is temporary and the example has no user accounts |

## 3. Which solution did we choose, and why?

We chose a small API built with FastAPI. It supports three basic task operations:

1. Add a task.
2. View all tasks.
3. Mark a task as completed.

FastAPI handles HTTP routing and request validation. It also generates an interactive API reference at `/docs`, so a person can try the endpoints in a browser while the server is running.

The task list is held in a Python list in memory. This keeps the first version easy to run: it needs no database setup, account system, frontend, or extra API endpoints. The trade-off is that all tasks disappear when the server stops or restarts.

## 4. What is the impact of using this solution?

### Positive impact

- A client can use the same defined endpoints to add, view, and complete tasks.
- The API validates incoming task data before it is used.
- FastAPI's `/docs` page makes the API easy to demonstrate and explore.
- The project is small enough to explain as an introductory backend example.

### Limits and practical impact

- Tasks exist only in memory. Restarting the server clears the list.
- There are no user accounts, so this example does not separate one person's tasks from another's.
- There is no database, frontend, or deployment configuration.
- It is suitable as a learning project or local demonstration. It needs persistent storage, authentication, and additional operational work before it could serve as a dependable multi-user service.

## 5. How the request flow works

1. The developer starts the server with `uvicorn main:app --reload`.
2. Uvicorn imports `main.py` and serves the FastAPI object named `app`.
3. A client sends an HTTP request to a URL, such as `POST /tasks`.
4. FastAPI matches the URL and HTTP method to the registered endpoint.
5. For `POST /tasks`, FastAPI parses and validates the JSON body as `TaskCreate` before calling the endpoint function.
6. The endpoint function reads or updates the in-memory `tasks` list.
7. FastAPI checks and serializes the returned value according to the endpoint's `response_model` and sends an HTTP response.
8. If a requested task ID does not exist, the completion endpoint raises an HTTP 404 error instead of returning a task.

The endpoint can also be called from the generated interactive page at `http://127.0.0.1:8000/docs` while the server is running.

## 6. Code components explained

### Imports

- `FastAPI` creates the application and supplies HTTP routing, validation integration, and API documentation.
- `HTTPException` lets an endpoint stop with a specific HTTP error response. This project uses it for a task ID that does not exist.
- `BaseModel` defines the shape of input and output data using Pydantic models.
- `Field` adds validation rules to a model field.

### The `app` object

```python
app = FastAPI(
    title="Simple To-Do API",
    description="A beginner-friendly API for creating and completing tasks.",
    version="1.0.0",
)
```

This creates the FastAPI application. The title, description, and version are metadata used in the generated API documentation. The route decorators below register endpoints on this object.

### The `TaskCreate` model

```python
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
```

This model describes the data a client must send when creating a task. The request body must contain a string called `title`. Its length must be between 1 and 100 characters, inclusive. FastAPI returns a validation error if the request does not match these rules; the create function is not called for invalid input.

This rule checks length; it does not trim whitespace from the title.

### The `Task` model

```python
class Task(TaskCreate):
    id: int
    completed: bool = False
```

`Task` inherits the validated `title` from `TaskCreate` and adds fields used for a saved task:

- `id` is an integer assigned by the API.
- `completed` is a Boolean that starts as `False` unless a value is explicitly supplied when constructing the model in Python.

The API returns tasks in this shape. The client only needs to provide the title to the create endpoint; the API assigns the ID and initial completion state itself.

### In-memory storage and ID counter

```python
tasks: list[Task] = []
next_task_id = 1
```

`tasks` is the list holding the current task objects. `next_task_id` is the ID that will be assigned to the next task. Because these values live only in the running Python process, they reset when the process restarts. This simple storage is appropriate for a small demonstration, but it is not persistent storage.

## 7. Each endpoint function explained

### `home()` — `GET /`

```python
@app.get("/")
def home():
    return {"message": "Welcome to the Simple To-Do API. Open /docs to try it."}
```

- `@app.get("/")` registers this function for HTTP `GET` requests to the root URL.
- `home()` takes no input and does not change the task list.
- It returns a small JSON welcome message. It is a convenient way to confirm that the service responds.

### `list_tasks()` — `GET /tasks`

```python
@app.get("/tasks", response_model=list[Task])
def list_tasks():
    return tasks
```

- `@app.get("/tasks")` registers a read endpoint.
- `response_model=list[Task]` tells FastAPI that the response is a list of task objects and documents that shape in `/docs`.
- `list_tasks()` returns the current list. When there are no tasks, the response is an empty JSON array: `[]`.
- This function does not add or modify tasks.

### `create_task(task_data)` — `POST /tasks`

```python
@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate):
    global next_task_id

    task = Task(id=next_task_id, title=task_data.title, completed=False)
    tasks.append(task)
    next_task_id += 1
    return task
```

- `@app.post("/tasks")` registers a task-creation endpoint.
- `task_data: TaskCreate` tells FastAPI to validate the JSON body using the `TaskCreate` model. A valid example is `{"title": "Learn FastAPI"}`.
- `response_model=Task` documents and validates the shape of the returned task.
- `status_code=201` means a successful request responds with HTTP `201 Created`.
- `global next_task_id` allows this function to update the counter defined outside the function.
- The function constructs a `Task` with the next ID, the submitted title, and `completed=False`.
- `tasks.append(task)` adds the new object to the in-memory list.
- `next_task_id += 1` reserves a different ID for the next new task.
- `return task` sends the created task back to the client as JSON.

### `complete_task(task_id)` — `PATCH /tasks/{task_id}/complete`

```python
@app.patch("/tasks/{task_id}/complete", response_model=Task)
def complete_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            task.completed = True
            return task

    raise HTTPException(status_code=404, detail="Task not found")
```

- `@app.patch("/tasks/{task_id}/complete")` registers an update endpoint. The part in braces is a path parameter. For example, `/tasks/1/complete` passes `1` as `task_id`.
- `task_id: int` tells FastAPI to parse the path value as an integer.
- The `for` loop checks each task in the list.
- When an ID matches, `task.completed = True` marks it complete and the function returns the updated task.
- Calling this endpoint again leaves the task completed; it does not toggle the value back to `False`.
- If the loop finds no matching ID, `HTTPException` stops normal processing and returns HTTP `404 Not Found` with the detail `Task not found`.
- `response_model=Task` describes the successful response. The 404 response is the error case, not a `Task` object.

## 8. Example usage

With the server running, these requests can be tried in `/docs`:

1. Send `GET /tasks`. Initially, it returns `[]`.
2. Send `POST /tasks` with `{"title": "Learn FastAPI"}`. The API creates a task, for example `{"id": 1, "title": "Learn FastAPI", "completed": false}`.
3. Send `GET /tasks` again. The new task appears in the list.
4. Send `PATCH /tasks/1/complete`. The response shows the same task with `"completed": true`.
5. Send `PATCH /tasks/999/complete` for an ID that is not in the list. The API returns a 404 error.

## 9. A short presentation explanation

"I made a small To-Do API with FastAPI. It solves the problem of giving other programs a standard way to add, view, and complete tasks. I considered using notes, a command-line script, a full web app, or a database-backed API. I chose FastAPI with temporary in-memory storage because it keeps the first version small and easy to demonstrate. Its impact is that clients can use clear HTTP endpoints and explore them in `/docs`; its main limitation is that tasks disappear when the server restarts."

