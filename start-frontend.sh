#!/bin/bash

echo "启动 GospelGPT 前端服务..."
echo "======================================"

# 检查是否在正确的目录
if [ ! -d "frontend" ]; then
    echo "错误: 请在 gospelgpt 项目根目录运行此脚本"
    exit 1
fi

# 检查依赖是否安装
if [ ! -d "frontend/node_modules" ]; then
    echo "安装 Node.js 依赖..."
    cd frontend
    npm install
    cd ..
fi

# 启动前端
cd frontend
echo "前端服务启动在 http://localhost:3000"
npm run dev
