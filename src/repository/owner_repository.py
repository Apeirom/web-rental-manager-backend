from sqlalchemy import or_
from sqlalchemy.orm import Session
from src.models import EquityParticipationModel, OwnerModel, PropertyModel
from src.repository.base_repository import BaseRepository

class OwnerRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)

   
    def get_by_key(self, owner_key: str) -> OwnerModel | None:
        return self.db.query(OwnerModel).filter(OwnerModel.key == owner_key).first()

    def get_paginated(
        self,
        skip: int = 0,
        limit: int = 10,
        search_term: str | None = None,
        name: str | None = None,
        document_number: str | None = None,
        property_name: str | None = None,
        property_address: str | None = None,
    ) -> tuple[int, list[OwnerModel]]:

        query = self.db.query(OwnerModel)

        if search_term:
            query = query.filter(
                or_(
                    OwnerModel.name.ilike(f"%{search_term}%"),
                    OwnerModel.document_number.ilike(f"%{search_term}%")
                )
            )

        if name:
            query = query.filter(OwnerModel.name.ilike(f"%{name}%"))

        if document_number:
            query = query.filter(OwnerModel.document_number.ilike(f"%{document_number}%"))

        if property_name or property_address:
            query = query.join(OwnerModel.equity_participations).join(
                EquityParticipationModel.property
            )

            if property_name:
                query = query.filter(PropertyModel.property_name.ilike(f"%{property_name}%"))

            if property_address:
                query = query.filter(PropertyModel.address.ilike(f"%{property_address}%"))

            query = query.distinct()

        total_count = query.count()
        items = (
            query.order_by(OwnerModel.created_at.desc(), OwnerModel.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return total_count, items
    
    def create(self, name: str, document_number: str | None = None) -> OwnerModel:
        new_owner = OwnerModel(
            name=name,
            document_number=document_number
        )
        self.db.add(new_owner)
        self.db.flush()
        return new_owner


    def update(self, owner_model: OwnerModel, name: str, document_number: str | None = None) -> OwnerModel:
        owner_model.name = name
        owner_model.document_number = document_number
        
        self.db.flush()
        return owner_model


    def delete(self, owner_model: OwnerModel) -> None:
        self.db.delete(owner_model)
        self.db.flush()