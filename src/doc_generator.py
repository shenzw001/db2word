from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

class DocGenerator:
    def __init__(self):
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        # 设置全局字体
        style = self.doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(10.5)
        style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        
    def add_title(self, title_text):
        heading = self.doc.add_heading(title_text, 0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def add_table_section(self, table_name, table_comment, columns):
        # 章节标题：表名 + 注释
        title = f"{table_name}"
        if table_comment:
            title += f" ({table_comment})"
        
        self.doc.add_heading(title, level=1)

        # 创建表格
        table = self.doc.add_table(rows=1, cols=6)
        table.style = 'Table Grid'
        
        # 表头
        hdr_cells = table.rows[0].cells
        headers = ['字段名', '类型', '主键', '非空', '默认值', '注释']
        for i, header in enumerate(headers):
            hdr_cells[i].text = header
            # 加粗表头
            run = hdr_cells[i].paragraphs[0].runs
            if run:
                run[0].font.bold = True

        # 填充数据
        for col in columns:
            row_cells = table.add_row().cells
            # col 结构: [column_name, data_type, is_nullable, default_value, comment, is_pk]
            # 这里的顺序对应 db_connector.py 中的查询顺序
            
            # 字段名
            row_cells[0].text = str(col['column_name'] or '')
            # 类型
            row_cells[1].text = str(col['data_type'] or '')
            # 主键
            row_cells[2].text = str(col['is_pk'] or '')
            # 非空 (注意 connector 返回的是 'YES'/'NO')
            # 这里的逻辑主要依赖 connector 的返回值
            # connector logic: CASE WHEN a.attnotnull THEN 'NO' ELSE 'YES' END AS is_nullable
            # 'NO' means NOT Nullable (Required), 'YES' means Nullable
            # 我们在表格里通常展示 "是否非空" -> 建议直接展示 '是'/'否'
            is_nullable = "是" if col['is_nullable'] == 'YES' else "否"
            row_cells[3].text = is_nullable
            
            # 默认值
            row_cells[4].text = str(col['default_value'] or '')
            # 注释
            row_cells[5].text = str(col['comment'] or '')

        # 增加一点间距
        self.doc.add_paragraph()

    def save(self, file_path):
        try:
            self.doc.save(file_path)
            print(f"Document saved successfully to: {file_path}")
        except Exception as e:
            print(f"Error saving document: {e}")
            raise
