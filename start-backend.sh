#!/bin/bash

echo "启动 GospelGPT 后端服务..."
echo "======================================"

# 检查是否在正确的目录
if [ ! -d "backend" ]; then
    echo "错误: 请在 gospelgpt 项目根目录运行此脚本"
    exit 1
fi

# 检查 Ollama 是否运行
if ! pgrep -x "ollama" > /dev/null; then
    echo "警告: Ollama 服务未运行，请先启动 Ollama"
    echo "运行: ollama serve"
    exit 1
fi

# 检查依赖是否安装
if [ ! -f "backend/__pycache__" ]; then
    echo "安装 Python 依赖..."
    pip3 install -r backend/requirements.txt
fi

# 启动后端
cd backend
echo "后端服务启动在 http://localhost:8000"
python3 app.py
