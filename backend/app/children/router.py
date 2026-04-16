from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from app.data.analyzer import analyzer
from app.auth import get_current_user
from app import models

router = APIRouter(prefix="/children", tags=["children"])

@router.get("/")
def get_all_children(current_user: models.User = Depends(get_current_user)):
    """Получить список всех детей"""
    if analyzer.sessions_df is None:
        raise HTTPException(status_code=404, detail="No data loaded")
    
    children = analyzer.sessions_df['child_id'].unique().tolist()
    return {"children": children, "total": len(children)}

@router.get("/{child_id}")
def get_child_progress(child_id: str, current_user: models.User = Depends(get_current_user)):
    """Получить прогресс конкретного ребёнка"""
    progress = analyzer.get_child_progress(child_id)
    if "error" in progress:
        raise HTTPException(status_code=404, detail=progress["error"])
    return progress

@router.get("/stagnation/detect")
def detect_stagnation(min_days: int = 28, current_user: models.User = Depends(get_current_user)):
    """Найти детей без прогресса"""
    results = analyzer.detect_stagnation(min_days)
    return {
        "stagnation_cases": results,
        "total_cases": len(results),
        "min_days_required": min_days
    }

@router.get("/statistics/overview")
def get_statistics(current_user: models.User = Depends(get_current_user)):
    """Получить общую статистику"""
    stats = analyzer.get_statistics()
    return stats
