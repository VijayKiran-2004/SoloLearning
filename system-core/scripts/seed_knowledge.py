import os
import sys

# Add the parent directory to Python path so we can import 'app' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.rag_pipeline import rag_service
from langchain_core.documents import Document

def seed_database():
    print("[SYSTEM] Starting knowledge ingestion into the Library of Alexandria...")
    
    # Mocking standard "Authoritative texts"
    texts = [
        Document(
            page_content="""
            Clean Code Principles:
            - Meaningful Names: Variable and function names should clearly explain their purpose.
            - Small Functions: Functions should do one thing, do it well, and do it only.
            - Comments: Use comments only when the code cannot explain itself. Do not write bad code and then comment it; rewrite it.
            """,
            metadata={"source": "The Pragmatic Coder", "topic": "best_practices"}
        ),
        Document(
            page_content="""
            Data Structures - Hash Tables:
            A hash table is a data structure that implements an associative array abstract data type, a structure that can map keys to values.
            It uses a hash function to compute an index, also called a hash code, into an array of buckets or slots, from which the desired value can be found.
            Time complexity for Search, Insert, and Delete is generally O(1) on average.
            """,
            metadata={"source": "Algorithms Guide", "topic": "data_structures"}
        ),
        Document(
            page_content="""
            FastAPI Setup:
            FastAPI is a modern, fast web framework for building APIs with Python based on standard Python type hints.
            Dependency injection in FastAPI allows you to share logic (like database sessions), enforce security, and minimize code duplication using 'Depends()'.
            """,
            metadata={"source": "FastAPI Docs", "topic": "frameworks"}
        ),
        Document(
            page_content="""
            REST API Responses:
            - 200 OK: Successful request.
            - 400 Bad Request: Client sent invalid data.
            - 401 Unauthorized: Authentication is required and has failed or has not yet been provided.
            - 404 Not Found: The requested resource could not be found but may be available in the future.
            - 500 Internal Server Error: A generic error message, given when an unexpected condition was encountered.
            """,
            metadata={"source": "Network Standards", "topic": "api"}
        )
    ]
    
    rag_service.seed_knowledge_base(texts)
    print(f"[SYSTEM] Successfully seeded {len(texts)} scrolls into the Library.")

if __name__ == "__main__":
    seed_database()
