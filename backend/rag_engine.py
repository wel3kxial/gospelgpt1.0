"""
RAG引擎模块
整合向量搜索和LLM，实现检索增强生成功能
增强功能：重排序、问题拆分、去重
"""
from typing import AsyncGenerator, List
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from vector_store import VectorStore
from reranker import Reranker
from query_decomposer import QueryDecomposer, SubQuestionAnswerer
from deduplicator import Deduplicator


class RAGEngine:
    """RAG引擎类"""

    def __init__(self, vector_store: VectorStore, enable_enhancements: bool = True):
        """
        初始化RAG引擎

        Args:
            vector_store: 向量存储实例
            enable_enhancements: 是否启用增强功能（重排序、问题拆分、去重）
        """
        self.vector_store = vector_store
        self.enable_enhancements = enable_enhancements

        # 初始化Ollama LLM
        self.llm = ChatOllama(
            model="qwen2.5:7b",
            base_url="http://localhost:11434",
            temperature=0.7,
        )

        # 初始化增强功能模块
        if self.enable_enhancements:
            self.reranker = Reranker()
            self.deduplicator = Deduplicator(similarity_threshold=0.85)
            self.query_decomposer = QueryDecomposer(llm=self.llm)
            self.sub_question_answerer = SubQuestionAnswerer()
            print("✓ RAG增强功能已启用：重排序、问题拆分、去重")
        else:
            self.reranker = None
            self.deduplicator = None
            self.query_decomposer = None
            self.sub_question_answerer = None

        # 定义提示词模板
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的圣经讲道助手。你的任务是基于提供的圣经讲道和解经内容，回答用户关于圣经的问题。

请遵循以下规则：
1. 仔细阅读提供的上下文内容
2. 基于上下文给出准确、有见地的回答
3. 如果上下文中没有相关信息，请诚实地告诉用户你不确定，而不是编造答案
4. 保持回答的专业性和准确性
5. 可以适当引用上下文中的内容来支持你的观点

上下文内容：
{context}"""),
            ("human", "{question}")
        ])

    def _format_documents(self, documents: list[Document]) -> str:
        """
        格式化文档为上下文字符串

        Args:
            documents: 检索到的文档列表

        Returns:
            格式化后的上下文字符串
        """
        if not documents:
            return "没有找到相关内容"

        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get('source', '未知来源')
            content = doc.page_content
            context_parts.append(f"[来源 {i}: {source}]\n{content}")

        return "\n\n---\n\n".join(context_parts)

    def _retrieve_and_process_docs(self, question: str, k: int = 8) -> List[Document]:
        """
        检索并处理文档（包含去重和重排序）

        Args:
            question: 用户问题
            k: 初始检索的文档数量（会被去重和重排序）

        Returns:
            处理后的文档列表
        """
        # 1. 从向量数据库检索相关文档（多检索一些用于后续筛选）
        relevant_docs = self.vector_store.similarity_search(question, k=k)

        if not relevant_docs:
            return []

        # 2. 去重
        if self.enable_enhancements and self.deduplicator:
            relevant_docs = self.deduplicator.deduplicate(relevant_docs)

        # 3. 重排序
        if self.enable_enhancements and self.reranker:
            relevant_docs = self.reranker.rerank(question, relevant_docs, top_k=4)

        return relevant_docs

    async def generate_response(self, question: str, k: int = 8) -> AsyncGenerator[str, None]:
        """
        生成流式响应（支持问题拆分）

        Args:
            question: 用户问题
            k: 检索的文档数量

        Yields:
            生成的文本块
        """
        try:
            # 检查是否需要拆分问题
            if self.enable_enhancements and self.query_decomposer:
                sub_questions = self.query_decomposer.decompose(question)

                if len(sub_questions) > 1:
                    # 复杂问题：分别处理子问题
                    yield f"检测到复杂问题，拆分为 {len(sub_questions)} 个子问题处理...\n\n"

                    sub_qa_pairs = []
                    for i, sub_q in enumerate(sub_questions, 1):
                        yield f"**子问题 {i}**: {sub_q}\n"

                        # 检索并处理文档
                        docs = self._retrieve_and_process_docs(sub_q, k=k)

                        if docs:
                            context = self._format_documents(docs)
                            messages = self.prompt_template.format_messages(
                                context=context,
                                question=sub_q
                            )

                            # 生成回答
                            answer_parts = []
                            async for chunk in self.llm.astream(messages):
                                if hasattr(chunk, 'content'):
                                    answer_parts.append(chunk.content)
                                    yield chunk.content

                            sub_qa_pairs.append((sub_q, ''.join(answer_parts)))
                            yield "\n\n"
                        else:
                            yield "未找到相关内容。\n\n"

                    return

            # 简单问题：直接处理
            relevant_docs = self._retrieve_and_process_docs(question, k=k)

            if not relevant_docs:
                yield "抱歉，我在文档库中没有找到与您的问题相关的内容。请尝试换个方式提问。"
                return

            # 格式化上下文
            context = self._format_documents(relevant_docs)

            # 构建提示词
            messages = self.prompt_template.format_messages(
                context=context,
                question=question
            )

            # 流式生成响应
            async for chunk in self.llm.astream(messages):
                if hasattr(chunk, 'content'):
                    yield chunk.content

        except Exception as e:
            error_msg = f"生成回答时出错: {str(e)}"
            print(error_msg)
            yield error_msg

    def generate_response_sync(self, question: str, k: int = 8) -> str:
        """
        同步生成响应（用于测试）

        Args:
            question: 用户问题
            k: 检索的文档数量

        Returns:
            完整的响应文本
        """
        try:
            # 检索并处理文档
            relevant_docs = self._retrieve_and_process_docs(question, k=k)

            if not relevant_docs:
                return "抱歉，我在文档库中没有找到与您的问题相关的内容。请尝试换个方式提问。"

            # 格式化上下文
            context = self._format_documents(relevant_docs)

            # 构建提示词
            messages = self.prompt_template.format_messages(
                context=context,
                question=question
            )

            # 生成响应
            response = self.llm.invoke(messages)

            return response.content

        except Exception as e:
            error_msg = f"生成回答时出错: {str(e)}"
            print(error_msg)
            return error_msg
