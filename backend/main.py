from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from models import Task
import database



# Init DB (async) on startup event
from fastapi import FastAPI

app = FastAPI(title="To-Do List API with PostgreSQL")

@app.on_event("startup")
async def on_startup():
    await database.init_db()


# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],  # Change to your deployed frontend URL
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/tasks", response_model=List[Task])
async def get_tasks():
    tasks = await database.get_all_tasks()
    return [{"id": t[0], "title": t[1], "completed": bool(t[2])} for t in tasks]

@app.post("/tasks")
async def create_task(title: str):
    await database.add_task(title)
    return {"message": "Task added"}

@app.delete("/tasks/{task_id}")
async def remove_task(task_id: int):
    await database.delete_task(task_id)
    return {"message": "Task deleted"}


@app.put("/tasks/{task_id}/toggle")
async def toggle_task(task_id: int):
    await database.toggle_task_completion(task_id)
    return {"message": "Task toggled"}

# Update task title
@app.put("/tasks/{task_id}")
async def update_task_title(task_id: int, title: str):
    updated = await database.update_task_title(task_id, title)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task updated"}
