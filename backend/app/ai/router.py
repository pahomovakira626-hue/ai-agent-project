from fastapi import APIRouter, Depends, HTTPException
from app.ai.gigachat_client import ai_client
from app.data.analyzer import analyzer
from app.auth import get_current_user
from app import models

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/recommendations/{child_id}")
async def get_recommendations(
    child_id: str,
    current_user: models.User = Depends(get_current_user)
):
    """Генерирует AI-рекомендации для ребёнка"""
    
    child_data = analyzer.get_child_progress(child_id)
    
    if "error" in child_data:
        raise HTTPException(status_code=404, detail=child_data["error"])
    
    recommendations = await ai_client.generate_recommendations(child_data)
    
    return {
        "child_id": child_id,
        "recommendations": recommendations,
        "generated_by": "AI Agent"
    }
