from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Task(BaseModel):
    id: int
    title: str
    completed: bool = False

tasks_db = []

@app.get("/tasks")
def list_tasks():
    return tasks_db

@app.post("/tasks")
def create_tasks(task: Task):
    tasks_db.append(task)
    return task

@app.get("/tasks/{task_id}")
def get_task_by_id(task_id: int):
    for task in tasks_db:
        if(task.id == task_id):
            return task
        else:
            return "Task not found!"