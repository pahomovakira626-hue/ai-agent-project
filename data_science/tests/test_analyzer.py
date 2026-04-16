import pytest
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stagnation_analyzer import (
    load_and_validate_data,
    detect_stagnation,
    generate_reports
)

class TestStagnationAnalyzer:
    
    def test_detect_stagnation_basic(self):
        """Тест: базовое обнаружение застоя"""
        data = {
            "child_id": ["C1", "C1", "C2", "C2"],
            "domain": ["A", "A", "B", "B"],
            "session_date": ["2026-01-01", "2026-02-01", "2026-01-01", "2026-02-01"],
            "assessment_score": [3, 3, 5, 5],
            "comment": ["", "", "", ""],
            "progress_flag": ["", "", "", ""]
        }
        df = pd.DataFrame(data)
        df["session_date"] = pd.to_datetime(df["session_date"])
        
        result = detect_stagnation(df, min_days=20)
        assert len(result) == 2
    
    def test_detect_stagnation_no_stagnation(self):
        """Тест: когда нет застоя (есть прогресс)"""
        data = {
            "child_id": ["C1", "C1"],
            "domain": ["A", "A"],
            "session_date": ["2026-01-01", "2026-02-01"],
            "assessment_score": [3, 5],
            "comment": ["", ""],
            "progress_flag": ["", ""]
        }
        df = pd.DataFrame(data)
        df["session_date"] = pd.to_datetime(df["session_date"])
        
        result = detect_stagnation(df, min_days=20)
        assert len(result) == 0
    
    def test_detect_stagnation_insufficient_data(self):
        """Тест: недостаточно данных (только одна запись)"""
        data = {
            "child_id": ["C1"],
            "domain": ["A"],
            "session_date": ["2026-01-01"],
            "assessment_score": [3],
            "comment": [""],
            "progress_flag": [""]
        }
        df = pd.DataFrame(data)
        df["session_date"] = pd.to_datetime(df["session_date"])
        
        result = detect_stagnation(df, min_days=20)
        assert len(result) == 0
    
    def test_risk_levels(self):
        """Тест: определение уровня риска"""
        data = {
            "child_id": ["C1", "C1"],
            "domain": ["A", "A"],
            "session_date": ["2026-01-01", "2026-02-01"],
            "assessment_score": [5, 4],
            "comment": ["", ""],
            "progress_flag": ["", ""]
        }
        df = pd.DataFrame(data)
        df["session_date"] = pd.to_datetime(df["session_date"])
        
        result = detect_stagnation(df, min_days=20)
        assert len(result) == 1
        assert result.iloc[0]["risk_level"] == "high"
    
    def test_load_and_validate_data_missing_column(self):
        """Тест: загрузка с отсутствующей колонкой или листом"""
        import tempfile

        data = {"wrong_column": [1, 2, 3]}
        df = pd.DataFrame(data)

        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            df.to_excel(tmp.name, index=False)
            tmp_path = tmp.name

        with pytest.raises(ValueError) as exc_info:
            load_and_validate_data(tmp_path)

        os.unlink(tmp_path)
        error_msg = str(exc_info.value).lower()
        # Проверяем, что ошибка связана с отсутствием листа 'sessions' ИЛИ отсутствием колонок
        assert "sessions" in error_msg or "missing column" in error_msg

def test_actual_data():
    """Тест на реальных данных (если файл существует)"""
    if os.path.exists("children_session.xlsx"):
        df = load_and_validate_data("children_session.xlsx")
        assert len(df) > 0
        assert "child_id" in df.columns
        assert "assessment_score" in df.columns
        assert "session_date" in df.columns

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
