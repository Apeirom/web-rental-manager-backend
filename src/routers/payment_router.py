from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from src.database.config import get_db
from typing import Optional

from src.dto.paginated_response import PaginatedResponseDTO
from src.dto.payment_dto import PaymentDTO
from src.schemas.payment_schema import PaymentCreateSchema, PaymentUpdateSchema
from src.controller.payment_controller import PaymentController
from src.utils.security import require_master_user

bearer_scheme = HTTPBearer()

payment_router = APIRouter(
    prefix="/payments",
    tags=["8. Pagamentos (Payments)"],
    dependencies=[Depends(bearer_scheme)]
)

@payment_router.post("", response_model=PaymentDTO, status_code=status.HTTP_201_CREATED)
def create_payment(schema: PaymentCreateSchema, db: Session = Depends(get_db)):
    controller = PaymentController(db)
    return controller.create_payment(schema)

@payment_router.get("/{payment_key}", response_model=PaymentDTO)
def get_payment(payment_key: str, db: Session = Depends(get_db)):
    controller = PaymentController(db)
    return controller.get_payment(payment_key)

@payment_router.put("/{payment_key}", response_model=PaymentDTO)
def update_payment(payment_key: str, schema: PaymentUpdateSchema, db: Session = Depends(get_db)):
    controller = PaymentController(db)
    return controller.update_payment(payment_key, schema)

@payment_router.delete(
    "/{payment_key}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_master_user)],
)
def delete_payment(payment_key: str, db: Session = Depends(get_db)):
    controller = PaymentController(db)
    controller.delete_payment(payment_key)

@payment_router.get("", response_model=PaginatedResponseDTO[PaymentDTO], response_model_exclude_none=True)
def list_payments(
    skip: int = 0,
    limit: int = 10,
    amount: Optional[float] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    is_linked: Optional[bool] = None,
    tenant_name: Optional[str] = None,
    owner_name: Optional[str] = None,
    real_estate_name: Optional[str] = None,
    property_name: Optional[str] = None,
    property_address: Optional[str] = None,
    db: Session = Depends(get_db)
):
    controller = PaymentController(db)
    return controller.get_paginated_payments(
        skip=skip,
        limit=limit,
        amount=amount,
        min_amount=min_amount,
        max_amount=max_amount,
        start_date=start_date,
        end_date=end_date,
        is_linked=is_linked,
        tenant_name=tenant_name,
        owner_name=owner_name,
        real_estate_name=real_estate_name,
        property_name=property_name,
        property_address=property_address,
    )
