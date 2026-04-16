from app.data.analyzer import analyzer

class ChildrenService:
    @staticmethod
    def get_all_children():
        if analyzer.sessions_df is None:
            return []
        return analyzer.sessions_df['child_id'].unique().tolist()
    
    @staticmethod
    def get_child_progress(child_id: str):
        return analyzer.get_child_progress(child_id)
    
    @staticmethod
    def detect_stagnation(min_days: int = 28):
        return analyzer.detect_stagnation(min_days)
    
    @staticmethod
    def get_statistics():
        return analyzer.get_statistics()
