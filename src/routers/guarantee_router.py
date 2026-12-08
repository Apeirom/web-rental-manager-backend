from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from src.database.config import get_db
from typing import Optional, Union, List

from src.dto.paginated_response import PaginatedResponseDTO

from src.dto.guarantee_dto import DepositDTO, GuarantorDTO, BailInsuranceDTO
from src.schemas.guarantee_schema import GuaranteeSchema
from src.controller.guarantee_controller import GuaranteeController
from src.utils.security import require_master_user

bearer_scheme = HTTPBearer()

guarantee_router = APIRouter(
    prefix="/guarantees",
    tags=["6. Garantias (Guarantees)"],
    dependencies=[Depends(bearer_scheme)]
)


@guarantee_router.post("", response_model=Union[GuarantorDTO, DepositDTO, BailInsuranceDTO], status_code=status.HTTP_201_CREATED)
def create_guarantee(schema: GuaranteeSchema, db: Session = Depends(get_db)):
    return GuaranteeController(db).create_guarantee(schema)

@guarantee_router.get("", response_model=PaginatedResponseDTO[Union[GuarantorDTO, DepositDTO, BailInsuranceDTO]])
def list_guarantees(
    skip: int = 0,
    limit: int = 10,
    guarantee_type: Optional[str] = None,
    guarantee_types: Optional[List[str]] = Query(None),
    search_term: Optional[str] = None,
    guarantor_name: Optional[str] = None,
    guarantor_document_number: Optional[str] = None,
    insurance_company: Optional[str] = None,
    db: Session = Depends(get_db)
):
    selected_types = guarantee_types
    if not selected_types and guarantee_type:
        selected_types = [guarantee_type]

    return GuaranteeController(db).get_paginated_guarantees(
        skip=skip,
        limit=limit,
        guarantee_types=selected_types,
        search_term=search_term,
        guarantor_name=guarantor_name,
        guarantor_document_number=guarantor_document_number,
        insurance_company=insurance_company,
    )

@guarantee_router.get("/{guarantee_key}", response_model=Union[GuarantorDTO, DepositDTO, BailInsuranceDTO])
def get_guarantee(guarantee_key: str, db: Session = Depends(get_db)):
    return GuaranteeController(db).get_guarantee(guarantee_key)

@guarantee_router.put("/{guarantee_key}", response_model=Union[GuarantorDTO, DepositDTO, BailInsuranceDTO])
def update_guarantee(guarantee_key: str, schema: GuaranteeSchema, db: Session = Depends(get_db)):
    return GuaranteeController(db).update_guarantee(guarantee_key, schema)

@guarantee_router.delete(
    "/{guarantee_key}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_master_user)],
)
def delete_guarantee(guarantee_key: str, db: Session = Depends(get_db)):
    GuaranteeController(db).delete_guarantee(guarantee_key)
