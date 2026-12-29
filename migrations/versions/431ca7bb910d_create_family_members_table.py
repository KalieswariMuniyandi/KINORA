
"""create family members table

Revision ID: 431ca7bb910d
Revises: fd5532235b9a
"""

from alembic import op
import sqlalchemy as sa


revision = '431ca7bb910d'
down_revision = 'fd5532235b9a'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'family_members',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('family_profile_id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('relationship', sa.String(length=50), nullable=False),
        sa.Column('date_of_birth', sa.Date(), nullable=True),
        sa.Column('contact_number', sa.String(length=15), nullable=True),
        sa.Column('education', sa.String(length=150), nullable=True),
        sa.Column('occupation', sa.String(length=150), nullable=True),
        sa.Column('about', sa.Text(), nullable=True),
        sa.Column('profile_photo', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ['family_profile_id'],
            ['family_profiles.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        'ix_family_members_family_profile_id',
        'family_members',
        ['family_profile_id'],
        unique=False
    )


def downgrade():
    op.drop_index(
        'ix_family_members_family_profile_id',
        table_name='family_members'
    )

    op.drop_table('family_members')
