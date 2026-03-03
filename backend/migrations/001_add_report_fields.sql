-- 迁移脚本：优化阅读记录表
-- 执行时间：2026-03-02
-- 说明：新增报告管理相关字段

-- 1. 为 reading_record 表新增字段
ALTER TABLE reading_record ADD COLUMN task_id INTEGER DEFAULT NULL;
ALTER TABLE reading_record ADD COLUMN app_id VARCHAR(100) DEFAULT '';
ALTER TABLE reading_record ADD COLUMN word_count INTEGER DEFAULT 0;
ALTER TABLE reading_record ADD COLUMN comment TEXT DEFAULT '';
ALTER TABLE reading_record ADD COLUMN is_reviewed BOOLEAN DEFAULT FALSE;
ALTER TABLE reading_record ADD COLUMN reviewer_id INTEGER DEFAULT NULL;
ALTER TABLE reading_record ADD COLUMN reviewed_at DATETIME DEFAULT NULL;
ALTER TABLE reading_record ADD COLUMN status INTEGER DEFAULT 1;
ALTER TABLE reading_record ADD COLUMN submitted_at DATETIME DEFAULT NULL;

-- 2. 创建索引
CREATE INDEX IF NOT EXISTS ix_reading_record_status ON reading_record(status);
CREATE INDEX IF NOT EXISTS ix_reading_record_reviewer_id ON reading_record(reviewer_id);
CREATE INDEX IF NOT EXISTS ix_reading_record_task_id ON reading_record(task_id);

-- 3. 数据迁移：将现有数据的状态设置正确
-- is_read=true 的记录设置为已批阅(status=2)
UPDATE reading_record SET status = 2, is_reviewed = TRUE WHERE is_read = TRUE;

-- is_read=false 的记录设置为已提交(status=1)
UPDATE reading_record SET status = 1, is_reviewed = FALSE WHERE is_read = FALSE;

-- 设置提交时间（使用created_at作为默认值）
UPDATE reading_record SET submitted_at = created_at WHERE submitted_at IS NULL;

-- 4. 注释
COMMENT ON COLUMN reading_record.task_id IS '关联任务ID（可选）';
COMMENT ON COLUMN reading_record.app_id IS '使用的智能体ID';
COMMENT ON COLUMN reading_record.word_count IS '报告字数';
COMMENT ON COLUMN reading_record.comment IS '老师评语';
COMMENT ON COLUMN reading_record.is_reviewed IS '是否已批阅';
COMMENT ON COLUMN reading_record.reviewer_id IS '批阅人ID';
COMMENT ON COLUMN reading_record.reviewed_at IS '批阅时间';
COMMENT ON COLUMN reading_record.status IS '状态: 0草稿 1已提交 2已批阅';
COMMENT ON COLUMN reading_record.submitted_at IS '提交时间';
