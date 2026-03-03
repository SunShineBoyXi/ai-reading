-- 迁移脚本：创建阅读任务表
-- 执行时间：2026-03-02
-- 说明：新增阅读任务功能

-- 创建阅读任务表
CREATE TABLE IF NOT EXISTS reading_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    book_name VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    creator_id INTEGER NOT NULL,
    grade VARCHAR(20) DEFAULT '',
    class_name VARCHAR(50) DEFAULT '',
    deadline DATETIME DEFAULT NULL,
    min_words INTEGER DEFAULT 0,
    status INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (creator_id) REFERENCES sys_user(id) ON DELETE CASCADE
);

-- 创建索引
CREATE INDEX IF NOT EXISTS ix_reading_task_creator_id ON reading_task(creator_id);
CREATE INDEX IF NOT EXISTS ix_reading_task_grade ON reading_task(grade);
CREATE INDEX IF NOT EXISTS ix_reading_task_class_name ON reading_task(class_name);
CREATE INDEX IF NOT EXISTS ix_reading_task_status ON reading_task(status);
CREATE INDEX IF NOT EXISTS ix_reading_task_deadline ON reading_task(deadline);

-- 注释
COMMENT ON TABLE reading_task IS '阅读任务表';
COMMENT ON COLUMN reading_task.title IS '任务标题';
COMMENT ON COLUMN reading_task.book_name IS '书籍名称';
COMMENT ON COLUMN reading_task.description IS '任务描述/要求';
COMMENT ON COLUMN reading_task.creator_id IS '创建人ID';
COMMENT ON COLUMN reading_task.grade IS '年级';
COMMENT ON COLUMN reading_task.class_name IS '班级';
COMMENT ON COLUMN reading_task.deadline IS '截止日期';
COMMENT ON COLUMN reading_task.min_words IS '最少字数要求';
COMMENT ON COLUMN reading_task.status IS '状态: 0草稿 1进行中 2已结束';
