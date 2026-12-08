from sqlalchemy.orm import Session
from sqlalchemy import or_
from src.repository.base_repository import BaseRepository
from src.models import ContractModel, ContractStatusModel, PropertyModel, TenantModel
from src.repository.contract_repository import ContractRepository


class TenantRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, name: str, document_number: str) -> TenantModel:
        tenant = TenantModel(name=name, document_number=document_number)
        self.db.add(tenant)
        self.db.flush()
        return tenant

    def get_by_key(self, tenant_key: str) -> TenantModel | None:
        return self.db.query(TenantModel).filter(TenantModel.key == tenant_key).first()

    def get_by_document(self, document_number: str) -> TenantModel | None:
        return self.db.query(TenantModel).filter(TenantModel.document_number == document_number).first()

    def get_paginated(
        self,
        skip: int = 0,
        limit: int = 10,
        search_term: str | None = None,
        name: str | None = None,
        document_number: str | None = None,
        property_name: str | None = None,
        property_address: str | None = None,
        only_active_contracts: bool = False
    ) -> tuple[int, list[TenantModel]]:

        query = self.db.query(TenantModel)

        if search_term:
            query = query.filter(
                or_(
                    TenantModel.name.ilike(f"%{search_term}%"),
                    TenantModel.document_number.ilike(f"%{search_term}%")
                )
            )

        if name:
            query = query.filter(TenantModel.name.ilike(f"%{name}%"))
        if document_number:
            query = query.filter(TenantModel.document_number.ilike(f"%{document_number}%"))

        needs_contract_join = any([only_active_contracts, property_name, property_address])

        if needs_contract_join:
            query = query.join(ContractModel, ContractModel.tenant_id == TenantModel.id)

        if property_name or property_address:
            query = query.join(PropertyModel, ContractModel.property_id == PropertyModel.id)

        if property_name:
            query = query.filter(PropertyModel.property_name.ilike(f"%{property_name}%"))

        if property_address:
            query = query.filter(PropertyModel.address.ilike(f"%{property_address}%"))

        if only_active_contracts:
            query = query.join(
                ContractStatusModel, ContractModel.status_id == ContractStatusModel.id
            ).filter(ContractStatusModel.enumerator == "active")

        if needs_contract_join:
            query = query.distinct()

        total_count = query.count()
        items = (
            query.order_by(TenantModel.created_at.desc(), TenantModel.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return total_count, items

    def update(self, tenant_model: TenantModel, name: str, document_number: str) -> TenantModel:
        tenant_model.name = name
        tenant_model.document_number = document_number
        self.db.flush()
        return tenant_model

    def delete(self, tenant_model: TenantModel) -> None:
        contract_repository = ContractRepository(self.db)
        contracts = contract_repository.get_by_tenant_id(tenant_model.id)
        contract_repository.delete_many(contracts)
        self.db.delete(tenant_model)
        self.db.flush()