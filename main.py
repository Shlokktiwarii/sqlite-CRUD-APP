from fastapi import FastAPI,HTTPException, Body, Response
from database import engine, SessionLocal
from models import Base, Task

app = FastAPI() 
Base.metadata.create_all(bind=engine)

db = SessionLocal()
@app.get("/")
def root():
    return { "name": "Task API", 
            "version": "1.0", 
            "endpoints": "/tasks" 
            }
@app.get("/health")
def health():
    return{
        "status":"ok"
    }
@app.get("/tasks",summary="Get all tasks")
def get_tasks():
    return db.query(Task).all()

@app.get("/tasks/{id}")
def get_task(id: int):
    task = db.query(Task).filter(Task.id == id).first()
    if not task:
        raise HTTPException(
            status_code=404,
            detail={"error": f"Task {id} not found"}
        )
    return task


@app.post('/tasks', status_code=201, summary="Create new tasks")
def create_task(body: dict = Body(...)):
    if "title" not in body or body["title"].strip() == "":
        raise HTTPException(
            status_code=400,
            detail={"error": "Title is required"}
        )

    task = Task(
        title=body["title"],
        done=body.get("done", False)
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@app.put("/tasks/{id}", summary="Update the tasks")
def update_task(id: int, body: dict):
    task = db.query(Task).filter(Task.id == id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if "title" in body:
        task.title = body["title"]

    if "done" in body:
        task.done = body["done"]

    db.commit()
    db.refresh(task)

    return task


@app.delete("/tasks/{id}", status_code=204, summary="Delete tasks")
def delete_task(id: int):
    task = db.query(Task).filter(Task.id == id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return Response(status_code=204)