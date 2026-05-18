import os 
import shutil
import time
from fastapi import FastAPI
from fastapi import UploadFile
from fastapi import File
from database import engine
from database import SessionLocal
from models import Base
from models import QueryLog
from models import User
from schemas import UserCreate
from schemas import (
    QueryRequest,
    IngestRequest,
    EvalRequest
)
from rag import ingest_document
from rag import ingest_pdf
from agent import process_query


app = FastAPI(
    title="Internal AI Assistant"
)



# CREATE TABLES
Base.metadata.create_all(bind=engine)

os.makedirs("data", exist_ok=True)

# ROOT
@app.get("/")
def root():

    return {
        "message": "AI Assistant Running"
    }


#Create User
@app.post("/users")
def create_user(user: UserCreate):

    db = SessionLocal()

    try:
        new_user = User(
            name=user.name,
            active=user.active
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User created successfully",
            "user": {
                "id": new_user.id,
                "name": new_user.name,
                "active": new_user.active
            }
        }

    finally:
        db.close() 
        
        
# Get Users
@app.get("/users")
def get_users():

    db = SessionLocal()

    try:
        users = db.query(User).all()

        return [
            {
                "id": user.id,
                "name": user.name,
                "active": user.active
            }
            for user in users
        ]

    finally:
        db.close()        
        
# INGEST RAW TEXT
@app.post("/ingest")
def ingest(request: IngestRequest):
    try:
        result = ingest_document(request.text)

        return {
            "message": "Document ingested successfully",
            "result": result
        }
    
    except Exception as e:
        return {
            "error": str(e)
        }


# INGEST PDF
@app.post("/ingest-pdf")
async def ingest_pdf_endpoint(
    file: UploadFile = File(...)
):

    file_path = f"data/{file.filename}"

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(file.file, buffer)

    result = ingest_pdf(file_path)

    return {
        "message": "PDF ingested successfully",
        "result": result
    }



# QUERY SYSTEM
@app.post("/query")
def query_system(request: QueryRequest):
    try:
        start = time.time()
        result = process_query(request.question)
        latency = time.time() - start

        # SAVE QUERY LOG
        db = SessionLocal()
        try:
            log = QueryLog(
                input_query=request.question,
                response=result["answer"],
                route=result["route"]
            )
            db.add(log)
            db.commit()
        finally:
            db.close()

        return {
            "query": request.question,
            "answer": result["answer"],
            "route": result["route"],
            "tools_used": result["tools_used"],
            "sources": result.get("sources", []),
            "latency": latency
        }
    except Exception as e:
        return {"error": str(e)}


# EVALUATION ENDPOINT
@app.post("/eval")
def evaluate(request: EvalRequest):

    results = []

    for query in request.queries:

        start = time.time()

        response = process_query(query)

        latency = time.time() - start

        results.append({
            "query": query,
            "answer": response["answer"],
            "route": response["route"],
            "tools_used": response["tools_used"],
            "latency": latency
        })

    return {
        "results": results
    }