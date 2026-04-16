from sqlalchemy.orm import Session
from app import models, schemas, crud

class TaskService:
    @staticmethod
    def create_task(db: Session, task_data: schemas.TaskCreate, user_id: int = None) -> models.Task:
        return crud.create_task(db, task_data, user_id)
    
    @staticmethod
    def get_task(db: Session, task_id: int) -> models.Task:
        return crud.get_task(db, task_id)
    
    @staticmethod
    def get_all_tasks(db: Session, skip: int = 0, limit: int = 100) -> list[models.Task]:
        return crud.get_tasks(db, skip, limit)
    
    @staticmethod
    def update_task_status(db: Session, task_id: int, status: str, result: str = None, error: str = None):
        return crud.update_task_status(db, task_id, status, result, error)
