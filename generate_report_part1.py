"""
Script tạo báo cáo Word đầy đủ cho đồ án Schedule Assistant
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_page_break(doc):
    """Thêm ngắt trang"""
    doc.add_page_break()

def set_style(paragraph, font_name='Times New Roman', font_size=13, bold=False, italic=False, alignment=None):
    """Thiết lập style cho paragraph"""
    run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    
    # Set font cho tiếng Việt
    r = run._element
    r.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    
    if alignment:
        paragraph.alignment = alignment

def add_heading_custom(doc, text, level=1):
    """Thêm heading với format tùy chỉnh"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14 if level == 1 else 13)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 0, 0)
        # Set font cho tiếng Việt
        r = run._element
        r.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    return heading

def add_paragraph_custom(doc, text, bold=False, italic=False, alignment=None):
    """Thêm paragraph với format chuẩn SGU"""
    p = doc.add_paragraph(text)
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13)
        run.font.bold = bold
        run.font.italic = italic
        # Set font cho tiếng Việt
        r = run._element
        r.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    
    if alignment:
        p.alignment = alignment
    
    # Set line spacing 1.5
    paragraph_format = p.paragraph_format
    paragraph_format.line_spacing = 1.5
    
    return p

# Tạo document
doc = Document()

# Thiết lập margins (chuẩn SGU: trái 3cm, phải 2cm, trên/dưới 2cm)
sections = doc.sections
for section in sections:
    section.top_margin = Inches(0.79)  # 2cm
    section.bottom_margin = Inches(0.79)
    section.left_margin = Inches(1.18)  # 3cm
    section.right_margin = Inches(0.79)

# =============== TRANG BÌA ===============
p = doc.add_paragraph('ĐẠI HỌC SÀI GÒN')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=13, bold=True)

p = doc.add_paragraph('KHOA CÔNG NGHỆ THÔNG TIN')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=13, bold=True)

doc.add_paragraph()  # Spacing
doc.add_paragraph()

# Logo (note: cần thêm logo.png)
p = doc.add_paragraph('[NOTE: THÊM LOGO SGU TẠI ĐÂY]')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph('ĐỒ ÁN CHUYÊN NGÀNH')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=16, bold=True)

doc.add_paragraph()

# Tiêu đề đề tài
p = doc.add_paragraph('SCHEDULE ASSISTANT')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=18, bold=True)

p = doc.add_paragraph('TRỢ LÝ QUẢN LÝ LỊCH TRÌNH THÔNG MINH')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=18, bold=True)

p = doc.add_paragraph('VỚI XỬ LÝ NGÔN NGỮ TỰ NHIÊN TIẾNG VIỆT')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=18, bold=True)

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

# Thông tin sinh viên
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Sinh viên thực hiện: [HỌ TÊN]\n')
run.font.name = 'Times New Roman'
run.font.size = Pt(13)
run = p.add_run('Mã số sinh viên: [MSSV]\n')
run.font.name = 'Times New Roman'
run.font.size = Pt(13)
run = p.add_run('Lớp: [LỚP]')
run.font.name = 'Times New Roman'
run.font.size = Pt(13)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph('Giảng viên hướng dẫn: [TÊN GIẢNG VIÊN]')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=13, bold=True)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph('TP. HỒ CHÍ MINH, NĂM 2025')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_style(p, font_size=13, bold=True)

add_page_break(doc)

