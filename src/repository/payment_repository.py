from sqlalchemy import or_
from sqlalchemy.orm import Session
from src.models import (
    ContractModel,
    EquityParticipationModel,
    ExtractBatchModel,
    ExtractModel,
    OwnerModel,
    PaymentModel,
    PropertyModel,
    RealEstateModel,
    TenantModel,
)
from src.repository.base_repository import BaseRepository

class PaymentRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, payment_date: str, amount: float) -> PaymentModel:
        payment = PaymentModel(
            payment_date=payment_date,
            amount=amount,
        )
        self.db.add(payment)
        self.db.flush()
        return payment
    
    def get_by_key(self, key: str) -> PaymentModel | None:
        return self.db.query(PaymentModel).filter(PaymentModel.key == key).first()

    def get_by_date_and_amount(self, payment_date: str, amount: float) -> list[PaymentModel]:
        return (
            self.db.query(PaymentModel)
            .filter(
                PaymentModel.payment_date == payment_date,
                PaymentModel.amount == amount
            )
            .all()
        )
    
    def update(
        self, 
        payment_model: PaymentModel, 
        payment_date: str | None = None, 
        amount: float | None = None, 
        extract_batch: ExtractBatchModel | None = None
    ) -> PaymentModel:
        
        payment_model.payment_date = payment_date
        payment_model.amount = amount    
        payment_model.extract_batch = extract_batch

        self.db.flush()
        return payment_model
    
    def delete(self, payment_model: PaymentModel) -> None:
        if payment_model.extract_batch is not None:
            payment_model.extract_batch.payment_id = None
        self.db.delete(payment_model)
        self.db.flush()

    def get_reconciliation_candidates(
        self,
        amount: float,
        transfer_date: str | None = None,
        limit: int = 50,
    ) -> list[PaymentModel]:
        query = self.db.query(PaymentModel).filter(~PaymentModel.extract_batch.has())

        if transfer_date is not None:
            query = query.filter(
                or_(
                    PaymentModel.amount == amount,
                    PaymentModel.payment_date == transfer_date,
                )
            )
        else:
            query = query.filter(PaymentModel.amount == amount)

        return (
            query.order_by(PaymentModel.payment_date.desc(), PaymentModel.id.desc())
            .limit(limit)
            .all()
        )

    def get_paginated(
        self,
        skip: int = 0,
        limit: int = 10,
        amount: float | None = None,
        min_amount: float | None = None,
        max_amount: float | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        is_linked: bool | None = None,
        tenant_name: str | None = None,
        owner_name: str | None = None,
        real_estate_name: str | None = None,
        property_name: str | None = None,
        property_address: str | None = None,
    ) -> tuple[int, list[PaymentModel]]:
        query = self.db.query(PaymentModel)

        if amount is not None:
            query = query.filter(PaymentModel.amount == amount)

        if min_amount is not None:
            query = query.filter(PaymentModel.amount >= min_amount)

        if max_amount is not None:
            query = query.filter(PaymentModel.amount <= max_amount)

        if start_date:
            query = query.filter(PaymentModel.payment_date >= start_date)

        if end_date:
            query = query.filter(PaymentModel.payment_date <= end_date)

        if is_linked is True:
            query = query.filter(PaymentModel.extract_batch.has())
        elif is_linked is False:
            query = query.filter(~PaymentModel.extract_batch.has())

        needs_relation_join = any([
            tenant_name,
            owner_name,
            real_estate_name,
            property_name,
            property_address,
        ])

        if needs_relation_join:
            query = (
                query.join(PaymentModel.extract_batch)
                .join(ExtractBatchModel.extracts)
                .join(ExtractModel.contract)
            )

            joined_property = False
            if property_name or property_address or owner_name:
                query = query.join(ContractModel.property)
                joined_property = True

            if tenant_name:
                query = query.join(ContractModel.tenant).filter(
                    TenantModel.name.ilike(f"%{tenant_name}%")
                )

            if owner_name and joined_property:
                query = (
                    query.join(PropertyModel.equity_participations)
                    .join(EquityParticipationModel.owner)
                    .filter(OwnerModel.name.ilike(f"%{owner_name}%"))
                )

            if real_estate_name:
                query = query.join(ContractModel.real_estate).filter(
                    RealEstateModel.name.ilike(f"%{real_estate_name}%")
                )

            if property_name and joined_property:
                query = query.filter(PropertyModel.property_name.ilike(f"%{property_name}%"))

            if property_address and joined_property:
                query = query.filter(PropertyModel.address.ilike(f"%{property_address}%"))

            query = query.distinct()

        total = query.count()
        items = (
            query.order_by(PaymentModel.payment_date.desc(), PaymentModel.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return total, items
