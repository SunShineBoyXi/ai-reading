"""add operation_log table

Revision ID: 004_add_operation_log
Revises: 003_add_new_tables
Create Date: 2024-03-04 11:56:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = '004_add_operation_log'
down_revision = '003_add_new_tables'
branch_labels = None
depends_on = None


def upgrade():
    # 创建 operation_log 表
    op.create_table(
        'operation_log',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='操作用户ID'),
        sa.Column('username', sa.String(50), default='', comment='操作用户名'),
        sa.Column('operation', sa.String(100), nullable=False, comment='操作类型'),
        sa.Column('resource_type', sa.String(50), default='', comment='资源类型: student/task/user'),
        sa.Column('resource_ids', sa.JSON(), nullable=True, comment='操作的资源ID列表'),
        sa.Column('details', sa.JSON(), nullable=True, comment='操作详情'),
        sa.Column('ip_address', sa.String(50), default='', comment='IP地址'),
        sa.Column('user_agent', sa.String(500), default='', comment='User Agent'),
        sa.Column('status', sa.String(20), default='success', comment='操作状态: success/failed'),
        sa.Column('error_message', sa.Text(), default='', comment='错误信息'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id')
    )
    
    # 创建索引
    op.create_index('ix_operation_log_user_id', 'operation_log', ['user_id'])
    op.create_index('ix_operation_log_created_at', 'operation_log', ['created_at'])


def downgrade():
    op.drop_index('ix_operation_log_created_at', table_name='operation_log')
    op.drop_index('ix_operation_log_user_id', table_name='operation_log')
    op.drop_table('operation_log')
