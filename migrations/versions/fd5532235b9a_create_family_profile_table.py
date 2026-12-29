
"""Create family profile table

Revision ID: fd5532235b9a
Revises: a0b3c692ed21
"""

from alembic import op
import sqlalchemy as sa


revision = 'fd5532235b9a'
down_revision = 'a0b3c692ed21'
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        'family_profiles',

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
            'family_name',
            sa.String(length=150),
            nullable=False
        ),

        sa.Column(
            'contact_number',
            sa.String(length=15),
            nullable=True
        ),

        sa.Column(
            'address',
            sa.String(length=300),
            nullable=True
        ),

        sa.Column(
            'city',
            sa.String(length=100),
            nullable=True
        ),

        sa.Column(
            'district',
            sa.String(length=100),
            nullable=True
        ),

        sa.Column(
            'state',
            sa.String(length=100),
            nullable=True
        ),

        sa.Column(
            'pin_code',
            sa.String(length=6),
            nullable=True
        ),

        sa.Column(
            'about_family',
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            nullable=False
        )
    )

    op.create_index(
        'ix_family_profiles_user_id',
        'family_profiles',
        ['user_id'],
        unique=True
    )


def downgrade():

    op.drop_index(
        'ix_family_profiles_user_id',
        table_name='family_profiles'
    )

    op.drop_table('family_profiles')
