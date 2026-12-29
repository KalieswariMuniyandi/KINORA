
"""Make user email optional

Revision ID: a0b3c692ed21
Revises: f8ee225373e3
"""

from alembic import op
import sqlalchemy as sa


revision = 'a0b3c692ed21'
down_revision = 'f8ee225373e3'
branch_labels = None
depends_on = None


def upgrade():

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column(
            'email',
            existing_type=sa.String(length=255),
            nullable=True
        )


def downgrade():

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column(
            'email',
            existing_type=sa.String(length=255),
            nullable=False
        )
