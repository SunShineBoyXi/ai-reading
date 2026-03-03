#!/bin/bash
# AI Reading Platform - 启动脚本
# 使用 conda ai-reading 环境 (Python 3.12)
cd "$(dirname "$0")"
source /Users/rbl/miniconda3/bin/activate ai-reading
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
