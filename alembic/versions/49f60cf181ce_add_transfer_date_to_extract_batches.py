"""add_transfer_date_to_extract_batches

Revision ID: 49f60cf181ce
Revises: 1d6798c4befa
Create Date: 2026-12-29 23:25:23.554613

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '49f60cf181ce'
down_revision: Union[str, None] = '1d6798c4befa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('extract_batches', sa.Column('transfer_date', sa.Date(), nullable=True))
    op.create_index(op.f('ix_extract_batches_transfer_date'), 'extract_batches', ['transfer_date'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_extract_batches_transfer_date'), table_name='extract_batches')
    op.drop_column('extract_batches', 'transfer_date')
