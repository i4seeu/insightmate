from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from database import db_manager
from routers.auth import verify_token
import json
from datetime import datetime

router = APIRouter()

class QueryRequest(BaseModel):
    connection_id: str
    natural_language_query: str
    user_id: Optional[str] = None

class QueryResponse(BaseModel):
    query_id: str
    sql_query: str
    explanation: str
    status: str

class QueryExecution(BaseModel):
    query_id: str
    connection_id: str

class QueryResult(BaseModel):
    query_id: str
    results: List[Dict[str, Any]]
    columns: List[str]
    row_count: int
    execution_time: float

# Simple in-memory storage for queries (in production, use a database)
queries_db = {}

# --- RAG: optional per-connection docs via Chroma ---
try:
    from langchain_community.vectorstores import Chroma
    from langchain_openai import OpenAIEmbeddings
    import os
    CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "chroma")
    os.makedirs(CHROMA_DIR, exist_ok=True)
    VECTOR_STORE_AVAILABLE = True
except Exception:
    Chroma = None
    OpenAIEmbeddings = None
    CHROMA_DIR = None
    VECTOR_STORE_AVAILABLE = False

@router.post("/generate", response_model=QueryResponse)
async def generate_query(
    request: QueryRequest,
    username: str = Depends(verify_token)
):
    """Generate SQL from natural language query"""
    try:
        # This is a simplified version - in production, you'd use LangChain with OpenAI
        query_id = f"query_{len(queries_db) + 1}"
        
        # Simple keyword-based SQL generation (replace with AI in production)
        # Optionally enrich with retrieved schema docs from vector store
        context_snippets = []
        if VECTOR_STORE_AVAILABLE and Chroma and OpenAIEmbeddings and CHROMA_DIR:
            try:
                vs_path = os.path.join(CHROMA_DIR, request.connection_id)
                if os.path.exists(vs_path):
                    vs = Chroma(persist_directory=vs_path, embedding_function=OpenAIEmbeddings())
                    docs = vs.similarity_search(request.natural_language_query, k=4)
                    context_snippets = [d.page_content[:400] for d in docs]
            except Exception:
                context_snippets = []

        sql_query = generate_sql_from_natural_language(request.natural_language_query)
        
        explanation = f"Generated SQL query for: {request.natural_language_query}"
        
        # Store query
        queries_db[query_id] = {
            "query_id": query_id,
            "sql_query": sql_query,
            "natural_language": request.natural_language_query,
            "connection_id": request.connection_id,
            "user_id": username,
            "created_at": datetime.now().isoformat(),
            "status": "generated",
            "context": context_snippets
        }
        
        return QueryResponse(
            query_id=query_id,
            sql_query=sql_query,
            explanation=explanation,
            status="generated"
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/execute", response_model=QueryResult)
async def execute_query(
    execution: QueryExecution,
    username: str = Depends(verify_token)
):
    """Execute a generated query"""
    try:
        if execution.query_id not in queries_db:
            raise HTTPException(status_code=404, detail="Query not found")
        
        query_data = queries_db[execution.query_id]
        sql_query = query_data["sql_query"]
        
        # Execute query
        import time
        start_time = time.time()
        results_df = db_manager.execute_query(execution.connection_id, sql_query)
        execution_time = time.time() - start_time
        
        # Convert results to list of dictionaries
        results = results_df.to_dict('records')
        columns = list(results_df.columns)
        
        # Update query status
        queries_db[execution.query_id]["status"] = "executed"
        queries_db[execution.query_id]["execution_time"] = execution_time
        
        return QueryResult(
            query_id=execution.query_id,
            results=results,
            columns=columns,
            row_count=len(results),
            execution_time=execution_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{query_id}")
async def get_query(
    query_id: str,
    username: str = Depends(verify_token)
):
    """Get query details"""
    if query_id not in queries_db:
        raise HTTPException(status_code=404, detail="Query not found")
    
    return queries_db[query_id]

@router.get("/")
async def list_queries(
    username: str = Depends(verify_token),
    limit: int = 50
):
    """List user's queries"""
    user_queries = [
        query for query in queries_db.values() 
        if query.get("user_id") == username
    ]
    return {"queries": user_queries[:limit]}

@router.delete("/{query_id}")
async def delete_query(
    query_id: str,
    username: str = Depends(verify_token)
):
    """Delete a query"""
    if query_id not in queries_db:
        raise HTTPException(status_code=404, detail="Query not found")
    
    if queries_db[query_id]["user_id"] != username:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    del queries_db[query_id]
    return {"message": "Query deleted successfully"}

def generate_sql_from_natural_language(query: str) -> str:
    """Simple keyword-based SQL generation (replace with AI in production)"""
    query_lower = query.lower()
    
    # Simple patterns for demonstration
    if "total" in query_lower and "deposits" in query_lower and "branch" in query_lower:
        return """
        SELECT b.branch_name,
               SUM(d.deposit_amount) AS total_deposits
        FROM deposits d
        JOIN branches b ON d.branch_id = b.branch_id
        WHERE d.date BETWEEN '2023-09-01' AND '2023-09-30'
        GROUP BY b.branch_name
        """
    elif "top" in query_lower and "products" in query_lower:
        return """
        SELECT product_name, SUM(revenue) as total_revenue
        FROM products p
        JOIN sales s ON p.product_id = s.product_id
        GROUP BY product_name
        ORDER BY total_revenue DESC
        LIMIT 10
        """
    elif "customer" in query_lower and "churn" in query_lower:
        return """
        SELECT region, 
               COUNT(*) as total_customers,
               SUM(CASE WHEN last_activity_date < DATE_SUB(NOW(), INTERVAL 90 DAY) THEN 1 ELSE 0 END) as churned_customers,
               (SUM(CASE WHEN last_activity_date < DATE_SUB(NOW(), INTERVAL 90 DAY) THEN 1 ELSE 0 END) / COUNT(*)) * 100 as churn_rate
        FROM customers
        GROUP BY region
        """
    else:
        # Default query
        return "SELECT * FROM customers LIMIT 10"
