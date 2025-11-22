# routes/reminders.py - Endpoints para el sistema de recordatorios automáticos
# Este archivo maneja la configuración y envío de recordatorios por WhatsApp

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from ..database import get_db
from .. import crud, schemas, models
from ..utils.auth import get_current_company
from typing import List

# Crear el router para los endpoints de recordatorios
router = APIRouter()

@router.post("/send", response_model=schemas.ReminderSendResponse)
def send_reminders(company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Envía recordatorios automáticos a clientes con seña pendiente.

    Busca pedidos con seña pendiente que no han recibido recordatorio en el intervalo configurado,
    envía mensajes simulados y registra los logs.

    Args:
        company: Empresa autenticada via API key
        db: Sesión de base de datos

    Returns:
        ReminderSendResponse: Resultado del envío de recordatorios

    Raises:
        HTTPException 400: Si los recordatorios no están habilitados para la empresa
    """
    if not company.auto_reminders_enabled:
        raise HTTPException(status_code=400, detail="Los recordatorios automáticos no están habilitados para esta empresa")

    # Obtener pedidos pendientes
    orders = crud.get_orders_pending_deposits(db, company.id, company.reminder_interval_days)

    if not orders:
        return schemas.ReminderSendResponse(sent=0, details=[])

    sent_count = 0
    details = []

    for order in orders:
        customer_name = order.customer.name if order.customer else "Cliente desconocido"
        message = f"Hola {customer_name}, recordá abonar tu seña de ${order.deposit_required:.2f} para el pedido {order.id}."

        # Simular envío
        success = crud.send_whatsapp_message(customer_name, message)
        if success:
            # Crear log
            log = crud.create_reminder_log(db, schemas.ReminderLogCreate(
                order_id=order.id,
                company_id=company.id,
                customer_name=customer_name,
                message=message
            ))
            sent_count += 1
            details.append({
                "order_id": order.id,
                "client": customer_name,
                "message": message
            })

    return schemas.ReminderSendResponse(sent=sent_count, details=details)