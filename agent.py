import os
from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai import RunContext
from pydantic_ai.models.groq import GroqModel
from database import SessionLocal
from models import User
from rag import generate_rag_answer

load_dotenv()


model = GroqModel( "openai/gpt-oss-120b")


agent = Agent(
    model,
    system_prompt="""
You are an internal IT assistant.

Use tools when required:
- user statistics
- cost calculation
- internal documentation (RAG)

Be concise and factual.
"""
)



# DATABASE TOOL
@agent.tool
def get_active_user_count(ctx: RunContext[None]) -> str:
    """
    Use this tool when the user asks
    about active users or user statistics.
    """

    db = SessionLocal()

    try:

        count = db.query(User).filter( User.active == True).count()

    finally:
        db.close()

    return f"There are currently {count} active users."



# CALCULATOR TOOL
@agent.tool
def calculate_hosting_cost(ctx: RunContext[None], users: int, price_per_user: float) -> str:
    """
    Use this tool when user asks
    about pricing or total cost.
    """

    total = users * price_per_user
    return f"Total cost for {users} users is ${total:.2f}."


# RAG TOOL
@agent.tool
def search_internal_documentation(ctx: RunContext[None],query: str) -> str:
    """
    Use this tool for:
    policies,
    processes,
    onboarding,
    VPN,
    deployment,
    documentation questions.
    """

    result = generate_rag_answer(query)
    return result["answer"]


#Extraction helper
def extract_sources(messages):
    sources = []

    for message in messages:
        if hasattr(message, "parts"):
            for part in message.parts:
                if hasattr(part, "content"):
                    if isinstance(part.content, dict):
                        if "sources" in part.content:
                            sources.extend(part.content["sources"])

    return sources

# MAIN QUERY PROCESSOR
def process_query(query: str):

    result = agent.run_sync(query)
    tools_used = []
    # inspect all messages 
    for message in result.all_messages():
        # check if messages has tool_parts
        if hasattr(message , "parts"):
           for part in message.parts:
               #detect tool_call parts 
               if hasattr(part, 'tool_name'):
                 tools_used.append(part.tool_name)
                 
    tools_used = list(dict.fromkeys(tools_used))  # preserves order
    if not tools_used:
         tools_used = ["llm"]

         

    return {
        "route": "llm_agent",
        "answer": result.output,
        "tools_used": tools_used,
        "sources": extract_sources(result.all_messages())
    }