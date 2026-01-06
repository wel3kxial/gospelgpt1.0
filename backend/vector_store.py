"""
向量存储模块
使用ChromaDB存储文档向量，并提供相似度搜索功能
"""
from typing import List
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings


class VectorStore:
    """向量数据库管理类"""

    def __init__(self, persist_directory: str = "./backend/chroma_db"):
        """
        初始化向量存储

        Args:
            persist_directory: ChromaDB持久化存储目录
        """
        self.persist_directory = persist_directory

        # 初始化Ollama嵌入模型
        self.embeddings = OllamaEmbeddings(
            model="nomic-embed-text",
            base_url="http://localhost:11434"
        )

        # 初始化或加载ChromaDB
        self.vector_store = None
        self._initialize_vector_store()

    def _initialize_vector_store(self):
        """初始化向量存储"""
        try:
            # 尝试加载现有的向量存储
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name="gospel_documents"
            )
            print("成功加载现有向量数据库")
        except Exception as e:
            print(f"初始化向量数据库: {str(e)}")
            self.vector_store = None

    def add_documents(self, documents: List[Document]) -> bool:
        """
        添加文档到向量数据库

        Args:
            documents: 要添加的文档列表

        Returns:
            是否成功添加
        """
        try:
            if not documents:
                print("没有文档需要添加")
                return False

            # 如果向量存储不存在，创建新的
            if self.vector_store is None:
                self.vector_store = Chroma.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    persist_directory=self.persist_directory,
                    collection_name="gospel_documents"
                )
                print(f"创建新的向量数据库，添加了 {len(documents)} 个文档块")
            else:
                # 添加到现有的向量存储
                self.vector_store.add_documents(documents)
                print(f"向现有数据库添加了 {len(documents)} 个文档块")

            return True
        except Exception as e:
            print(f"添加文档到向量数据库时出错: {str(e)}")
            return False

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """
        执行相似度搜索

        Args:
            query: 查询文本
            k: 返回的文档数量

        Returns:
            最相关的文档列表
        """
        try:
            if self.vector_store is None:
                print("向量数据库未初始化")
                return []

            results = self.vector_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            print(f"相似度搜索时出错: {str(e)}")
            return []

    def clear_database(self):
        """清空向量数据库"""
        try:
            if self.vector_store is not None:
                # 删除集合
                self.vector_store.delete_collection()
                print("向量数据库已清空")

            # 重新初始化
            self.vector_store = None
            self._initialize_vector_store()
        except Exception as e:
            print(f"清空数据库时出错: {str(e)}")

    def get_collection_count(self) -> int:
        """
        获取向量数据库中的文档数量

        Returns:
            文档数量
        """
        try:
            if self.vector_store is None:
                return 0

            # 获取集合
            collection = self.vector_store._collection
            return collection.count()
        except Exception as e:
            print(f"获取文档数量时出错: {str(e)}")
            return 0
