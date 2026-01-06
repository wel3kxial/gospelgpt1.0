"""
测试新文档格式支持
演示 DOCX 和 Markdown 文件的处理
"""
from document_processor import DocumentProcessor
from pathlib import Path


def create_test_markdown():
    """创建测试 Markdown 文件"""
    test_md = Path("test_example.md")

    content = """# 圣经学习笔记

## 因信称义

因信称义是基督教神学的核心教义之一。这个教义强调：

1. **信心的重要性** - 人不是靠行为得救，而是靠信心
2. **神的恩典** - 救恩完全是神的恩赐
3. **基督的工作** - 耶稣基督在十字架上的牺牲是救赎的基础

### 圣经依据

罗马书 3:28 说："所以我们看定了，人称义是因着信，不在乎遵行律法。"

### 实际应用

- 不要依靠自己的好行为
- 完全信靠耶稣基督
- 活出感恩的生命

## 属灵成长

属灵成长是一个持续的过程，需要：

* 每日读经祷告
* 参加教会聚会
* 与弟兄姊妹团契
* 实践圣经教导

---

**总结**：信仰不是一次性的决定，而是一生的追求。
"""

    with open(test_md, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✓ 创建测试 Markdown 文件: {test_md}")
    return test_md


def create_test_docx():
    """创建测试 DOCX 文件"""
    try:
        from docx import Document

        test_docx = Path("test_example.docx")

        doc = Document()
        doc.add_heading('圣经讲道笔记', 0)

        doc.add_heading('1. 引言', level=1)
        doc.add_paragraph('本文档测试 DOCX 格式文件的处理能力。')

        doc.add_heading('2. 主要内容', level=1)
        doc.add_paragraph('这是关于十字架道路的讲道笔记。')

        doc.add_paragraph('十字架的道路包含以下几个方面：')
        doc.add_paragraph('舍己 - 放下自我中心', style='List Bullet')
        doc.add_paragraph('背十字架 - 接受神的旨意', style='List Bullet')
        doc.add_paragraph('跟从主 - 效法基督的榜样', style='List Bullet')

        # 添加表格
        table = doc.add_table(rows=3, cols=2)
        table.style = 'Light Grid Accent 1'

        # 表头
        table.rows[0].cells[0].text = '属性'
        table.rows[0].cells[1].text = '说明'

        # 数据
        table.rows[1].cells[0].text = '舍己'
        table.rows[1].cells[1].text = '放弃自我意志'

        table.rows[2].cells[0].text = '背十字架'
        table.rows[2].cells[1].text = '接受苦难和试炼'

        doc.add_heading('3. 结论', level=1)
        doc.add_paragraph('十字架的道路虽然艰难，但却是通往永生的唯一道路。')

        doc.save(test_docx)
        print(f"✓ 创建测试 DOCX 文件: {test_docx}")
        return test_docx
    except ImportError:
        print("✗ python-docx 未安装，跳过 DOCX 文件创建")
        return None


def test_markdown_processing():
    """测试 Markdown 文件处理"""
    print("\n" + "="*60)
    print("测试 Markdown 文件处理")
    print("="*60)

    # 创建测试文件
    test_file = create_test_markdown()

    # 处理文件
    processor = DocumentProcessor(chunk_size=500, chunk_overlap=100)
    documents = processor.process_document(str(test_file))

    print(f"\n提取结果:")
    print(f"- 总块数: {len(documents)}")

    for i, doc in enumerate(documents, 1):
        print(f"\n块 {i}:")
        print(f"  来源: {doc.metadata['source']}")
        print(f"  内容长度: {len(doc.page_content)} 字符")
        print(f"  内容预览: {doc.page_content[:100]}...")

    # 清理测试文件
    test_file.unlink()
    print(f"\n✓ 清理测试文件")


def test_docx_processing():
    """测试 DOCX 文件处理"""
    print("\n" + "="*60)
    print("测试 DOCX 文件处理")
    print("="*60)

    # 创建测试文件
    test_file = create_test_docx()

    if not test_file:
        print("跳过 DOCX 测试")
        return

    # 处理文件
    processor = DocumentProcessor(chunk_size=500, chunk_overlap=100)
    documents = processor.process_document(str(test_file))

    print(f"\n提取结果:")
    print(f"- 总块数: {len(documents)}")

    for i, doc in enumerate(documents, 1):
        print(f"\n块 {i}:")
        print(f"  来源: {doc.metadata['source']}")
        print(f"  内容长度: {len(doc.page_content)} 字符")
        print(f"  内容预览: {doc.page_content[:100]}...")

    # 清理测试文件
    test_file.unlink()
    print(f"\n✓ 清理测试文件")


def create_test_txt():
    """创建测试 TXT 文件"""
    test_txt = Path("test_example.txt")

    content = """圣经学习 - 属灵生命的成长

一、信仰根基

1. 因信称义
   人称义是因着信，不在乎遵行律法。（罗马书 3:28）

2. 重生得救
   你们蒙了重生，不是由于能坏的种子，乃是由于不能坏的种子，
   是藉着神活泼常存的道。（彼得前书 1:23）

二、属灵操练

- 每日灵修：读经、祷告、默想
- 教会生活：崇拜、团契、服事
- 传福音：见证、分享、关怀

三、生命见证

基督徒的生命应当活出基督的样式：
① 谦卑柔和
② 怜悯慈爱
③ 公义圣洁
④ 信实良善

四、永恒盼望

我们有这指望，如同灵魂的锚，又坚固又牢靠。（希伯来书 6:19）

---
愿主赐福保守！
"""

    # 测试 UTF-8 编码
    with open(test_txt, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✓ 创建测试 TXT 文件 (UTF-8): {test_txt}")
    return test_txt


def test_txt_processing():
    """测试 TXT 文件处理"""
    print("\n" + "="*60)
    print("测试 TXT 文件处理")
    print("="*60)

    # 创建测试文件
    test_file = create_test_txt()

    # 处理文件
    processor = DocumentProcessor(chunk_size=500, chunk_overlap=100)
    documents = processor.process_document(str(test_file))

    print(f"\n提取结果:")
    print(f"- 总块数: {len(documents)}")

    for i, doc in enumerate(documents, 1):
        print(f"\n块 {i}:")
        print(f"  来源: {doc.metadata['source']}")
        print(f"  内容长度: {len(doc.page_content)} 字符")
        print(f"  内容预览: {doc.page_content[:80]}...")

    # 清理测试文件
    test_file.unlink()
    print(f"\n✓ 清理测试文件")


def test_format_support():
    """测试格式支持信息"""
    print("\n" + "="*60)
    print("支持的文档格式")
    print("="*60)

    formats = {
        'EPUB': '电子书格式，常用于出版物',
        'PDF': '便携式文档格式，通用性强',
        'DOCX': 'Microsoft Word 文档（推荐）',
        'DOC': '旧版 Word 文档（需要 textract）',
        'Markdown (.md)': '纯文本标记语言，简洁易读',
        'Markdown (.markdown)': 'Markdown 的另一种扩展名',
        'TXT': '纯文本文件，最通用的格式'
    }

    for fmt, desc in formats.items():
        print(f"✓ {fmt:20} - {desc}")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("GospelGPT 新文档格式支持测试")
    print("="*60)

    test_format_support()
    test_txt_processing()
    test_markdown_processing()
    test_docx_processing()

    print("\n" + "="*60)
    print("所有测试完成！")
    print("="*60)

    print("\n提示:")
    print("- TXT 文件无需额外依赖，直接支持多种编码")
    print("- Markdown 文件无需额外依赖，直接支持")
    print("- DOCX 文件需要 python-docx: pip install python-docx")
    print("- DOC 文件需要 textract（有系统依赖），建议转换为 DOCX")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n测试已中断")
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
