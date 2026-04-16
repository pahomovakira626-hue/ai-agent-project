import asyncio
import logging
from app.tasks.service import TaskService
from app.database import SessionLocal

logger = logging.getLogger(__name__)

async def process_task_async(task_id: int, input_text: str):
    """Асинхронная обработка задачи (имитация работы AI)"""
    
    logger.info(f"Начата обработка задачи {task_id}")
    
    # Имитация длительной обработки
    await asyncio.sleep(5)
    
    db = SessionLocal()
    try:
        # Здесь будет реальная логика AI-агента
        result_text = f"Обработан запрос: {input_text[:100]}...\n\n"
        result_text += "Рекомендации:\n"
        result_text += "1. Провести дополнительную диагностику\n"
        result_text += "2. Составить индивидуальную программу\n"
        result_text += "3. Назначить регулярные занятия"
        
        TaskService.update_task_status(
            db, task_id, 
            status="completed", 
            result=result_text
        )
        logger.info(f"Задача {task_id} успешно обработана")
        
    except Exception as e:
        logger.error(f"Ошибка обработки задачи {task_id}: {e}")
        TaskService.update_task_status(db, task_id, status="failed", error=str(e))
    finally:
        db.close()

def process_task_sync(task_id: int, input_text: str):
    """Синхронная обёртка для асинхронной функции"""
    asyncio.run(process_task_async(task_id, input_text))
