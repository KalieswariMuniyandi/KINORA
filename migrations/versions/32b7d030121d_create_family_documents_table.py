
"""create family documents table

Revision ID: 32b7d030121d
Revises: 431ca7bb910d
"""

from alembic import op
import sqlalchemy as sa


revision = '32b7d030121d'
down_revision = '431ca7bb910d'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'family_documents',

        sa.Column('id', sa.Integer(), primary_key=True),

        sa.Column(
            'family_profile_id',
            sa.Integer(),
            sa.ForeignKey(
                'family_profiles.id',
                ondelete='CASCADE'
            ),
            nullable=False
        ),

        sa.Column(
            'member_id',
            sa.Integer(),
            sa.ForeignKey(
                'family_members.id',
                ondelete='CASCADE'
            ),
            nullable=False
        ),

        sa.Column(
            'uploaded_by',
            sa.Integer(),
            sa.ForeignKey(
                'users.id',
                ondelete='CASCADE'
            ),
            nullable=False
        ),

        sa.Column('document_name', sa.String(150), nullable=False),
        sa.Column('category', sa.String(100), nullable=False),
        sa.Column('original_filename', sa.String(255), nullable=False),
        sa.Column('stored_filename', sa.String(255), nullable=False),
        sa.Column('file_type', sa.String(100), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=False),

        sa.Column(
            'uploaded_at',
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.UniqueConstraint('stored_filename')
    )

    op.create_index(
        'ix_family_documents_family_profile_id',
        'family_documents',
        ['family_profile_id']
    )

    op.create_index(
        'ix_family_documents_member_id',
        'family_documents',
        ['member_id']
    )

    op.create_index(
        'ix_family_documents_uploaded_by',
        'family_documents',
        ['uploaded_by']
    )


def downgrade():
    op.drop_index(
        'ix_family_documents_uploaded_by',
        table_name='family_documents'
    )

    op.drop_index(
        'ix_family_documents_member_id',
        table_name='family_documents'
    )

    op.drop_index(
        'ix_family_documents_family_profile_id',
        table_name='family_documents'
    )

    op.drop_table('family_documents')
