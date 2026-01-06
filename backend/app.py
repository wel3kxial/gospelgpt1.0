"""
FastAPI主应用
提供文档索引和聊天API接口
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import os
from pathlib import Path

from document_processor import DocumentProcessor
from vector_store import VectorStore
from rag_engine import RAGEngine


# 创建FastAPI应用
app = FastAPI(title="GospelGPT API", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该限制具体的源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
vector_store: Optional[VectorStore] = None
rag_engine: Optional[RAGEngine] = None
is_indexed: bool = False


# 请求模型
class ChatRequest(BaseModel):
    question: str
    stream: bool = True


class IndexResponse(BaseModel):
    success: bool
    message: str
    documents_count: int


class StatsResponse(BaseModel):
    is_indexed: bool
    documents_count: int


# 初始化组件
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化向量存储"""
    global vector_store, rag_engine

    # 初始化向量存储
    vector_store = VectorStore()

    # 初始化RAG引擎
    rag_engine = RAGEngine(vector_store)

    # 检查是否已有索引数据
    global is_indexed
    doc_count = vector_store.get_collection_count()
    is_indexed = doc_count > 0

    if is_indexed:
        print(f"检测到现有索引数据: {doc_count} 个文档块")
    else:
        print("未检测到索引数据，请先索引文档")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Welcome to GospelGPT API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/api/health",
            "stats": "/api/stats",
            "index": "/api/index-documents",
            "chat": "/api/chat"
        }
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "is_indexed": is_indexed
    }


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """获取系统统计信息"""
    global vector_store, is_indexed

    if vector_store is None:
        raise HTTPException(status_code=500, detail="向量存储未初始化")

    doc_count = vector_store.get_collection_count()

    return StatsResponse(
        is_indexed=doc_count > 0,
        documents_count=doc_count
    )


@app.post("/api/index-documents", response_model=IndexResponse)
async def index_documents():
    """索引docs目录中的所有文档"""
    global vector_store, is_indexed

    if vector_store is None:
        raise HTTPException(status_code=500, detail="向量存储未初始化")

    try:
        # 确定docs目录路径
        current_dir = Path(__file__).parent.parent
        docs_dir = current_dir / "docs"

        if not docs_dir.exists():
            raise HTTPException(status_code=404, detail=f"docs目录不存在: {docs_dir}")

        # 初始化文档处理器
        processor = DocumentProcessor(chunk_size=1000, chunk_overlap=200)

        # 处理所有文档
        print(f"开始处理文档目录: {docs_dir}")
        documents = processor.process_directory(str(docs_dir))

        if not documents:
            return IndexResponse(
                success=False,
                message="未找到可处理的文档",
                documents_count=0
            )

        # 清空现有数据库（可选）
        # vector_store.clear_database()

        # 添加文档到向量数据库
        success = vector_store.add_documents(documents)

        if success:
            is_indexed = True
            doc_count = vector_store.get_collection_count()
            return IndexResponse(
                success=True,
                message=f"成功索引 {len(documents)} 个文档块",
                documents_count=doc_count
            )
        else:
            return IndexResponse(
                success=False,
                message="索引文档失败",
                documents_count=0
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"索引文档时出错: {str(e)}")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """聊天接口"""
    global rag_engine, is_indexed

    if rag_engine is None:
        raise HTTPException(status_code=500, detail="RAG引擎未初始化")

    if not is_indexed:
        raise HTTPException(
            status_code=400,
            detail="文档尚未索引，请先调用 /api/index-documents 接口"
        )

    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="问题不能为空")

    try:
        if request.stream:
            # 流式响应
            async def generate():
                async for chunk in rag_engine.generate_response(request.question):
                    yield chunk

            return StreamingResponse(
                generate(),
                media_type="text/plain",
                headers={
                    "Cache-Control": "no-cache",
                    "X-Accel-Buffering": "no"
                }
            )
        else:
            # 非流式响应
            response = rag_engine.generate_response_sync(request.question)
            return {"answer": response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成回答时出错: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
