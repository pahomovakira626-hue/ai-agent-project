from fastapi import APIRouter, Depends
from app.data.analyzer import analyzer
from app.auth import get_current_user
from app import models
from datetime import datetime

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.get("/stagnation")
def get_stagnation_alerts(
    min_days: int = 28,
    current_user: models.User = Depends(get_current_user)
):
    """Получает уведомления о детях без прогресса"""
    
    stagnation_cases = analyzer.detect_stagnation(min_days)
    
    alerts = []
    for case in stagnation_cases:
        alerts.append({
            "type": "STAGNATION",
            "severity": case["risk_level"],
            "child_id": case["child_id"],
            "domain": case["domain"],
            "message": f"Нет прогресса в домене {case['domain']} уже {case['days_without_progress']} дней",
            "days": case["days_without_progress"],
            "last_score": case["last_score"],
            "prev_score": case["prev_score"],
            "date": datetime.now().isoformat()
        })
    
    return {
        "alerts": alerts,
        "total_alerts": len(alerts),
        "critical_count": len([a for a in alerts if a["severity"] == "high"]),
        "warning_count": len([a for a in alerts if a["severity"] == "medium"])
    }
