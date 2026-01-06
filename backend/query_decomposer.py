"""
问题拆分模块
将复杂问题分解为多个子问题，分别检索和回答
"""
from typing import List
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import re


class QueryDecomposer:
    """问题拆分器"""

    def __init__(self, llm: ChatOllama = None):
        """
        初始化问题拆分器

        Args:
            llm: 语言模型实例
        """
        if llm is None:
            self.llm = ChatOllama(
                model="qwen2.5:7b",
                base_url="http://localhost:11434",
                temperature=0.3,  # 较低温度以获得更确定的输出
            )
        else:
            self.llm = llm

        # 定义问题拆分提示词模板
        self.decompose_prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的问题分析助手。你的任务是分析用户的问题，判断是否需要拆分成多个子问题。

规则：
1. 如果问题简单直接，只涉及一个主题，返回 "SINGLE" 和原问题
2. 如果问题复杂，包含多个层面或"和"、"以及"等连接词，则拆分成2-4个子问题
3. 每个子问题应该独立、清晰、可单独回答
4. 子问题应该保留原问题的上下文

输出格式：
- 简单问题：SINGLE|原问题
- 复杂问题：MULTIPLE|子问题1|子问题2|子问题3

示例1：
问题：什么是因信称义？
输出：SINGLE|什么是因信称义？

示例2：
问题：保罗在罗马书中如何论述因信称义和律法的关系？
输出：MULTIPLE|保罗在罗马书中如何论述因信称义？|保罗在罗马书中如何论述律法？|因信称义和律法之间是什么关系？

示例3：
问题：以弗所书和歌罗西书有什么共同点和区别？
输出：MULTIPLE|以弗所书的主要内容是什么？|歌罗西书的主要内容是什么？|以弗所书和歌罗西书有什么共同点？|以弗所书和歌罗西书有什么区别？

现在请分析用户的问题。"""),
            ("human", "{question}")
        ])

    def decompose(self, question: str) -> List[str]:
        """
        分解问题

        Args:
            question: 原始问题

        Returns:
            子问题列表（如果不需要拆分，则返回包含原问题的单元素列表）
        """
        # 先进行简单规则判断
        if self._is_simple_question(question):
            return [question]

        # 使用 LLM 进行智能拆分
        try:
            messages = self.decompose_prompt.format_messages(question=question)
            response = self.llm.invoke(messages)
            result = response.content.strip()

            # 解析输出
            parts = result.split('|')

            if len(parts) < 2:
                # 解析失败，返回原问题
                return [question]

            question_type = parts[0].strip()

            if question_type == 'SINGLE':
                return [parts[1].strip()]
            elif question_type == 'MULTIPLE':
                sub_questions = [q.strip() for q in parts[1:] if q.strip()]
                # 限制子问题数量
                return sub_questions[:4]
            else:
                return [question]

        except Exception as e:
            print(f"问题拆分失败: {e}，使用原问题")
            return [question]

    def _is_simple_question(self, question: str) -> bool:
        """
        判断是否为简单问题（不需要拆分）

        Args:
            question: 问题文本

        Returns:
            是否为简单问题
        """
        # 检查问题长度
        if len(question) < 15:
            return True

        # 检查是否包含复杂连接词
        complex_patterns = [
            r'和.*?的关系',
            r'以及',
            r'并且',
            r'还有',
            r'另外',
            r'同时',
            r'分别',
            r'都.*?吗',
            r'有什么.*?和.*?',
            r'.*?和.*?的.*?',
        ]

        for pattern in complex_patterns:
            if re.search(pattern, question):
                return False

        # 检查是否包含多个问号
        if question.count('？') > 1 or question.count('?') > 1:
            return False

        # 检查是否包含列举
        if '、' in question and question.count('、') >= 2:
            return False

        return True

    def should_decompose(self, question: str) -> bool:
        """
        判断问题是否应该被拆分

        Args:
            question: 问题文本

        Returns:
            是否应该拆分
        """
        return not self._is_simple_question(question)


class SubQuestionAnswerer:
    """子问题回答器"""

    def __init__(self):
        """初始化子问题回答器"""
        pass

    def merge_answers(self, question: str, sub_qa_pairs: List[tuple]) -> str:
        """
        合并多个子问题的答案

        Args:
            question: 原始问题
            sub_qa_pairs: 子问题和答案的列表 [(子问题1, 答案1), (子问题2, 答案2), ...]

        Returns:
            合并后的答案
        """
        if not sub_qa_pairs:
            return "抱歉，无法找到相关信息。"

        if len(sub_qa_pairs) == 1:
            return sub_qa_pairs[0][1]

        # 构建综合答案
        merged_answer = f"关于「{question}」，让我从几个方面来回答：\n\n"

        for i, (sub_q, sub_a) in enumerate(sub_qa_pairs, 1):
            merged_answer += f"**{i}. {sub_q}**\n{sub_a}\n\n"

        # 添加总结
        merged_answer += "**综合来看**：\n"
        merged_answer += "以上几个方面共同构成了对您问题的完整回答。"

        return merged_answer

    def format_sub_answer(self, sub_question: str, answer: str) -> str:
        """
        格式化单个子问题的答案

        Args:
            sub_question: 子问题
            answer: 答案

        Returns:
            格式化后的答案
        """
        return f"【{sub_question}】\n{answer}"
