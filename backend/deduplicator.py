"""
去重模块
移除检索结果中的重复或高度相似的文档
"""
from typing import List
from langchain_core.documents import Document
import difflib


class Deduplicator:
    """文档去重器"""

    def __init__(self, similarity_threshold: float = 0.85):
        """
        初始化去重器

        Args:
            similarity_threshold: 相似度阈值，超过此值的文档将被视为重复 (0-1)
        """
        self.similarity_threshold = similarity_threshold

    def deduplicate(self, documents: List[Document]) -> List[Document]:
        """
        去除重复文档

        Args:
            documents: 文档列表

        Returns:
            去重后的文档列表
        """
        if not documents:
            return []

        if len(documents) == 1:
            return documents

        # 使用多种策略去重
        # 1. 完全重复检测
        documents = self._remove_exact_duplicates(documents)

        # 2. 高相似度文档检测
        documents = self._remove_similar_documents(documents)

        # 3. 同源文档合并（来自同一文件的相邻块）
        documents = self._merge_adjacent_chunks(documents)

        return documents

    def _remove_exact_duplicates(self, documents: List[Document]) -> List[Document]:
        """
        移除完全重复的文档

        Args:
            documents: 文档列表

        Returns:
            去除完全重复后的文档列表
        """
        seen_content = set()
        unique_docs = []

        for doc in documents:
            content_hash = hash(doc.page_content.strip())
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_docs.append(doc)

        if len(unique_docs) < len(documents):
            print(f"移除了 {len(documents) - len(unique_docs)} 个完全重复的文档")

        return unique_docs

    def _remove_similar_documents(self, documents: List[Document]) -> List[Document]:
        """
        移除高度相似的文档

        Args:
            documents: 文档列表

        Returns:
            去除高相似度文档后的列表
        """
        if len(documents) <= 1:
            return documents

        unique_docs = []
        removed_count = 0

        for i, doc in enumerate(documents):
            is_duplicate = False

            # 与已添加的文档比较
            for existing_doc in unique_docs:
                similarity = self._calculate_similarity(
                    doc.page_content,
                    existing_doc.page_content
                )

                if similarity > self.similarity_threshold:
                    is_duplicate = True
                    removed_count += 1
                    break

            if not is_duplicate:
                unique_docs.append(doc)

        if removed_count > 0:
            print(f"移除了 {removed_count} 个高度相似的文档")

        return unique_docs

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        计算两个文本的相似度

        使用 SequenceMatcher 计算字符级别的相似度

        Args:
            text1: 文本1
            text2: 文本2

        Returns:
            相似度分数 (0-1)
        """
        # 使用 difflib 的 SequenceMatcher
        matcher = difflib.SequenceMatcher(None, text1, text2)
        return matcher.ratio()

    def _merge_adjacent_chunks(self, documents: List[Document]) -> List[Document]:
        """
        合并来自同一源的相邻文档块

        如果检索到的文档块来自同一文件且 chunk_id 连续，
        可以考虑合并它们以提供更完整的上下文

        Args:
            documents: 文档列表

        Returns:
            合并后的文档列表
        """
        if len(documents) <= 1:
            return documents

        # 按来源和 chunk_id 分组
        source_groups = {}
        for doc in documents:
            source = doc.metadata.get('source', 'unknown')
            chunk_id = doc.metadata.get('chunk_id', -1)

            if source not in source_groups:
                source_groups[source] = []

            source_groups[source].append((chunk_id, doc))

        # 检查每组是否有相邻的块
        merged_docs = []
        merged_count = 0

        for source, chunks in source_groups.items():
            # 按 chunk_id 排序
            chunks.sort(key=lambda x: x[0])

            i = 0
            while i < len(chunks):
                current_id, current_doc = chunks[i]

                # 查找连续的块
                consecutive_chunks = [current_doc]
                j = i + 1

                while j < len(chunks):
                    next_id, next_doc = chunks[j]
                    # 检查是否连续（允许间隔1个块）
                    if next_id - current_id <= 2:
                        consecutive_chunks.append(next_doc)
                        current_id = next_id
                        j += 1
                    else:
                        break

                # 如果有连续的块，合并它们
                if len(consecutive_chunks) > 1:
                    merged_content = "\n\n".join([doc.page_content for doc in consecutive_chunks])
                    merged_metadata = consecutive_chunks[0].metadata.copy()
                    merged_metadata['merged_chunks'] = len(consecutive_chunks)

                    merged_doc = Document(
                        page_content=merged_content,
                        metadata=merged_metadata
                    )
                    merged_docs.append(merged_doc)
                    merged_count += len(consecutive_chunks) - 1
                    i = j
                else:
                    merged_docs.append(current_doc)
                    i += 1

        if merged_count > 0:
            print(f"合并了 {merged_count} 个相邻的文档块")

        return merged_docs

    def deduplicate_by_source(self, documents: List[Document], max_per_source: int = 2) -> List[Document]:
        """
        按来源限制文档数量，避免单一来源占据所有结果

        Args:
            documents: 文档列表
            max_per_source: 每个来源最多保留的文档数量

        Returns:
            按来源限制后的文档列表
        """
        source_counts = {}
        filtered_docs = []

        for doc in documents:
            source = doc.metadata.get('source', 'unknown')

            if source not in source_counts:
                source_counts[source] = 0

            if source_counts[source] < max_per_source:
                filtered_docs.append(doc)
                source_counts[source] += 1

        if len(filtered_docs) < len(documents):
            print(f"按来源限制后保留了 {len(filtered_docs)}/{len(documents)} 个文档")

        return filtered_docs


class SemanticDeduplicator(Deduplicator):
    """
    基于语义的去重器（可选）
    使用向量相似度进行更精确的去重
    """

    def __init__(self, similarity_threshold: float = 0.9, embeddings=None):
        """
        初始化语义去重器

        Args:
            similarity_threshold: 相似度阈值
            embeddings: 嵌入模型（可选）
        """
        super().__init__(similarity_threshold)
        self.embeddings = embeddings
        self.use_semantic = embeddings is not None

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算语义相似度"""
        if self.use_semantic and self.embeddings:
            try:
                # 使用向量相似度
                vec1 = self.embeddings.embed_query(text1)
                vec2 = self.embeddings.embed_query(text2)

                # 计算余弦相似度
                import numpy as np
                vec1 = np.array(vec1)
                vec2 = np.array(vec2)

                cosine_sim = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                return float(cosine_sim)
            except Exception as e:
                print(f"语义相似度计算失败: {e}，使用文本相似度")
                return super()._calculate_similarity(text1, text2)
        else:
            return super()._calculate_similarity(text1, text2)
