from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from database import db_manager
from routers.auth import verify_token

router = APIRouter()

class SchemaTable(BaseModel):
    name: str
    columns: List[Dict[str, Any]]

class SchemaResponse(BaseModel):
    tables: List[SchemaTable]

@router.get("/{connection_id}")
async def get_schema(
    connection_id: str,
    username: str = Depends(verify_token)
):
    """Get database schema for a connection"""
    try:
        schema = db_manager.get_schema(connection_id)
        return schema
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{connection_id}/tables")
async def get_tables(
    connection_id: str,
    username: str = Depends(verify_token)
):
    """Get list of tables for a connection"""
    try:
        schema = db_manager.get_schema(connection_id)
        tables = [table["name"] for table in schema["tables"]]
        return {"tables": tables}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{connection_id}/tables/{table_name}/columns")
async def get_table_columns(
    connection_id: str,
    table_name: str,
    username: str = Depends(verify_token)
):
    """Get columns for a specific table"""
    try:
        schema = db_manager.get_schema(connection_id)
        for table in schema["tables"]:
            if table["name"].upper() == table_name.upper():
                return {"columns": table["columns"]}
        raise HTTPException(status_code=404, detail="Table not found")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{connection_id}/relationships")
async def get_relationships(
    connection_id: str,
    username: str = Depends(verify_token)
):
    """Get table relationships (simplified version)"""
    try:
        schema = db_manager.get_schema(connection_id)
        return {"relationships": schema.get("relationships", [])}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
