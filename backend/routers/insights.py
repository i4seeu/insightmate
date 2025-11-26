from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from database import db_manager
from routers.auth import verify_token
import json
from datetime import datetime

router = APIRouter()

class InsightRequest(BaseModel):
    query_id: str
    chart_type: Optional[str] = "bar"  # bar, line, pie, scatter

class InsightResponse(BaseModel):
    insight_id: str
    summary: str
    chart_data: Dict[str, Any]
    chart_type: str
    key_metrics: Dict[str, Any]

class DashboardItem(BaseModel):
    item_id: str
    title: str
    chart_type: str
    query_id: str
    created_at: str

# Simple in-memory storage for insights and dashboard
insights_db = {}
dashboard_db = {}

@router.post("/generate", response_model=InsightResponse)
async def generate_insight(
    request: InsightRequest,
    username: str = Depends(verify_token)
):
    """Generate insights and visualizations from query results"""
    try:
        insight_id = f"insight_{len(insights_db) + 1}"
        
        # Get query results (simplified - in production, you'd fetch from query execution)
        # For now, we'll generate sample data
        sample_data = [
            {"branch_name": "Blantyre", "total_deposits": 193000},
            {"branch_name": "Lilongwe", "total_deposits": 197000},
            {"branch_name": "Mzuzu", "total_deposits": 122300}
        ]
        
        # Generate summary
        total_deposits = sum(item["total_deposits"] for item in sample_data)
        top_branch = max(sample_data, key=lambda x: x["total_deposits"])
        top_branch_percentage = (top_branch["total_deposits"] / total_deposits) * 100
        
        summary = f"The total deposits for September were ${total_deposits:,}, with {top_branch['branch_name']} branch contributing {top_branch_percentage:.1f}%."
        
        # Generate chart data
        chart_data = {
            "labels": [item["branch_name"] for item in sample_data],
            "datasets": [{
                "label": "Total Deposits",
                "data": [item["total_deposits"] for item in sample_data],
                "backgroundColor": ["#3B82F6", "#10B981", "#F59E0B"]
            }]
        }
        
        # Key metrics
        key_metrics = {
            "total_deposits": total_deposits,
            "top_branch": top_branch["branch_name"],
            "top_branch_percentage": round(top_branch_percentage, 1),
            "branch_count": len(sample_data)
        }
        
        # Store insight
        insights_db[insight_id] = {
            "insight_id": insight_id,
            "query_id": request.query_id,
            "summary": summary,
            "chart_data": chart_data,
            "chart_type": request.chart_type,
            "key_metrics": key_metrics,
            "user_id": username,
            "created_at": datetime.now().isoformat()
        }
        
        return InsightResponse(
            insight_id=insight_id,
            summary=summary,
            chart_data=chart_data,
            chart_type=request.chart_type,
            key_metrics=key_metrics
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{insight_id}")
async def get_insight(
    insight_id: str,
    username: str = Depends(verify_token)
):
    """Get insight details"""
    if insight_id not in insights_db:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    return insights_db[insight_id]

@router.get("/")
async def list_insights(
    username: str = Depends(verify_token),
    limit: int = 50
):
    """List user's insights"""
    user_insights = [
        insight for insight in insights_db.values() 
        if insight.get("user_id") == username
    ]
    return {"insights": user_insights[:limit]}

@router.post("/dashboard/pin")
async def pin_to_dashboard(
    insight_id: str,
    title: str,
    username: str = Depends(verify_token)
):
    """Pin an insight to the dashboard"""
    if insight_id not in insights_db:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    item_id = f"dashboard_item_{len(dashboard_db) + 1}"
    
    dashboard_db[item_id] = {
        "item_id": item_id,
        "title": title,
        "chart_type": insights_db[insight_id]["chart_type"],
        "query_id": insights_db[insight_id]["query_id"],
        "insight_id": insight_id,
        "user_id": username,
        "created_at": datetime.now().isoformat()
    }
    
    return {"message": "Insight pinned to dashboard", "item_id": item_id}

@router.get("/dashboard/items")
async def get_dashboard_items(
    username: str = Depends(verify_token)
):
    """Get dashboard items for user"""
    user_items = [
        item for item in dashboard_db.values() 
        if item.get("user_id") == username
    ]
    return {"items": user_items}

@router.delete("/dashboard/{item_id}")
async def remove_from_dashboard(
    item_id: str,
    username: str = Depends(verify_token)
):
    """Remove item from dashboard"""
    if item_id not in dashboard_db:
        raise HTTPException(status_code=404, detail="Dashboard item not found")
    
    if dashboard_db[item_id]["user_id"] != username:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    del dashboard_db[item_id]
    return {"message": "Item removed from dashboard"}

@router.delete("/{insight_id}")
async def delete_insight(
    insight_id: str,
    username: str = Depends(verify_token)
):
    """Delete an insight"""
    if insight_id not in insights_db:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    if insights_db[insight_id]["user_id"] != username:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    del insights_db[insight_id]
    return {"message": "Insight deleted successfully"}
