"""
文档处理模块
负责解析 EPUB、PDF、DOC/DOCX、Markdown 文档，提取文本并进行分块处理
"""
import os
from typing import List
from pathlib import Path
import pypdf
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


class DocumentProcessor:
    """处理多种格式文档的类：EPUB、PDF、DOC/DOCX、Markdown"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        初始化文档处理器

        Args:
            chunk_size: 文本块大小
            chunk_overlap: 文本块重叠大小
        """
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )

    def extract_text_from_epub(self, epub_path: str) -> str:
        """
        从EPUB文件中提取文本

        Args:
            epub_path: EPUB文件路径

        Returns:
            提取的文本内容
        """
        try:
            book = epub.read_epub(epub_path)
            text_content = []

            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    # 解析HTML内容
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    # 提取文本
                    text = soup.get_text(separator='\n', strip=True)
                    if text:
                        text_content.append(text)

            return '\n\n'.join(text_content)
        except Exception as e:
            print(f"处理EPUB文件 {epub_path} 时出错: {str(e)}")
            return ""

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        从PDF文件中提取文本

        Args:
            pdf_path: PDF文件路径

        Returns:
            提取的文本内容
        """
        try:
            text_content = []
            with open(pdf_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)

            return '\n\n'.join(text_content)
        except Exception as e:
            print(f"处理PDF文件 {pdf_path} 时出错: {str(e)}")
            return ""

    def extract_text_from_docx(self, docx_path: str) -> str:
        """
        从DOCX文件中提取文本

        Args:
            docx_path: DOCX文件路径

        Returns:
            提取的文本内容
        """
        try:
            from docx import Document as DocxDocument

            doc = DocxDocument(docx_path)
            text_content = []

            # 提取段落文本
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)

            # 提取表格文本
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_content.append(' | '.join(row_text))

            return '\n\n'.join(text_content)
        except ImportError:
            print(f"python-docx 未安装，无法处理 DOCX 文件: {docx_path}")
            print("请运行: pip install python-docx")
            return ""
        except Exception as e:
            print(f"处理DOCX文件 {docx_path} 时出错: {str(e)}")
            return ""

    def extract_text_from_doc(self, doc_path: str) -> str:
        """
        从DOC文件中提取文本（旧版Word格式）

        Args:
            doc_path: DOC文件路径

        Returns:
            提取的文本内容
        """
        try:
            import textract

            text = textract.process(doc_path).decode('utf-8')
            return text
        except ImportError:
            print(f"textract 未安装，无法处理 DOC 文件: {doc_path}")
            print("请运行: pip install textract")
            print("注意: textract 需要系统依赖，建议将 .doc 文件转换为 .docx 格式")
            return ""
        except Exception as e:
            print(f"处理DOC文件 {doc_path} 时出错: {str(e)}")
            print("提示: 建议将 .doc 文件转换为 .docx 格式以获得更好的兼容性")
            return ""

    def extract_text_from_markdown(self, md_path: str) -> str:
        """
        从Markdown文件中提取文本

        Args:
            md_path: Markdown文件路径

        Returns:
            提取的文本内容
        """
        try:
            with open(md_path, 'r', encoding='utf-8') as file:
                text = file.read()

            # Markdown 可以选择保留格式或转换为纯文本
            # 这里保留原始 Markdown 格式，因为它本身就很可读
            return text
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                with open(md_path, 'r', encoding='gbk') as file:
                    text = file.read()
                return text
            except Exception as e:
                print(f"处理Markdown文件 {md_path} 时编码错误: {str(e)}")
                return ""
        except Exception as e:
            print(f"处理Markdown文件 {md_path} 时出错: {str(e)}")
            return ""

    def extract_text_from_txt(self, txt_path: str) -> str:
        """
        从TXT纯文本文件中提取文本

        Args:
            txt_path: TXT文件路径

        Returns:
            提取的文本内容
        """
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16', 'latin-1']

        for encoding in encodings:
            try:
                with open(txt_path, 'r', encoding=encoding) as file:
                    text = file.read()
                # 成功读取
                return text
            except (UnicodeDecodeError, UnicodeError):
                # 尝试下一个编码
                continue
            except Exception as e:
                print(f"处理TXT文件 {txt_path} 时出错: {str(e)}")
                return ""

        # 所有编码都失败
        print(f"处理TXT文件 {txt_path} 时编码错误: 尝试了所有常见编码")
        print(f"支持的编码: {', '.join(encodings)}")
        return ""

    def process_document(self, file_path: str) -> List[Document]:
        """
        处理单个文档文件

        Args:
            file_path: 文档文件路径

        Returns:
            分块后的文档列表
        """
        file_path = Path(file_path)
        file_name = file_path.name
        file_extension = file_path.suffix.lower()

        # 根据文件类型提取文本
        if file_extension == '.epub':
            text = self.extract_text_from_epub(str(file_path))
        elif file_extension == '.pdf':
            text = self.extract_text_from_pdf(str(file_path))
        elif file_extension == '.docx':
            text = self.extract_text_from_docx(str(file_path))
        elif file_extension == '.doc':
            text = self.extract_text_from_doc(str(file_path))
        elif file_extension in ['.md', '.markdown']:
            text = self.extract_text_from_markdown(str(file_path))
        elif file_extension == '.txt':
            text = self.extract_text_from_txt(str(file_path))
        else:
            print(f"不支持的文件格式: {file_extension}")
            print(f"支持的格式: .epub, .pdf, .docx, .doc, .md, .markdown, .txt")
            return []

        if not text:
            print(f"未能从文件 {file_name} 中提取到文本")
            return []

        # 清理文本
        text = self._clean_text(text)

        # 分块
        chunks = self.text_splitter.split_text(text)

        # 创建Document对象
        documents = []
        for i, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    "source": file_name,
                    "chunk_id": i,
                    "total_chunks": len(chunks)
                }
            )
            documents.append(doc)

        print(f"文件 {file_name} 处理完成: {len(documents)} 个文本块")
        return documents

    def _clean_text(self, text: str) -> str:
        """
        清理文本内容

        Args:
            text: 原始文本

        Returns:
            清理后的文本
        """
        # 移除多余的空白字符
        lines = [line.strip() for line in text.split('\n')]
        lines = [line for line in lines if line]
        text = '\n'.join(lines)

        # 移除多余的空行
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')

        return text

    def process_directory(self, directory_path: str) -> List[Document]:
        """
        处理目录中的所有文档

        Args:
            directory_path: 目录路径

        Returns:
            所有文档的分块列表
        """
        all_documents = []
        directory = Path(directory_path)

        # 查找所有支持的文件格式
        supported_extensions = ['*.epub', '*.pdf', '*.docx', '*.doc', '*.md', '*.markdown', '*.txt']
        all_files = []

        for extension in supported_extensions:
            files = list(directory.glob(extension))
            all_files.extend(files)

        # 按文件名排序
        all_files.sort(key=lambda x: x.name)

        print(f"找到 {len(all_files)} 个文档文件")
        if all_files:
            # 统计各类型文件数量
            file_types = {}
            for file in all_files:
                ext = file.suffix.lower()
                file_types[ext] = file_types.get(ext, 0) + 1

            print("文件类型分布:")
            for ext, count in sorted(file_types.items()):
                print(f"  {ext}: {count} 个")

        for file_path in all_files:
            documents = self.process_document(str(file_path))
            all_documents.extend(documents)

        print(f"总共处理了 {len(all_documents)} 个文本块")
        return all_documents
