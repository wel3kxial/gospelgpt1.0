# GospelGPT - 圣经讲道智能问答助手

基于RAG（检索增强生成）技术的圣经讲道问答系统，使用本地Ollama模型，保护隐私。

## 技术栈

- **后端**: FastAPI + LangChain + ChromaDB
- **前端**: React + Vite
- **LLM**: Ollama (qwen2.5:7b)
- **嵌入模型**: nomic-embed-text
- **向量数据库**: ChromaDB
- **文档格式**: EPUB, PDF, DOCX, DOC, Markdown, TXT

## 前置要求

1. Python 3.13+ 已安装
2. Node.js 18+ 已安装
3. Ollama 已安装并运行
4. 已下载 qwen2.5:7b 和 nomic-embed-text 模型

验证 Ollama 模型：
```bash
ollama list
```

应该看到：
- qwen2.5:7b
- nomic-embed-text

## 安装步骤

### 1. 安装后端依赖

```bash
cd backend
pip3 install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

## 运行应用

### 1. 启动后端服务

```bash
cd backend
python3 app.py
```

后端将在 http://localhost:8000 运行

### 2. 启动前端服务

在新的终端窗口中：

```bash
cd frontend
npm run dev
```

前端将在 http://localhost:3000 运行

### 3. 访问应用

在浏览器中打开 http://localhost:3000

## 使用流程

1. **准备文档**：将圣经讲道文档放入 `docs/` 目录
   - 支持格式：`.epub`, `.pdf`, `.docx`, `.doc`, `.md`, `.markdown`, `.txt`
2. **首次使用**：点击"索引文档"按钮，系统会处理所有文档
3. **索引完成**：等待索引完成（可能需要几分钟）
4. **开始提问**：索引完成后，即可在聊天界面中提问

## 示例问题

- 什么是因信称义？
- 如何理解十字架的道路？
- 保罗在罗马书中的主要教导是什么？
- 什么是属灵争战？

## API 接口

### 健康检查
```bash
GET /api/health
```

### 获取统计信息
```bash
GET /api/stats
```

### 索引文档
```bash
POST /api/index-documents
```

### 聊天问答
```bash
POST /api/chat
{
  "question": "你的问题",
  "stream": true
}
```

## 项目结构

```
gospelgpt/
├── backend/              # 后端代码
│   ├── app.py           # FastAPI 主应用
│   ├── rag_engine.py    # RAG 引擎
│   ├── vector_store.py  # 向量数据库管理
│   ├── document_processor.py  # 文档处理
│   ├── requirements.txt # Python 依赖
│   └── chroma_db/       # ChromaDB 数据存储
├── frontend/            # 前端代码
│   ├── src/
│   │   ├── App.jsx     # 主应用组件
│   │   ├── components/
│   │   │   └── ChatInterface.jsx  # 聊天界面
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── docs/                # 圣经讲道文档（EPUB/PDF）
└── README.md
```

## 故障排除

### 后端无法启动
- 确保 Python 依赖已安装
- 确保 Ollama 服务正在运行 (`ollama serve`)
- 检查端口 8000 是否被占用

### 前端无法连接后端
- 确保后端已启动并运行在 8000 端口
- 检查浏览器控制台的错误信息

### 索引失败
- 确保 docs 目录存在且包含 EPUB 或 PDF 文件
- 检查文件权限
- 查看后端日志了解详细错误

### 响应缓慢
- qwen2.5:7b 模型较大，首次响应可能较慢
- 确保有足够的内存和 CPU 资源
- 考虑使用更小的模型（如 qwen2.5:3b）

## 开发

### 后端开发
```bash
cd backend
# 修改代码后重启服务
python3 app.py
```

### 前端开发
```bash
cd frontend
# Vite 支持热重载，修改后自动更新
npm run dev
```

## 许可证

MIT License
