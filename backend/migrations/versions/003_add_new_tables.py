"""
创建新表的数据库迁移 - SQLite兼容版本
"""
from alembic import op
import sqlalchemy as sa

revision = '003_add_new_tables'
down_revision = '66112e3bdf27'
branch_labels = None
depends_on = None


def upgrade():
    # 创建文章表
    op.create_table(
        'article',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('author', sa.String(50), server_default=''),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('category', sa.String(50), server_default=''),
        sa.Column('word_count', sa.Integer(), server_default='0'),
        sa.Column('status', sa.Integer(), server_default='0'),
        sa.Column('read_count', sa.Integer(), server_default='0'),
        sa.Column('audit_user_id', sa.Integer(), nullable=True),
        sa.Column('audit_time', sa.DateTime(), nullable=True),
        sa.Column('audit_comment', sa.Text(), server_default=''),
        sa.Column('creator_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['creator_id'], ['sys_user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['audit_user_id'], ['sys_user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_article_status', 'article', ['status'])
    op.create_index('ix_article_category', 'article', ['category'])
    op.create_index('ix_article_creator', 'article', ['creator_id'])

    # 创建题目表
    op.create_table(
        'question',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('title', sa.String(500), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('type', sa.Integer(), nullable=False),
        sa.Column('options', sa.JSON(), nullable=True),
        sa.Column('answer', sa.Text(), nullable=False),
        sa.Column('analysis', sa.Text(), server_default=''),
        sa.Column('difficulty', sa.Integer(), server_default='2'),
        sa.Column('category', sa.String(50), server_default=''),
        sa.Column('book_name', sa.String(200), server_default=''),
        sa.Column('creator_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.Integer(), server_default='0'),
        sa.Column('audit_user_id', sa.Integer(), nullable=True),
        sa.Column('audit_time', sa.DateTime(), nullable=True),
        sa.Column('audit_comment', sa.Text(), server_default=''),
        sa.Column('use_count', sa.Integer(), server_default='0'),
        sa.Column('correct_rate', sa.Float(), server_default='0'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['creator_id'], ['sys_user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['audit_user_id'], ['sys_user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_question_status', 'question', ['status'])
    op.create_index('ix_question_category', 'question', ['category'])
    op.create_index('ix_question_difficulty', 'question', ['difficulty'])
    op.create_index('ix_question_creator', 'question', ['creator_id'])
    op.create_index('ix_question_book', 'question', ['book_name'])

    # 创建答题记录表
    op.create_table(
        'answer_record',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=True),
        sa.Column('student_answer', sa.Text(), nullable=False),
        sa.Column('is_correct', sa.Boolean(), server_default='0'),
        sa.Column('score', sa.Float(), server_default='0'),
        sa.Column('time_spent', sa.Integer(), server_default='0'),
        sa.Column('answer_time', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['student_id'], ['student.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_id'], ['question.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['task_id'], ['reading_task.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_answer_record_student', 'answer_record', ['student_id'])
    op.create_index('ix_answer_record_question', 'answer_record', ['question_id'])
    op.create_index('ix_answer_record_task', 'answer_record', ['task_id'])
    op.create_index('ix_answer_record_time', 'answer_record', ['answer_time'])
    op.create_index('ix_answer_record_correct', 'answer_record', ['is_correct'])

    # 创建班级表
    op.create_table(
        'class',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('grade', sa.String(20), nullable=False),
        sa.Column('class_num', sa.String(20), nullable=False),
        sa.Column('class_name', sa.String(50), nullable=False),
        sa.Column('head_teacher_id', sa.Integer(), nullable=True),
        sa.Column('student_count', sa.Integer(), server_default='0'),
        sa.Column('description', sa.Text(), server_default=''),
        sa.Column('status', sa.Integer(), server_default='1'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['head_teacher_id'], ['sys_user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('grade', 'class_num', name='uq_grade_class')
    )
    op.create_index('ix_class_grade', 'class', ['grade'])
    op.create_index('ix_class_name', 'class', ['class_name'])
    op.create_index('ix_class_head_teacher', 'class', ['head_teacher_id'])

    # 创建错题本表
    op.create_table(
        'wrong_question',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('answer_record_id', sa.Integer(), nullable=False),
        sa.Column('wrong_count', sa.Integer(), server_default='1'),
        sa.Column('last_wrong_time', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('is_mastered', sa.Boolean(), server_default='0'),
        sa.Column('mastered_time', sa.DateTime(), nullable=True),
        sa.Column('note', sa.Text(), server_default=''),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['student_id'], ['student.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_id'], ['question.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['answer_record_id'], ['answer_record.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_wrong_question_student', 'wrong_question', ['student_id'])
    op.create_index('ix_wrong_question_question', 'wrong_question', ['question_id'])
    op.create_index('ix_wrong_question_mastered', 'wrong_question', ['is_mastered'])

    # 创建活动日志表
    op.create_table(
        'activity_log',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_type', sa.String(20), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('detail', sa.Text(), server_default=''),
        sa.Column('ip', sa.String(50), server_default=''),
        sa.Column('user_agent', sa.String(500), server_default=''),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_activity_log_user', 'activity_log', ['user_type', 'user_id'])
    op.create_index('ix_activity_log_action', 'activity_log', ['action'])
    op.create_index('ix_activity_log_created', 'activity_log', ['created_at'])

    # 创建系统配置表
    op.create_table(
        'system_config',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('config_key', sa.String(100), nullable=False),
        sa.Column('config_value', sa.Text(), nullable=False),
        sa.Column('config_type', sa.String(20), server_default='string'),
        sa.Column('description', sa.String(500), server_default=''),
        sa.Column('is_public', sa.Boolean(), server_default='0'),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['updated_by'], ['sys_user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('config_key')
    )

    # 创建排行榜缓存表
    op.create_table(
        'ranking_cache',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ranking_type', sa.String(50), nullable=False),
        sa.Column('dimension', sa.String(50), nullable=False),
        sa.Column('scope', sa.String(100), nullable=False),
        sa.Column('time_range', sa.String(20), nullable=False),
        sa.Column('ranking_data', sa.Text(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_ranking_type_dimension', 'ranking_cache', ['ranking_type', 'dimension'])
    op.create_index('ix_ranking_scope', 'ranking_cache', ['scope'])
    op.create_index('ix_ranking_time_range', 'ranking_cache', ['time_range'])

    # 创建 reading_task 表（如果不存在）
    op.create_table(
        'reading_task',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('book_name', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), server_default=''),
        sa.Column('creator_id', sa.Integer(), nullable=False),
        sa.Column('grade', sa.String(20), server_default=''),
        sa.Column('class_name', sa.String(50), server_default=''),
        sa.Column('deadline', sa.DateTime(), nullable=True),
        sa.Column('min_words', sa.Integer(), server_default='0'),
        sa.Column('status', sa.Integer(), server_default='1'),
        sa.Column('question_ids', sa.JSON(), nullable=True),
        sa.Column('auto_score', sa.Boolean(), server_default='0'),
        sa.Column('publish_answer', sa.Boolean(), server_default='0'),
        sa.Column('answer_publish_time', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['creator_id'], ['sys_user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_reading_task_creator_id', 'reading_task', ['creator_id'])
    op.create_index('ix_reading_task_grade', 'reading_task', ['grade'])
    op.create_index('ix_reading_task_class_name', 'reading_task', ['class_name'])
    op.create_index('ix_reading_task_status', 'reading_task', ['status'])
    op.create_index('ix_reading_task_deadline', 'reading_task', ['deadline'])
    
    # 为 reading_record 表添加 task_id 字段
    with op.batch_alter_table('reading_record', schema=None) as batch_op:
        batch_op.add_column(sa.Column('task_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key('fk_reading_record_task', 'reading_task', ['task_id'], ['id'], ondelete='SET NULL')


def downgrade():
    # 删除 reading_record 的 task_id 字段
    with op.batch_alter_table('reading_record', schema=None) as batch_op:
        batch_op.drop_constraint('fk_reading_record_task', type_='foreignkey')
        batch_op.drop_column('task_id')
    
    # 删除表
    op.drop_table('reading_task')
    op.drop_table('ranking_cache')
    op.drop_table('system_config')
    op.drop_table('activity_log')
    op.drop_table('wrong_question')
    op.drop_table('class')
    op.drop_table('answer_record')
    op.drop_table('question')
    op.drop_table('article')
