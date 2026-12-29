
"""Create mobile OTP table

Revision ID: f8ee225373e3
Revises: 32daa0cca25f
"""

from alembic import op
import sqlalchemy as sa


revision = 'f8ee225373e3'
down_revision = '32daa0cca25f'
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        'mobile_otps',

        sa.Column(
            'id',
            sa.Integer(),
            primary_key=True
        ),

        sa.Column(
            'user_id',
            sa.Integer(),
            sa.ForeignKey('users.id', ondelete='CASCADE'),
            nullable=False
        ),

        sa.Column(
            'otp_hash',
            sa.String(length=255),
            nullable=False
        ),

        sa.Column(
            'expires_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.Column(
            'is_used',
            sa.Boolean(),
            nullable=False,
            server_default=sa.false()
        ),

        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            nullable=False
        )
    )

    op.create_index(
        'ix_mobile_otps_user_id',
        'mobile_otps',
        ['user_id'],
        unique=False
    )


def downgrade():

    op.drop_index(
        'ix_mobile_otps_user_id',
        table_name='mobile_otps'
    )

    op.drop_table('mobile_otps')
