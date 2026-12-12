from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.category import CategoryServices
from app.services.task import TaskServices


def get_task_service(db: Session = Depends(get_db)):
    """Функция для инъекции зависимости TaskServices"""
    return TaskServices(db)


def get_category_service(db: Session = Depends(get_db)):
    return CategoryServices(db)
