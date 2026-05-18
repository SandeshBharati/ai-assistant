from sqlalchemy import Column ,Integer, String, Text,Boolean, DateTime
from sqlalchemy.sql import func
from database import Base


# class Document(Base):

#     __tablename__ = "documents"

#     id = Column(Integer, primary_key=True, index=True)
#     filename = Column(String)
#     content = Column(Text)
#     created_at = Column(DateTime, default=func.now())


class QueryLog(Base):

    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    input_query = Column(Text)
    response = Column(Text)
    route = Column(String)
    created_at = Column(DateTime, default=func.now())


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    active = Column(Boolean, default=True)