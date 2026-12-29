
"""Add mobile OTP fields

Revision ID: 32daa0cca25f
Revises: b33bbf14e39c
Create Date: 2026-12-28 10:38:54.244495
"""

from alembic import op
import sqlalchemy as sa


revision = '32daa0cca25f'
down_revision = 'b33bbf14e39c'
branch_labels = None
depends_on = None


def upgrade():

    with op.batch_alter_table('users', schema=None) as batch_op:

        batch_op.add_column(
            sa.Column(
                'phone_number',
                sa.String(length=15),
                nullable=True
            )
        )

        batch_op.add_column(
            sa.Column(
                'is_phone_verified',
                sa.Boolean(),
                nullable=False,
                server_default=sa.false()
            )
        )

        batch_op.create_index(
            batch_op.f('ix_users_phone_number'),
            ['phone_number'],
            unique=True
        )


def downgrade():

    with op.batch_alter_table('users', schema=None) as batch_op:

        batch_op.drop_index(
            batch_op.f('ix_users_phone_number')
        )

        batch_op.drop_column('is_phone_verified')
        batch_op.drop_column('phone_number')
