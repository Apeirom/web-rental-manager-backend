from pydantic import BaseModel, ConfigDict
from typing import Literal, Optional

class PaymentDTO(BaseModel):
    key: str
    payment_date: str
    amount: float
    
    status: str
    extract_batch_key: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class ReconciliationCandidateDTO(PaymentDTO):
    match_type: Literal["exact_match", "same_date", "same_amount", "linked"]

class PaymentReconciliationDTO(BaseModel):
    status: str
    message: str
    candidates: Optional[list[ReconciliationCandidateDTO]] = None