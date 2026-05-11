from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import httpx
import os
import datetime

app = FastAPI()

class Task(BaseModel):
    task_name: str
    prompt: str
    optimized_prompt: str = None
    results: Dict = None

mock_database = []

class MockPromptomatixAPI:
    @staticmethod
    def optimize_prompt(prompt: str) -> str:
        return f"Optimized: {prompt}"

@app.get("/health")
def read_health():
    return {"status": "ok"}

@app.get("/tasks", response_model=List[Task])
def get_tasks():
    return mock_database

@app.post("/tasks", response_model=Task)
def create_task(task: Task):
    if not task.prompt:
        raise HTTPException(status_code=400, detail="Prompt required")
    task.optimized_prompt = MockPromptomatixAPI.optimize_prompt(task.prompt)
    task.results = {"status": "Pending", "timestamp": datetime.datetime.now().isoformat()}
    mock_database.append(task)
    return task

@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    try:
        return mock_database[task_id]
    except IndexError:
        raise HTTPException(status_code=404, detail="Task not found")

@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: Task):
    try:
        stored_task = mock_database[task_id]
        stored_task.prompt = task.prompt
        stored_task.optimized_prompt = MockPromptomatixAPI.optimize_prompt(task.prompt)
        stored_task.results = {"status": "Updated", "timestamp": datetime.datetime.now().isoformat()}
        return stored_task
    except IndexError:
        raise HTTPException(status_code=404, detail="Task not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)