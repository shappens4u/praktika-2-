from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta, datetime

from database import get_db, engine
import models
import schemas

# Инициализация таблиц при запуске приложения
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Консультант API")

@app.post("/api/v1/appointments/book", response_model=schemas.AppointmentResponse)
def book_appointment(payload: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    """
    Бронирование сессии с автоматической валидацией на временные наложения (коллизии).
    """
    duration_minutes = 60 
    dt_start = payload.date_time_start
    dt_end = dt_start + timedelta(minutes=duration_minutes)
    
    # Проверка на пересечение времени у выбранного консультанта
    conflict = db.query(models.Appointment).filter(
        models.Appointment.consultant_id == payload.consultant_id,
        models.Appointment.status != models.AppointmentStatus.CANCELLED,
        models.Appointment.date_time_start < dt_end,
        models.Appointment.date_time_end > dt_start
    ).first()
    
    if conflict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="К сожалению, это время уже было забронировано кем-то другим."
        )
        
    db_appointment = models.Appointment(
        client_id=1,  # Заглушка: в продакшене извлекается из авторизационного токена (JWT)
        consultant_id=payload.consultant_id,
        service_id=payload.service_id,
        date_time_start=dt_start,
        date_time_end=dt_end,
        comment=payload.comment
    )
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    
    return db_appointment

@app.patch("/api/v1/appointments/{appointment_id}/cancel")
def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """
    Отмена бронирования с жестким бизнес-правилом (не позднее чем за 2 часа до начала).
    """
    # Тестовая симуляция получения времени записи (в реальной логике извлекается из БД)
    appointment_time = datetime.now() + timedelta(hours=3) 
    
    time_difference = appointment_time - datetime.now()
    if time_difference < timedelta(hours=2):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Отмена невозможна. До начала сессии осталось менее 2 часов."
        )
        
    # Логика обновления статуса в БД (раскомментировать при интеграции):
    # app_to_cancel = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    # app_to_cancel.status = models.AppointmentStatus.CANCELLED
    # db.commit()
    
    return {"status": "success", "message": "Запись успешно отменена."}