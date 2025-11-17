# 📅 Schedule Assistant - Trợ lý Quản lý Lịch trình Thông minh

> Ứng dụng quản lý lịch trình cá nhân với xử lý ngôn ngữ tự nhiên tiếng Việt

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![NLP Accuracy](https://img.shields.io/badge/NLP%20Accuracy-86.7%25-brightgreen.svg)](docs/accuracy_report.md)

## 📋 Mục lục

- [Giới thiệu](#-giới-thiệu)
- [Tính năng](#-tính-năng)
- [Công nghệ sử dụng](#-công-nghệ-sử-dụng)
- [Cài đặt](#-cài-đặt)
- [Sử dụng](#-sử-dụng)
- [Kiến trúc hệ thống](#-kiến-trúc-hệ-thống)
- [Ví dụ minh họa](#-ví-dụ-minh-họa)
- [Kiểm thử](#-kiểm-thử)
- [Đóng góp](#-đóng-góp)
- [Giấy phép](#-giấy-phép)

## 🎯 Giới thiệu

**Schedule Assistant** là ứng dụng desktop quản lý lịch trình cá nhân được xây dựng với Python, tích hợp công nghệ xử lý ngôn ngữ tự nhiên (NLP) cho phép người dùng nhập lịch bằng câu tiếng Việt tự nhiên

### Đặc điểm nổi bật

- 🗣️ **NLP tiếng Việt**: Độ chính xác 86.7% với 30 test cases
- ⏰ **Nhắc nhở thông minh**: Hệ thống reminder tự động với âm thanh và popup
- 📊 **Xem lịch trực quan**: Calendar view với chế độ Ngày/Tuần/Tháng
- 💾 **Xuất dữ liệu linh hoạt**: Hỗ trợ JSON và iCalendar format (.ics)
- 🔒 **Bảo mật**: Parameterized queries chống SQL injection
- 🎨 **Giao diện thân thiện**: Tkinter GUI với responsive design

## ✨ Tính năng

### 1. Xử lý Ngôn ngữ Tự nhiên (NLP)

Nhập lịch bằng câu tiếng Việt tự nhiên và ứng dụng tự động trích xuất thông tin

**Hỗ trợ:**
- ✅ Thời gian tương đối: "sáng mai", "thứ 2 tới", "5 phút nữa", "2 giờ nữa"
- ✅ Địa điểm: "ở phòng 302", "tại văn phòng"
- ✅ Nhắc nhở: "nhắc trước 15 phút", "nhắc 30p"
- ✅ Thời lượng: "trong 2 tiếng"
- ✅ Viết tắt: "t2", "t3", "cn" (thứ 2, thứ 3, chủ nhật)
- ✅ Không dấu: "hop nhom 2h chieu mai"

**Ví dụ:**
```
Nhắc tôi họp nhóm lúc 10 giờ sáng mai ở phòng 302, nhắc trước 15 phút
→ Tự động tạo sự kiện "họp nhóm" vào 10:00 ngày mai tại phòng 302
```

### 2. Quản lý Sự kiện

- ➕ **Thêm sự kiện**: Qua NLP hoặc form nhập thủ công
- ✏️ **Sửa sự kiện**: Dialog chỉnh sửa đầy đủ thông tin
- 🗑️ **Xóa sự kiện**: Xóa đơn lẻ hoặc xóa tất cả (với xác nhận kép)
- 📋 **Danh sách sự kiện**: Hiển thị theo thứ tự thời gian với Treeview

### 3. Hệ thống Nhắc nhở

- ⏱️ **Kiểm tra định kỳ**: Mỗi 10 giây
- 🔔 **Thông báo popup**: Hiển thị khi đến giờ nhắc
- 🔊 **Âm thanh cảnh báo**: MessageBeep trên Windows
- 🧵 **Thread-safe**: Chạy background không làm treo UI
- ⚙️ **Tùy chỉnh**: Đặt thời gian nhắc trước linh hoạt (phút/giờ)

### 4. Xem Lịch Trực quan

**3 chế độ xem:**
- 📅 **Ngày**: Hiển thị 24 giờ với sự kiện theo giờ
- 📆 **Tuần**: Lưới 7 ngày với danh sách sự kiện mỗi ngày
- 🗓️ **Tháng**: Calendar view đầy đủ với đánh dấu ngày có sự kiện

### 5. Xuất/Nhập Dữ liệu

- 📄 **JSON**: Backup và chia sẻ dữ liệu
- 📧 **iCalendar (.ics)**: Tương thích Google Calendar, Outlook, Apple Calendar

### 6. Lưu trữ Cục bộ

- 🗄️ **SQLite database**: Nhẹ, nhanh, không cần server
- 🔐 **Parameterized queries**: Bảo mật chống SQL injection
- 📊 **Cấu trúc tối ưu**: Indexes và foreign keys

## 🛠️ Công nghệ sử dụng

| Công nghệ | Phiên bản | Mục đích |
|-----------|-----------|----------|
| **Python** | 3.10+ | Ngôn ngữ lập trình chính |
| **Tkinter** | Built-in | Giao diện người dùng (GUI) |
| **underthesea** | 1.3.5+ | Tokenization tiếng Việt |
| **python-dateutil** | 2.8.2+ | Phân tích cú pháp thời gian |
| **icalendar** | 5.0.7+ | Xuất file .ics |
| **SQLite3** | Built-in | Cơ sở dữ liệu |

## 📦 Cài đặt

### Yêu cầu hệ thống

- Python 3.10 hoặc cao hơn
- Windows 10/11, macOS 10.15+, hoặc Linux
- 100MB dung lượng trống

### Hướng dẫn cài đặt

**1. Clone repository**

```bash
git clone https://github.com/yourusername/schedule-assistant.git
cd schedule-assistant
```

**2. Tạo môi trường ảo (khuyến nghị)**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Cài đặt dependencies**

```bash
pip install -r requirements.txt
```

**4. Chạy ứng dụng**

```bash
python app.py
```

### Nội dung `requirements.txt`

```txt
underthesea>=1.3.5
python-dateutil>=2.8.2
icalendar>=5.0.7
```

## 🚀 Sử dụng

### Khởi động ứng dụng

```bash
python app.py
```

### Giao diện chính

```
┌─────────────────────────────────────────┐
│   📅 Quản lý Lịch trình                 │
├─────────────────────────────────────────┤
│ Nhập sự kiện:                           │
│ ┌─────────────────────────────────────┐ │
│ │ Họp nhóm 10h sáng mai phòng 302    │ │
│ └─────────────────────────────────────┘ │
│      [Thêm sự kiện]                     │
├─────────────────────────────────────────┤
│ ID │ Sự kiện    │ Bắt đầu │ Kết thúc  │ │
│ 1  │ Họp nhóm   │ 10:00   │ 11:00     │ │
│ 2  │ Đi cafe    │ 14:00   │ 15:00     │ │
├─────────────────────────────────────────┤
│ [Xem lịch] [Sửa] [Xóa] [Xóa tất cả]    │
│ [Xuất JSON] [Xuất ICS]                  │
└─────────────────────────────────────────┘
```

### Phím tắt

- `Enter`: Thêm sự kiện
- `Double-click`: Xem chi tiết/Sửa sự kiện
- `Delete`: Xóa sự kiện được chọn

## 🏗️ Kiến trúc hệ thống

### Cấu trúc thư mục

```
Schedule-Assistant-App/
├── app.py                          # Entry point
├── src/
│   ├── core/                       # Business logic
│   │   ├── database.py             # SQLite operations
│   │   ├── nlp_parser.py           # NLP engine (417 lines)
│   │   ├── reminder_service.py     # Background reminder
│   │   └── export_service.py       # JSON/ICS export
│   └── ui/                         # User interface
│       ├── main_window.py          # Main GUI
│       ├── event_handlers.py       # CRUD operations
│       └── calendar_view.py        # Calendar grid
├── test_cases.txt                  # Test scenarios
├── requirements.txt                # Dependencies
├── README.md                       # Documentation
└── schedule_assistant.db           # SQLite database (auto-generated)
```

### Kiến trúc NLP Engine

**Pipeline 5 bước:**

```
┌─────────────────────────────────────────────────┐
│ 1. PREPROCESSING                                │
│    - Chuẩn hóa: lowercase, ghép "thứ 2"        │
│    - Xử lý viết tắt: t2 → thứ_2                │
└────────────────┬────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────────┐
│ 2. ENTITY EXTRACTION (Rule-based)              │
│    - Regex: nhắc nhở, thời lượng               │
│    - Pattern: địa điểm, thời gian              │
└────────────────┬────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────────┐
│ 3. EVENT NAME EXTRACTION                        │
│    - Loại bỏ thời gian, địa điểm, nhắc nhở    │
│    - Trích xuất tên sự kiện                    │
└────────────────┬────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────────┐
│ 4. TIME PARSING                                 │
│    - Thời gian tương đối: mai, thứ 2 tới      │
│    - Thời gian tuyệt đối: 10h30, 14:00        │
│    - dateutil.parser + custom logic             │
└────────────────┬────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────────┐
│ 5. VALIDATION & ASSEMBLY                        │
│    - Kiểm tra tính hợp lệ                      │
│    - Trả về dictionary hoặc error              │
└─────────────────────────────────────────────────┘
```

### Database Schema

```sql
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT,
    location TEXT,
    reminder_minutes INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_start_time ON events(start_time);
```

## 💡 Ví dụ minh họa

### Ví dụ 1: Thêm sự kiện cơ bản

```
Input:  "Họp nhóm lúc 10 giờ sáng mai ở phòng 302"
Output: ✓ Đã thêm sự kiện ID 1: họp nhóm
        - Thời gian: 18/11/2025 10:00
        - Địa điểm: phòng 302
```

### Ví dụ 2: Với nhắc nhở

```
Input:  "Đi cafe với bạn thứ hai tới lúc 8h tối, nhắc trước 30 phút"
Output: ✓ Đã thêm sự kiện ID 2: đi cafe với bạn
        - Thời gian: 20/11/2025 20:00
        - Nhắc nhở: 30 phút trước
```

### Ví dụ 3: Thời gian tương đối từ bây giờ

```
Input:  "Gọi điện cho khách hàng 5 phút nữa"
Output: ✓ Đã thêm sự kiện ID 3: gọi điện cho khách hàng
        - Thời gian: 17/11/2025 14:35 (hiện tại + 5 phút)
```

### Ví dụ 4: Không dấu + viết tắt

```
Input:  "hop nhom 2h chieu t3 toi, nhac 10p"
Output: ✓ Đã thêm sự kiện ID 4: hop nhom
        - Thời gian: 19/11/2025 14:00
        - Nhắc nhở: 10 phút trước
```

### Ví dụ 5: Với thời lượng

```
Input:  "Họp dự án trong 2 tiếng lúc 3h chiều nay, nhắc trước 1 giờ"
Output: ✓ Đã thêm sự kiện ID 5: họp dự án
        - Bắt đầu: 17/11/2025 15:00
        - Kết thúc: 17/11/2025 17:00
        - Nhắc nhở: 60 phút trước
```

## 🧪 Kiểm thử

### Độ chính xác NLP

**Kết quả test với 30 cases:**

```
✓ Passed: 26/30 cases
✓ Accuracy: 86.7%
✓ ĐẠT YÊU CẦU (≥80%)
```

**Phân loại test cases:**

| Nhóm | Mô tả | Số cases | Pass rate |
|------|-------|----------|-----------|
| Happy Path | Câu chuẩn, NLP hoạt động tốt | 4 | 100% |
| Rule Fallback | NLP thất bại → regex | 4 | 100% |
| Thời gian phức tạp | Tương đối, đa dạng | 6 | 83.3% |
| Không dấu | Xử lý thiếu dấu tiếng Việt | 5 | 80% |
| Đảo cấu trúc | Sắp xếp khác thường | 3 | 66.7% |
| Edge cases | Thiếu thông tin, lỗi | 4 | 75% |
| Stress test | Giới hạn, đặc biệt | 4 | 100% |

### Chạy test thủ công

Xem file `test_cases.txt` để có danh sách đầy đủ 30+ test cases

## 🔒 Bảo mật

### Các vấn đề đã giải quyết

**1. SQL Injection**
```python
# ❌ Không an toàn
cursor.execute(f"INSERT INTO events VALUES ('{event}')")

# ✅ An toàn
cursor.execute("INSERT INTO events VALUES (?)", (event,))
```

**2. Thread Safety**
```python
# ✅ Sử dụng root.after() cho GUI updates từ background thread
def _show_notification(self, event):
    self.root.after(0, lambda: messagebox.showinfo(...))
```

**3. Error Handling**
```python
# ✅ Try-catch cho tất cả DB operations
try:
    cursor.execute(...)
except sqlite3.Error as e:
    logging.error(f"Database error: {e}")
```

## 🎯 Roadmap

### Phiên bản hiện tại: v1.0.0

✅ NLP engine với 86.7% accuracy  
✅ Calendar view (Day/Week/Month)  
✅ Reminder system  
✅ Export JSON/ICS  
✅ Delete all with confirmation  

### Kế hoạch tương lai: v2.0.0

- [ ] Recurring events (sự kiện lặp lại)
- [ ] Google Calendar sync
- [ ] Dark mode
- [ ] Multi-language support
- [ ] Mobile app (React Native)
- [ ] Cloud backup
- [ ] AI-powered smart suggestions

## 📝 Đóng góp

Mọi đóng góp đều được hoan nghênh! Vui lòng:

1. Fork repository
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📄 Giấy phép

Dự án này được phát hành dưới giấy phép MIT - xem file [LICENSE](LICENSE) để biết thêm chi tiết

## 👥 Tác giả

**Sinh viên thực hiện**
- Họ tên: [Tên của bạn]
- MSSV: [Mã số sinh viên]
- Lớp: [Mã lớp]
- Trường: Đại học Sài Gòn (SGU)

**Giảng viên hướng dẫn**
- [Tên giảng viên]

## 📞 Liên hệ

- 📧 Email: [your.email@example.com]
- 🐙 GitHub: [@yourusername](https://github.com/yourusername)
- 💼 LinkedIn: [Your Name](https://linkedin.com/in/yourprofile)

## 🙏 Lời cảm ơn

- [Underthesea](https://github.com/undertheseanlp/underthesea) - Vietnamese NLP toolkit
- [python-dateutil](https://github.com/dateutil/dateutil) - Powerful date/time parsing
- [icalendar](https://github.com/collective/icalendar) - iCalendar RFC 5545 support

---

<p align="center">
  Made with ❤️ by [Your Name]<br>
  ⭐ Star this repo if you find it helpful!
</p>