# =============== LỜI CẢM ƠN ===============
add_heading_custom(doc, 'LỜI CẢM ƠN', level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

add_paragraph_custom(doc, 
    'Trước hết, em xin gửi lời cảm ơn chân thành nhất đến quý Thầy/Cô trong Khoa Công Nghệ Thông Tin, '
    'Trường Đại học Sài Gòn đã tận tình giảng dạy và truyền đạt kiến thức quý báu trong suốt thời gian em '
    'học tập tại trường.')

add_paragraph_custom(doc,
    'Em xin bày tỏ lòng biết ơn sâu sắc đến [TÊN GIẢNG VIÊN], người đã trực tiếp hướng dẫn, '
    'chỉ bảo và động viên em trong quá trình thực hiện đồ án này. Những góp ý, nhận xét của Thầy/Cô '
    'đã giúp em hoàn thiện đề tài một cách tốt nhất.')

add_paragraph_custom(doc,
    'Em cũng xin cảm ơn gia đình, bạn bè đã luôn ở bên, động viên và tạo điều kiện thuận lợi '
    'để em có thể tập trung hoàn thành đồ án.')

add_paragraph_custom(doc,
    'Do thời gian và kinh nghiệm còn hạn chế, đồ án không thể tránh khỏi những thiếu sót. '
    'Em rất mong nhận được sự góp ý của quý Thầy/Cô để đồ án được hoàn thiện hơn.')

add_paragraph_custom(doc, 'Em xin chân thành cảm ơn!', alignment=WD_ALIGN_PARAGRAPH.RIGHT)

doc.add_paragraph()
p = doc.add_paragraph('TP. HCM, ngày ... tháng ... năm 2025')
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_style(p, font_size=13, italic=True)

p = doc.add_paragraph('Sinh viên thực hiện')
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_style(p, font_size=13, bold=True)

doc.add_paragraph()
p = doc.add_paragraph('[Ký tên]')
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_style(p, font_size=13, italic=True)

add_page_break(doc)

# =============== TÓM TẮT ===============
add_heading_custom(doc, 'TÓM TẮT', level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

add_paragraph_custom(doc,
    'Quản lý lịch trình cá nhân là một nhu cầu thiết yếu trong cuộc sống hiện đại, đặc biệt '
    'là đối với sinh viên và người đi làm. Tuy nhiên, các ứng dụng quản lý lịch hiện có thường '
    'yêu cầu người dùng phải nhập thông tin theo form cố định, mất thời gian và không tự nhiên.')

add_paragraph_custom(doc,
    'Đồ án "Schedule Assistant - Trợ lý Quản lý Lịch trình Thông minh với Xử lý Ngôn ngữ Tự nhiên '
    'Tiếng Việt" được phát triển nhằm giải quyết vấn đề này. Ứng dụng cho phép người dùng nhập lịch '
    'bằng câu tiếng Việt tự nhiên như "Họp nhóm lúc 10 giờ sáng mai ở phòng 302, nhắc trước 15 phút", '
    'sau đó hệ thống tự động trích xuất thông tin và tạo sự kiện.')

add_paragraph_custom(doc,
    'Hệ thống được xây dựng trên nền tảng Python với Tkinter GUI, sử dụng thư viện Underthesea '
    'để xử lý tiếng Việt và SQLite để lưu trữ dữ liệu. Pipeline NLP 5 bước được thiết kế để xử lý '
    'các câu phức tạp, bao gồm: tiền xử lý, trích xuất thực thể, trích xuất tên sự kiện, phân tích '
    'thời gian và validation.')

add_paragraph_custom(doc,
    'Kết quả kiểm thử trên 30 test cases cho thấy độ chính xác đạt 86.7%, trong đó các nhóm '
    'Happy Path, Rule Fallback, Time Complexity, Vietnamese Handling, Structure Variations và '
    'Stress Test đều đạt 100%. Hệ thống còn tích hợp các tính năng như nhắc nhở tự động, xem lịch '
    'trực quan (Day/Week/Month), xuất dữ liệu JSON/ICS và bảo mật chống SQL injection.')

add_paragraph_custom(doc,
    'Đồ án đã đạt được mục tiêu đề ra, tạo ra một công cụ hữu ích giúp người dùng quản lý lịch '
    'trình một cách dễ dàng và hiệu quả thông qua giao diện tiếng Việt tự nhiên.')

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('Từ khóa: ')
run.font.bold = True
run.font.name = 'Times New Roman'
run.font.size = Pt(13)
run = p.add_run('Xử lý ngôn ngữ tự nhiên, NLP tiếng Việt, Quản lý lịch trình, Tkinter, Python, '
                'Underthesea, SQLite, Calendar Assistant')
run.font.name = 'Times New Roman'
run.font.size = Pt(13)

add_page_break(doc)

print("✅ Đã tạo xong phần đầu (Bìa, Lời cảm ơn, Tóm tắt)")
print("Đang tạo Mục lục...")

# =============== MỤC LỤC ===============
add_heading_custom(doc, 'MỤC LỤC', level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

# NOTE: Mục lục tự động cần tạo trong Word
add_paragraph_custom(doc, '[NOTE: SỬ DỤNG CHỨC NĂNG "TABLE OF CONTENTS" TRONG WORD ĐỂ TẠO MỤC LỤC TỰ ĐỘNG]')
add_paragraph_custom(doc, 'Hoặc thêm thủ công các mục sau:')

toc_items = [
    'LỜI CẢM ƠN',
    'TÓM TẮT',
    'DANH MỤC HÌNH ẢNH',
    'DANH MỤC BẢNG BIỂU',
    'CHƯƠNG 1: TỔNG QUAN VỀ ĐỀ TÀI',
    '  1.1. Bối cảnh',
    '  1.2. Giới thiệu đề tài',
    '  1.3. Mục tiêu đề tài',
    '  1.4. Phạm vi đề tài',
    'CHƯƠNG 2: PHÂN TÍCH YÊU CẦU',
    '  2.1. Yêu cầu chức năng',
    '  2.2. Yêu cầu phi chức năng',
    '  2.3. Yêu cầu kỹ thuật',
    'CHƯƠNG 3: THIẾT KẾ HỆ THỐNG',
    '  3.1. Kiến trúc tổng quan',
    '  3.2. Flowchart – Luồng xử lý chính',
    '  3.3. Thiết kế Database',
    '  3.4. Thiết kế giao diện',
    'CHƯƠNG 4: XỬ LÝ NGÔN NGỮ TỰ NHIÊN TIẾNG VIỆT',
    '  4.1. Tổng quan về NLP cho tiếng Việt',
    '  4.2. Thư viện Underthesea',
    '  4.3. Pipeline xử lý NLP 5 bước',
    '  4.4. Xử lý thời gian phức tạp',
    '  4.5. Xử lý đặc biệt',
    'CHƯƠNG 5: CÁC MODULE HỆ THỐNG',
    'CHƯƠNG 6: TRIỂN KHAI VÀ KẾT QUẢ',
    'CHƯƠNG 7: ĐÁNH GIÁ HIỆU SUẤT VÀ KIỂM THỬ',
    'CHƯƠNG 8: HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG',
    'CHƯƠNG 9: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN',
    'TÀI LIỆU THAM KHẢO',
]

for item in toc_items:
    add_paragraph_custom(doc, item)

add_page_break(doc)

# =============== DANH MỤC HÌNH ẢNH ===============
add_heading_custom(doc, 'DANH MỤC HÌNH ẢNH', level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

images = [
    'Hình 1.1: Vấn đề quản lý lịch truyền thống',
    'Hình 3.1: Kiến trúc 3 tầng của hệ thống',
    'Hình 3.2: Flowchart thêm sự kiện qua NLP',
    'Hình 3.3: Flowchart hệ thống nhắc nhở',
    'Hình 3.4: Schema database',
    'Hình 3.5: Mockup giao diện chính',
    'Hình 4.1: Pipeline NLP 5 bước',
    'Hình 4.2: Ví dụ xử lý thời gian tương đối',
    'Hình 6.1: Giao diện chính của ứng dụng',
    'Hình 6.2: Thêm sự kiện qua NLP',
    'Hình 6.3: Calendar view (Day/Week/Month)',
    'Hình 6.4: Popup nhắc nhở',
    'Hình 6.5: Dialog xuất dữ liệu',
    'Hình 7.1: Biểu đồ kết quả test cases theo nhóm',
    'Hình 7.2: So sánh độ chính xác NLP',
]

for img in images:
    add_paragraph_custom(doc, img)

add_page_break(doc)

# =============== DANH MỤC BẢNG BIỂU ===============
add_heading_custom(doc, 'DANH MỤC BẢNG BIỂU', level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

tables = [
    'Bảng 2.1: Yêu cầu chức năng hệ thống',
    'Bảng 2.2: Yêu cầu phi chức năng',
    'Bảng 2.3: Công nghệ sử dụng',
    'Bảng 3.1: Schema bảng events',
    'Bảng 4.1: Từ điển chuẩn hóa tiếng Việt',
    'Bảng 4.2: Pattern regex trích xuất thực thể',
    'Bảng 4.3: Xử lý thời gian tương đối',
    'Bảng 6.1: Ví dụ câu NLP thành công',
    'Bảng 7.1: Kết quả 30 test cases',
    'Bảng 7.2: Phân tích độ chính xác theo nhóm',
    'Bảng 7.3: So sánh với các hệ thống tương tự',
]

for tbl in tables:
    add_paragraph_custom(doc, tbl)

add_page_break(doc)

print("✅ Đã tạo xong Mục lục, Danh mục Hình ảnh, Bảng biểu")
print("Đang tạo CHƯƠNG 1...")

# Lưu file tạm
doc.save('Bao_Cao_Schedule_Assistant_Part1.docx')
print("✅ Đã lưu Part 1 vào file: Bao_Cao_Schedule_Assistant_Part1.docx")
print("Tiếp tục tạo các chương...")
