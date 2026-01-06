"""
测试RAG增强功能
演示重排序、问题拆分和去重的效果
"""
import sys
import asyncio
from vector_store import VectorStore
from rag_engine import RAGEngine


async def test_simple_question():
    """测试简单问题"""
    print("\n" + "="*60)
    print("测试 1: 简单问题（不需要拆分）")
    print("="*60)

    question = "什么是因信称义？"
    print(f"\n问题: {question}\n")
    print("回答:")
    print("-" * 60)

    vector_store = VectorStore()
    rag_engine = RAGEngine(vector_store, enable_enhancements=True)

    async for chunk in rag_engine.generate_response(question):
        print(chunk, end='', flush=True)

    print("\n")


async def test_complex_question():
    """测试复杂问题（需要拆分）"""
    print("\n" + "="*60)
    print("测试 2: 复杂问题（自动拆分）")
    print("="*60)

    question = "保罗在罗马书和以弗所书中如何论述因信称义和属灵争战？"
    print(f"\n问题: {question}\n")
    print("回答:")
    print("-" * 60)

    vector_store = VectorStore()
    rag_engine = RAGEngine(vector_store, enable_enhancements=True)

    async for chunk in rag_engine.generate_response(question):
        print(chunk, end='', flush=True)

    print("\n")


async def test_comparison_question():
    """测试对比问题"""
    print("\n" + "="*60)
    print("测试 3: 对比问题（拆分为多个子问题）")
    print("="*60)

    question = "以弗所书和歌罗西书有什么共同点和区别？"
    print(f"\n问题: {question}\n")
    print("回答:")
    print("-" * 60)

    vector_store = VectorStore()
    rag_engine = RAGEngine(vector_store, enable_enhancements=True)

    async for chunk in rag_engine.generate_response(question):
        print(chunk, end='', flush=True)

    print("\n")


def test_deduplication():
    """测试去重功能"""
    print("\n" + "="*60)
    print("测试 4: 去重功能")
    print("="*60)

    from langchain_core.documents import Document
    from deduplicator import Deduplicator

    # 创建测试文档（包含重复和相似内容）
    docs = [
        Document(page_content="因信称义是保罗神学的核心概念。", metadata={"source": "罗马书"}),
        Document(page_content="因信称义是保罗神学的核心概念。", metadata={"source": "加拉太书"}),  # 完全重复
        Document(page_content="因信称义是保罗神学思想的核心内容。", metadata={"source": "以弗所书"}),  # 高度相似
        Document(page_content="十字架的道路是基督徒的必经之路。", metadata={"source": "十字架道路"}),
        Document(page_content="属灵争战需要穿戴神的全副军装。", metadata={"source": "以弗所书"}),
    ]

    print(f"\n原始文档数: {len(docs)}")
    for i, doc in enumerate(docs, 1):
        print(f"{i}. [{doc.metadata['source']}] {doc.page_content[:30]}...")

    # 去重
    deduplicator = Deduplicator(similarity_threshold=0.85)
    unique_docs = deduplicator.deduplicate(docs)

    print(f"\n去重后文档数: {len(unique_docs)}")
    for i, doc in enumerate(unique_docs, 1):
        print(f"{i}. [{doc.metadata['source']}] {doc.page_content[:30]}...")

    print()


def test_reranking():
    """测试重排序功能"""
    print("\n" + "="*60)
    print("测试 5: 重排序功能")
    print("="*60)

    from langchain_core.documents import Document
    from reranker import Reranker

    query = "什么是因信称义？"

    # 创建测试文档（相关性不同）
    docs = [
        Document(page_content="教会的历史可以追溯到使徒时代...", metadata={"source": "文档1"}),
        Document(page_content="因信称义是指人通过信靠耶稣基督而在神面前被算为义...", metadata={"source": "文档2"}),
        Document(page_content="保罗在罗马书中详细阐述了因信称义的教义...", metadata={"source": "文档3"}),
        Document(page_content="祷告是基督徒灵修生活的重要部分...", metadata={"source": "文档4"}),
    ]

    print(f"\n查询: {query}")
    print("\n原始顺序:")
    for i, doc in enumerate(docs, 1):
        print(f"{i}. [{doc.metadata['source']}] {doc.page_content[:40]}...")

    # 重排序
    reranker = Reranker()
    reranked_docs = reranker.rerank(query, docs, top_k=3)

    print("\n重排序后:")
    for i, doc in enumerate(reranked_docs, 1):
        print(f"{i}. [{doc.metadata['source']}] {doc.page_content[:40]}...")

    print()


async def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("GospelGPT RAG 增强功能测试")
    print("="*60)

    # 基础功能测试
    test_deduplication()
    test_reranking()

    # RAG端到端测试
    await test_simple_question()
    await test_complex_question()
    await test_comparison_question()

    print("\n" + "="*60)
    print("所有测试完成！")
    print("="*60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n测试已中断")
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
