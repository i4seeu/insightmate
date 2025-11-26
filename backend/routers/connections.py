from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from database import db_manager
from routers.auth import verify_token

router = APIRouter()

class ConnectionConfig(BaseModel):
    id: str
    name: str
    type: str  # oracle, mysql, excel, csv
    host: Optional[str] = None
    port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    database: Optional[str] = None
    service_name: Optional[str] = None
    file_path: Optional[str] = None

class ConnectionTest(BaseModel):
    connection_id: str

class ConnectionResponse(BaseModel):
    id: str
    name: str
    type: str
    status: str
    created_at: str

@router.post("/create")
async def create_connection(
    config: ConnectionConfig,
    username: str = Depends(verify_token)
):
    """Create a new database connection"""
    try:
        connection_id = db_manager.create_connection(config.dict())
        return {
            "message": "Connection created successfully",
            "connection_id": connection_id
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/test")
async def test_connection(
    config: ConnectionConfig,
    username: str = Depends(verify_token)
):
    """Test database connection"""
    try:
        is_valid = db_manager.test_connection(config.dict())
        if is_valid:
            return {"message": "Connection successful", "status": "success"}
        else:
            return {"message": "Connection failed", "status": "error"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/list")
async def list_connections(username: str = Depends(verify_token)):
    """List all connections for the user"""
    # In a real application, you'd store connections per user
    connections = []
    for conn_id, conn in db_manager.connections.items():
        connections.append({
            "id": conn_id,
            "name": f"Connection {conn_id}",
            "type": "database",  # You'd store this info
            "status": "active",
            "created_at": "2024-01-01T00:00:00Z"
        })
    return {"connections": connections}

@router.delete("/{connection_id}")
async def delete_connection(
    connection_id: str,
    username: str = Depends(verify_token)
):
    """Delete a connection"""
    if connection_id in db_manager.connections:
        del db_manager.connections[connection_id]
        return {"message": "Connection deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Connection not found")

@router.get("/{connection_id}/status")
async def get_connection_status(
    connection_id: str,
    username: str = Depends(verify_token)
):
    """Get connection status"""
    if connection_id in db_manager.connections:
        return {"status": "active", "connection_id": connection_id}
    else:
        raise HTTPException(status_code=404, detail="Connection not found")
