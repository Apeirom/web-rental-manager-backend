from datetime import date
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import or_
from src.models import (
    ContractModel,
    ContractStatusModel,
    EquityParticipationModel,
    ExtractBatchModel,
    ExtractModel,
    OwnerModel,
    PropertyModel,
    RealEstateModel,
    TenantModel,
)
from src.repository.base_repository import BaseRepository 

class ExtractBatchRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        total_net_transfer: float,
        file_path: str | None = None,
        transfer_date: date | None = None,
    ) -> ExtractBatchModel:
        batch = ExtractBatchModel(
            total_net_transfer=total_net_transfer,
            file_path=file_path,
            transfer_date=transfer_date,
        )
        self.db.add(batch)
        self.db.flush()
        return batch

    def update_transfer_date(
        self,
        batch_model: ExtractBatchModel,
        transfer_date: date | None,
    ) -> None:
        batch_model.transfer_date = transfer_date
        self.db.flush()

    def get_by_key(self, batch_key: str) -> ExtractBatchModel | None:
        return self.db.query(ExtractBatchModel).filter(ExtractBatchModel.key == batch_key).first()

    def get_by_ids(self, batch_ids: set[int]) -> list[ExtractBatchModel]:
        if not batch_ids:
            return []
        return (
            self.db.query(ExtractBatchModel)
            .filter(ExtractBatchModel.id.in_(batch_ids))
            .all()
        )

    def unlink_payment(self, batch_model: ExtractBatchModel) -> None:
        batch_model.payment_id = None
        self.db.flush()

    def unlink_by_id(self, batch_id: int) -> None:
        batch = self.db.query(ExtractBatchModel).filter(
            ExtractBatchModel.id == batch_id
        ).first()
        if batch is not None:
            self.unlink_payment(batch)

    def update_total(self, batch_model: ExtractBatchModel, new_total: float) -> None:
        if batch_model.total_net_transfer != new_total:
            batch_model.payment_id = None
            
        batch_model.total_net_transfer = new_total
        self.db.flush()

    def update_after_extract_deletion(
        self,
        batch_model: ExtractBatchModel,
        remaining_extracts: list[ExtractModel],
    ) -> None:
        batch_model.payment_id = None
        if remaining_extracts:
            batch_model.total_net_transfer = round(
                sum(extract.net_transfer for extract in remaining_extracts),
                2,
            )
        else:
            self.db.delete(batch_model)
        self.db.flush()

    def get_paginated(
        self,
        skip: int = 0,
        limit: int = 10,
        search_term: str | None = None,
        only_active_contracts: bool = False,
        is_reconciled: bool | None = None,
        tenant_name: str | None = None,
        owner_name: str | None = None,
        real_estate_name: str | None = None,
        property_name: str | None = None,
        property_address: str | None = None,
        room_name: str | None = None,
        month_ref: int | None = None,
        year_ref: int | None = None,
    ) -> tuple[int, list[ExtractBatchModel]]:

        query = self.db.query(ExtractBatchModel).options(
            selectinload(ExtractBatchModel.extracts)
            .joinedload(ExtractModel.contract)
            .joinedload(ContractModel.property)
            .selectinload(PropertyModel.equity_participations)
            .joinedload(EquityParticipationModel.owner)
        )

        needs_extract_join = any([
            search_term,
            only_active_contracts,
            tenant_name,
            owner_name,
            real_estate_name,
            property_name,
            property_address,
            room_name,
            month_ref is not None,
            year_ref is not None,
        ])

        needs_contract_join = any([
            search_term,
            only_active_contracts,
            tenant_name,
            owner_name,
            real_estate_name,
            property_name,
            property_address,
            room_name,
        ])

        if needs_extract_join:
            query = query.join(ExtractBatchModel.extracts)

        if needs_contract_join:
            query = query.join(ExtractModel.contract)

        joined_property = False
        joined_tenant = False
        joined_real_estate = False
        joined_owner = False

        if search_term or property_name or property_address or owner_name:
            query = query.outerjoin(ContractModel.property)
            joined_property = True

        if search_term or tenant_name:
            query = query.outerjoin(ContractModel.tenant)
            joined_tenant = True

        if search_term or real_estate_name:
            query = query.outerjoin(ContractModel.real_estate)
            joined_real_estate = True

        if search_term or owner_name:
            if not joined_property:
                query = query.outerjoin(ContractModel.property)
                joined_property = True
            query = query.outerjoin(PropertyModel.equity_participations).outerjoin(
                EquityParticipationModel.owner
            )
            joined_owner = True

        if search_term:
            query = query.filter(
                or_(
                    PropertyModel.property_name.ilike(f"%{search_term}%"),
                    PropertyModel.address.ilike(f"%{search_term}%"),
                    TenantModel.name.ilike(f"%{search_term}%"),
                    ContractModel.room_name.ilike(f"%{search_term}%"),
                    RealEstateModel.name.ilike(f"%{search_term}%"),
                    OwnerModel.name.ilike(f"%{search_term}%"),
                )
            )

        if tenant_name and joined_tenant:
            query = query.filter(TenantModel.name.ilike(f"%{tenant_name}%"))

        if owner_name and joined_owner:
            query = query.filter(OwnerModel.name.ilike(f"%{owner_name}%"))

        if real_estate_name and joined_real_estate:
            query = query.filter(RealEstateModel.name.ilike(f"%{real_estate_name}%"))

        if property_name and joined_property:
            query = query.filter(PropertyModel.property_name.ilike(f"%{property_name}%"))

        if property_address and joined_property:
            query = query.filter(PropertyModel.address.ilike(f"%{property_address}%"))

        if room_name:
            query = query.filter(ContractModel.room_name.ilike(f"%{room_name}%"))

        if month_ref is not None:
            query = query.filter(ExtractModel.month_ref == month_ref)

        if year_ref is not None:
            query = query.filter(ExtractModel.year_ref == year_ref)

        if only_active_contracts:
            query = query.join(
                ContractStatusModel, ContractModel.status_id == ContractStatusModel.id
            ).filter(ContractStatusModel.enumerator == "active")

        if is_reconciled is True:
            query = query.filter(ExtractBatchModel.payment_id.isnot(None))
        elif is_reconciled is False:
            query = query.filter(ExtractBatchModel.payment_id.is_(None))

        query = query.distinct()

        total_count = query.count()
        items = (
            query.order_by(ExtractBatchModel.created_at.desc(), ExtractBatchModel.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return total_count, items

    def delete(self, batch_model: ExtractBatchModel) -> None:
        batch_model.payment_id = None
        self.db.delete(batch_model)
        self.db.flush()