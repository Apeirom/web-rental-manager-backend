from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, update
from src.repository.base_repository import BaseRepository
from src.models import (
    ContractModel,
    ContractStatusModel,
    EquityParticipationModel,
    GuaranteeModel,
    OwnerModel,
    PropertyModel,
    RealEstateModel,
    TenantModel,
)
from src.repository.contract_status_event_repository import (
    ContractStatusEventRepository,
)
from src.repository.extract_repository import ExtractRepository

class ContractRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self, 
        rent_amount: float, 
        room_name: str | None, 
        status: ContractStatusModel, 
        file_path: str | None, 
        property: PropertyModel, 
        tenant: TenantModel, 
        real_estate: RealEstateModel | None, 
        guarantee: GuaranteeModel | None
    ) -> ContractModel:
        contract = ContractModel(
            rent_amount=rent_amount,
            room_name=room_name,
            status=status,
            file_path=file_path,
            property=property,
            tenant=tenant,
            real_estate=real_estate,
            guarantee=guarantee
        )
        self.db.add(contract)
        self.db.flush()
        return contract

    def get_by_key(self, contract_key: str) -> ContractModel | None:
        return self.db.query(ContractModel).filter(ContractModel.key == contract_key).first()

    def get_by_property_id(self, property_id: int) -> list[ContractModel]:
        return (
            self.db.query(ContractModel)
            .filter(ContractModel.property_id == property_id)
            .all()
        )

    def get_by_property_ids(self, property_ids: set[int]) -> list[ContractModel]:
        if not property_ids:
            return []
        return (
            self.db.query(ContractModel)
            .filter(ContractModel.property_id.in_(property_ids))
            .all()
        )

    def get_by_tenant_id(self, tenant_id: int) -> list[ContractModel]:
        return (
            self.db.query(ContractModel)
            .filter(ContractModel.tenant_id == tenant_id)
            .all()
        )

    def get_by_guarantee_id(self, guarantee_id: int) -> list[ContractModel]:
        return (
            self.db.query(ContractModel)
            .filter(ContractModel.guarantee_id == guarantee_id)
            .all()
        )

    def count_by_guarantee_id(self, guarantee_id: int) -> int:
        return (
            self.db.query(ContractModel)
            .filter(ContractModel.guarantee_id == guarantee_id)
            .count()
        )

    def clear_real_estate_reference(self, real_estate_id: int) -> None:
        self.db.execute(
            update(ContractModel)
            .where(ContractModel.real_estate_id == real_estate_id)
            .values(real_estate_id=None)
        )
        self.db.flush()

    def update_file_path(
        self,
        contract_model: ContractModel,
        file_path: str,
    ) -> ContractModel:
        contract_model.file_path = file_path
        self.db.flush()
        return contract_model

    def update(
        self, 
        contract_model: ContractModel, 
        rent_amount: float, 
        room_name: str | None, 
        status: ContractStatusModel, 
        file_path: str | None, 
        property: PropertyModel, 
        tenant: TenantModel, 
        real_estate: RealEstateModel | None, 
        guarantee: GuaranteeModel | None
    ) -> ContractModel:
        contract_model.rent_amount = rent_amount
        contract_model.room_name = room_name
        contract_model.status = status
        contract_model.file_path = file_path
        contract_model.property = property
        contract_model.tenant = tenant
        contract_model.real_estate = real_estate
        contract_model.guarantee = guarantee
        self.db.flush()
        return contract_model

    def delete(self, contract_model: ContractModel) -> None:
        self.delete_many([contract_model])

    def delete_many(self, contracts: list[ContractModel]) -> None:
        if not contracts:
            return

        extract_repository = ExtractRepository(self.db)
        contract_status_event_repository = ContractStatusEventRepository(self.db)
        contract_ids = {contract.id for contract in contracts}
        extracts = extract_repository.get_by_contract_ids(contract_ids)
        extract_repository.delete_many(extracts)
        contract_status_event_repository.delete_by_contract_ids(contract_ids)

        for contract in contracts:
            self.db.delete(contract)
        self.db.flush()

    def get_paginated(
        self,
        skip: int = 0,
        limit: int = 10,
        search_term: str | None = None,
        room_name: str | None = None,
        property_name: str | None = None,
        property_address: str | None = None,
        tenant_name: str | None = None,
        owner_name: str | None = None,
        real_estate_name: str | None = None,
        guarantee_type: str | None = None,
        status: str | None = None
    ) -> tuple[int, list[ContractModel]]:

        query = self.db.query(ContractModel).options(
            joinedload(ContractModel.property),
            joinedload(ContractModel.tenant),
            joinedload(ContractModel.real_estate),
            joinedload(ContractModel.status),
            joinedload(ContractModel.guarantee),
        )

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

        if owner_name:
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
                )
            )

        if room_name:
            query = query.filter(ContractModel.room_name.ilike(f"%{room_name}%"))

        if property_name and joined_property:
            query = query.filter(PropertyModel.property_name.ilike(f"%{property_name}%"))

        if property_address and joined_property:
            query = query.filter(PropertyModel.address.ilike(f"%{property_address}%"))

        if tenant_name and joined_tenant:
            query = query.filter(TenantModel.name.ilike(f"%{tenant_name}%"))

        if owner_name and joined_owner:
            query = query.filter(OwnerModel.name.ilike(f"%{owner_name}%"))

        if real_estate_name and joined_real_estate:
            query = query.filter(RealEstateModel.name.ilike(f"%{real_estate_name}%"))

        if guarantee_type:
            query = query.join(ContractModel.guarantee).filter(
                GuaranteeModel.type == guarantee_type
            )

        if status:
            query = query.join(ContractModel.status).filter(
                ContractStatusModel.enumerator == status
            )

        if joined_owner:
            query = query.distinct()

        total_count = query.count()
        items = (
            query.order_by(ContractModel.created_at.desc(), ContractModel.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return total_count, items
