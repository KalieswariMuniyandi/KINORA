
"""add document sha256 hash

Revision ID: f4b10e958fb4
Revises: 32b7d030121d
Create Date: 2026-12-28 19:17:28.052112
"""

from alembic import op
import sqlalchemy as sa


revision = 'f4b10e958fb4'
down_revision = '32b7d030121d'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('family_documents') as batch_op:
        batch_op.add_column(
            sa.Column('sha256_hash', sa.String(length=64), nullable=True)
        )
        batch_op.create_index(
            'ix_family_documents_sha256_hash',
            ['sha256_hash'],
            unique=False
        )


def downgrade():
    with op.batch_alter_table('family_documents') as batch_op:
        batch_op.drop_index('ix_family_documents_sha256_hash')
        batch_op.drop_column('sha256_hash')
