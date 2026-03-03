"""add_stats_indexes

Revision ID: 66112e3bdf27
Revises: edb58089ca1a
Create Date: 2026-02-28 00:14:21.280384

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '66112e3bdf27'
down_revision: Union[str, Sequence[str], None] = 'edb58089ca1a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('reading_record', schema=None) as batch_op:
        batch_op.create_index('ix_reading_record_created_at', ['created_at'], unique=False)
        batch_op.create_index('ix_reading_record_reading_time', ['reading_time'], unique=False)

    with op.batch_alter_table('student_chat', schema=None) as batch_op:
        batch_op.create_index('ix_student_chat_app_id', ['app_id'], unique=False)
        batch_op.create_index('ix_student_chat_created_at', ['created_at'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('student_chat', schema=None) as batch_op:
        batch_op.drop_index('ix_student_chat_created_at')
        batch_op.drop_index('ix_student_chat_app_id')

    with op.batch_alter_table('reading_record', schema=None) as batch_op:
        batch_op.drop_index('ix_reading_record_reading_time')
        batch_op.drop_index('ix_reading_record_created_at')
