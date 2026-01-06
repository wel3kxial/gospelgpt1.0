"""
重排序模块
使用多种策略对检索到的文档进行重排序，提高相关性
"""
from typing import List, Tuple
from langchain_core.documents import Document
import re
from collections import Counter


class Reranker:
    """文档重排序类"""

    def __init__(self):
        """初始化重排序器"""
        pass

    def rerank(self, query: str, documents: List[Document], top_k: int = 4) -> List[Document]:
        """
        对文档进行重排序

        Args:
            query: 用户查询
            documents: 待排序的文档列表
            top_k: 返回的文档数量

        Returns:
            重排序后的文档列表
        """
        if not documents:
            return []

        # 计算每个文档的相关性分数
        scored_docs = []
        for doc in documents:
            score = self._calculate_relevance_score(query, doc)
            scored_docs.append((doc, score))

        # 按分数降序排序
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        # 返回 top_k 个文档
        return [doc for doc, score in scored_docs[:top_k]]

    def _calculate_relevance_score(self, query: str, document: Document) -> float:
        """
        计算文档与查询的相关性分数

        结合多个因素：
        1. 关键词匹配度
        2. 语义相关性（基于共现词）
        3. 文档长度惩罚（避免过长文档）

        Args:
            query: 用户查询
            document: 文档

        Returns:
            相关性分数 (0-1)
        """
        content = document.page_content.lower()
        query_lower = query.lower()

        # 1. 关键词匹配分数 (0-0.5)
        keyword_score = self._keyword_matching_score(query_lower, content)

        # 2. TF-IDF 风格的词频分数 (0-0.3)
        tf_score = self._term_frequency_score(query_lower, content)

        # 3. 问题词匹配（"什么"、"如何"、"为什么"等）(0-0.2)
        question_score = self._question_type_score(query_lower, content)

        # 组合分数
        total_score = keyword_score + tf_score + question_score

        return min(total_score, 1.0)

    def _keyword_matching_score(self, query: str, content: str) -> float:
        """关键词匹配分数"""
        # 提取查询中的关键词（去除常用词）
        stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没', '看', '好', '自己', '这', '那', '里', '吗', '呢'}

        # 分词（简单按字符分）
        query_words = [w for w in re.findall(r'[\u4e00-\u9fff]+', query) if w not in stopwords]

        if not query_words:
            return 0.0

        # 计算匹配的词数
        matches = sum(1 for word in query_words if word in content)

        # 归一化
        score = matches / len(query_words)

        return score * 0.5  # 最高 0.5 分

    def _term_frequency_score(self, query: str, content: str) -> float:
        """词频分数"""
        query_words = re.findall(r'[\u4e00-\u9fff]+', query)

        if not query_words:
            return 0.0

        # 计算查询词在文档中的总出现次数
        total_count = sum(content.count(word) for word in query_words)

        # 归一化（使用对数避免过大的值）
        import math
        score = math.log1p(total_count) / 10

        return min(score, 0.3)  # 最高 0.3 分

    def _question_type_score(self, query: str, content: str) -> float:
        """问题类型匹配分数"""
        # 检测问题类型
        question_patterns = {
            '什么': ['定义', '是', '指', '意思', '含义'],
            '如何': ['方法', '步骤', '做', '实践', '应用'],
            '为什么': ['原因', '因为', '所以', '导致', '缘故'],
            '哪些': ['包括', '有', '分为', '类型'],
            '谁': ['人', '使徒', '门徒', '保罗', '彼得'],
            '哪里': ['地方', '地区', '城市', '教会'],
            '什么时候': ['时间', '时候', '期间', '日子']
        }

        score = 0.0
        for question_word, related_words in question_patterns.items():
            if question_word in query:
                # 检查相关词是否出现在内容中
                matches = sum(1 for word in related_words if word in content)
                score += matches * 0.04  # 每个匹配词 0.04 分

        return min(score, 0.2)  # 最高 0.2 分


class CrossEncoderReranker(Reranker):
    """
    使用交叉编码器的重排序器（可选）
    如果安装了 sentence-transformers，可以使用此类
    """

    def __init__(self, model_name: str = None):
        """
        初始化交叉编码器重排序器

        Args:
            model_name: 模型名称（如果为 None，则回退到基础重排序器）
        """
        super().__init__()
        self.model = None
        self.use_cross_encoder = False

        if model_name:
            try:
                from sentence_transformers import CrossEncoder
                self.model = CrossEncoder(model_name)
                self.use_cross_encoder = True
                print(f"使用交叉编码器模型: {model_name}")
            except ImportError:
                print("sentence-transformers 未安装，使用基础重排序器")
            except Exception as e:
                print(f"加载交叉编码器失败: {e}，使用基础重排序器")

    def rerank(self, query: str, documents: List[Document], top_k: int = 4) -> List[Document]:
        """重排序文档"""
        if not documents:
            return []

        if self.use_cross_encoder and self.model:
            return self._cross_encoder_rerank(query, documents, top_k)
        else:
            return super().rerank(query, documents, top_k)

    def _cross_encoder_rerank(self, query: str, documents: List[Document], top_k: int) -> List[Document]:
        """使用交叉编码器重排序"""
        # 准备输入对
        pairs = [[query, doc.page_content] for doc in documents]

        # 计算分数
        scores = self.model.predict(pairs)

        # 排序
        scored_docs = list(zip(documents, scores))
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        return [doc for doc, score in scored_docs[:top_k]]
