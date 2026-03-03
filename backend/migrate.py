#!/usr/bin/env python3
"""
数据库迁移脚本
执行 migrations 目录下的 SQL 文件
"""
import sqlite3
import os
import sys

def run_migration(db_path, migration_file):
    """执行单个迁移文件"""
    print(f"执行迁移: {migration_file}")
    
    with open(migration_file, 'r', encoding='utf-8') as f:
        sql = f.read()
    
    # SQLite 不支持 COMMENT ON，需要过滤掉
    lines = []
    for line in sql.split('\n'):
        if not line.strip().startswith('COMMENT ON'):
            lines.append(line)
    sql = '\n'.join(lines)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 执行 SQL（可能包含多条语句）
        cursor.executescript(sql)
        conn.commit()
        print(f"✓ {migration_file} 执行成功")
        return True
    except Exception as e:
        print(f"✗ {migration_file} 执行失败: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def main():
    # 数据库路径
    db_path = os.path.join(os.path.dirname(__file__), 'data', 'ai_reading.db')
    
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        print("请先启动后端服务以创建数据库")
        sys.exit(1)
    
    # 迁移文件目录
    migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
    
    if not os.path.exists(migrations_dir):
        print(f"迁移目录不存在: {migrations_dir}")
        sys.exit(1)
    
    # 获取所有 SQL 文件并排序
    migration_files = sorted([
        os.path.join(migrations_dir, f) 
        for f in os.listdir(migrations_dir) 
        if f.endswith('.sql')
    ])
    
    if not migration_files:
        print("没有找到迁移文件")
        sys.exit(0)
    
    print(f"找到 {len(migration_files)} 个迁移文件")
    print(f"数据库: {db_path}")
    print("-" * 50)
    
    # 执行迁移
    success_count = 0
    for migration_file in migration_files:
        if run_migration(db_path, migration_file):
            success_count += 1
        print()
    
    print("-" * 50)
    print(f"迁移完成: {success_count}/{len(migration_files)} 成功")
    
    if success_count < len(migration_files):
        sys.exit(1)

if __name__ == '__main__':
    main()
