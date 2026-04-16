import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any
import os
import glob

class ChildrenDataAnalyzer:
    """Анализатор данных о детях с РАС/ОВЗ"""
    
    def __init__(self):
        # Ищем файлы с любыми именами, содержащими children_session и children_full
        session_files = glob.glob("children_session*.xlsx")
        full_files = glob.glob("children_full*.xlsx")
        
        self.session_file = session_files[0] if session_files else None
        self.full_file = full_files[0] if full_files else None
        
        self.sessions_df = None
        self.children_df = None
        self.load_data()
    
    def load_data(self):
        """Загружает данные из Excel файлов"""
        if self.session_file and os.path.exists(self.session_file):
            self.sessions_df = pd.read_excel(self.session_file, sheet_name="sessions")
            self.sessions_df['session_date'] = pd.to_datetime(self.sessions_df['session_date'])
            print(f"✅ Загружено {len(self.sessions_df)} записей сессий из {self.session_file}")
        else:
            print(f"⚠️ Файл сессий не найден")
        
        if self.full_file and os.path.exists(self.full_file):
            self.children_df = pd.read_excel(self.full_file, sheet_name="children_full_view")
            print(f"✅ Загружено {len(self.children_df)} записей о детях из {self.full_file}")
        else:
            print(f"⚠️ Файл с данными детей не найден")
    
    def get_child_progress(self, child_id: str) -> Dict:
        """Получает прогресс ребёнка по всем доменам"""
        if self.sessions_df is None:
            return {"error": "No data loaded"}
        
        child_data = self.sessions_df[self.sessions_df['child_id'] == child_id]
        if child_data.empty:
            return {"error": f"Child {child_id} not found"}
        
        progress = {}
        for domain in child_data['domain'].unique():
            domain_data = child_data[child_data['domain'] == domain].sort_values('session_date')
            progress[domain] = {
                "scores": domain_data['assessment_score'].tolist(),
                "dates": domain_data['session_date'].dt.strftime('%Y-%m-%d').tolist(),
                "comments": domain_data['comment'].fillna('').tolist(),
                "latest_score": int(domain_data['assessment_score'].iloc[-1]),
                "trend": self._calculate_trend(domain_data['assessment_score'].tolist())
            }
        
        return {
            "child_id": child_id,
            "age": int(child_data['age'].iloc[0]) if 'age' in child_data.columns else None,
            "diagnosis": child_data['diagnosis'].iloc[0] if 'diagnosis' in child_data.columns else None,
            "progress": progress
        }
    
    def _calculate_trend(self, scores: List[int]) -> str:
        """Определяет тренд развития"""
        if len(scores) < 2:
            return "insufficient_data"
        
        if scores[-1] > scores[-2]:
            return "improving"
        elif scores[-1] < scores[-2]:
            return "declining"
        else:
            return "stagnant"
    
    def detect_stagnation(self, min_days: int = 28) -> List[Dict]:
        """Находит детей без прогресса более min_days дней"""
        if self.sessions_df is None:
            return []
        
        results = []
        for (child_id, domain), group in self.sessions_df.groupby(['child_id', 'domain']):
            group = group.sort_values('session_date')
            if len(group) < 2:
                continue
            
            last = group.iloc[-1]
            prev = group.iloc[-2]
            
            days_diff = (last['session_date'] - prev['session_date']).days
            
            if last['assessment_score'] <= prev['assessment_score'] and days_diff >= min_days:
                results.append({
                    "child_id": child_id,
                    "domain": domain,
                    "last_score": int(last['assessment_score']),
                    "prev_score": int(prev['assessment_score']),
                    "days_without_progress": days_diff,
                    "last_comment": last['comment'] if pd.notna(last['comment']) else "",
                    "risk_level": "high" if last['assessment_score'] <= prev['assessment_score'] - 1 else "medium",
                    "last_date": last['session_date'].strftime('%Y-%m-%d')
                })
        
        return results
    
    def get_statistics(self) -> Dict:
        """Получает общую статистику"""
        if self.sessions_df is None:
            return {"error": "No data loaded"}
        
        return {
            "total_children": int(self.sessions_df['child_id'].nunique()),
            "total_sessions": len(self.sessions_df),
            "domains": self.sessions_df['domain'].unique().tolist(),
            "date_range": {
                "from": self.sessions_df['session_date'].min().strftime('%Y-%m-%d'),
                "to": self.sessions_df['session_date'].max().strftime('%Y-%m-%d')
            },
            "avg_score_by_domain": self.sessions_df.groupby('domain')['assessment_score'].mean().round(1).to_dict()
        }

# Создаём глобальный экземпляр
analyzer = ChildrenDataAnalyzer()
