from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class IngestRequest(BaseModel):
    text: str


class EvalRequest(BaseModel):
    queries: list[str]  
    
class UserCreate(BaseModel):
    name: str
    active: bool = True