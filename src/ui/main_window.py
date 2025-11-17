import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from src.core import database as db
from src.core import nlp_parser as nlp
from src.core.reminder_service import ReminderService
from src.core.export_service import ExportService
from src.ui.event_handlers import EventHandlers
from src.ui.calendar_view import CalendarView


class ScheduleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Trợ lý Quản lý Lịch trình")
        self.root.geometry("900x600")

        db.init_db()

        # Khởi tạo các service
        self.reminder_service = ReminderService(root, db)
        self.export_service = ExportService(db)
        self.event_handlers = EventHandlers(db, nlp)
        self.calendar_view = CalendarView(root, db)

        # Cấu hình style
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Tạo giao diện
        self._create_widgets()
        
        # Tải dữ liệu
        self.populate_event_list()

        # Khởi động dịch vụ nhắc nhở
        self.reminder_service.start()

    def _create_widgets(self):
        """Tạo các widget giao diện"""
        # Frame nhập liệu NLP
        nlp_frame = ttk.Frame(self.root, padding="10")
        nlp_frame.pack(fill="x")

        ttk.Label(nlp_frame, text="Nhập yêu cầu:").pack(side="left", padx=5)
        
        self.nlp_entry = ttk.Entry(nlp_frame, width=70)
        self.nlp_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.nlp_entry.bind('<Return>', lambda e: self._handle_add_event())

        ttk.Button(nlp_frame, text="Thêm sự kiện", command=self._handle_add_event).pack(side="left", padx=5)

        # Frame danh sách sự kiện
        list_frame = ttk.Frame(self.root, padding="10")
        list_frame.pack(fill="both", expand=True)

        columns = ("id", "event", "start_time", "end_time", "location", "reminder")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        # Thiết lập cột
        self.tree.heading("id", text="ID")
        self.tree.heading("event", text="Sự kiện")
        self.tree.heading("start_time", text="Bắt đầu")
        self.tree.heading("end_time", text="Kết thúc")
        self.tree.heading("location", text="Địa điểm")
        self.tree.heading("reminder", text="Nhắc (phút)")

        self.tree.column("id", width=40, stretch=False)
        self.tree.column("event", width=300)
        self.tree.column("start_time", width=150)
        self.tree.column("end_time", width=150)
        self.tree.column("location", width=150)
        self.tree.column("reminder", width=80, stretch=False)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # Frame nút chức năng
        action_frame = ttk.Frame(self.root, padding="10")
        action_frame.pack(fill="x")

        ttk.Button(action_frame, text="Xem lịch", command=self._show_calendar).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Sửa sự kiện", command=self._edit_event).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Xóa sự kiện", command=self._delete_event).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Xóa tất cả", command=self._delete_all).pack(side="left", padx=5)

        # Frame xuất/nhập
        io_frame = ttk.Frame(action_frame)
        io_frame.pack(side="right")

        ttk.Button(io_frame, text="Xuất JSON", command=self.export_service.export_to_json).pack(side="left", padx=5)
        ttk.Button(io_frame, text="Xuất ICS", command=self.export_service.export_to_ics).pack(side="left", padx=5)

    def populate_event_list(self):
        """Tải và hiển thị danh sách sự kiện"""
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        try:
            events = db.get_all_events()
            for event in events:
                values = (
                    event['id'],
                    event['event'],
                    self._format_time(event['start_time']),
                    self._format_time(event['end_time']),
                    event['location'] if event['location'] else "N/A",
                    event['reminder_minutes'] if event['reminder_minutes'] else "0"
                )
                self.tree.insert("", "end", values=values)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải danh sách: {e}")

    def _format_time(self, iso_string):
        """Chuyển ISO string sang định dạng hiển thị"""
        if not iso_string:
            return "N/A"
        try:
            dt = datetime.fromisoformat(iso_string)
            return dt.strftime("%H:%M  %d/%m/%Y")
        except:
            return iso_string

    def _get_selected_id(self):
        """Lấy ID sự kiện được chọn"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn một sự kiện từ danh sách.")
            return None
        item = self.tree.item(selected[0])
        return item['values'][0]

    def _handle_add_event(self):
        """Xử lý thêm sự kiện qua NLP"""
        sentence = self.nlp_entry.get().strip()
        if not sentence:
            messagebox.showwarning("Rỗng", "Vui lòng nhập mô tả sự kiện.")
            return

        success, message = self.event_handlers.add_event_from_nlp(sentence)
        
        if success:
            messagebox.showinfo("Thành công", message)
            self.nlp_entry.delete(0, 'end')
            self.populate_event_list()
        else:
            messagebox.showerror("Lỗi", message)

    def _edit_event(self):
        """Sửa sự kiện được chọn"""
        event_id = self._get_selected_id()
        if not event_id:
            return
        
        success, message = self.event_handlers.edit_event(event_id, self.root)
        if success:
            self.populate_event_list()

    def _delete_event(self):
        """Xóa sự kiện được chọn"""
        event_id = self._get_selected_id()
        if not event_id:
            return
        
        success, message = self.event_handlers.delete_event(event_id)
        if success:
            messagebox.showinfo("Thành công", message)
            self.populate_event_list()

    def _delete_all(self):
        """Xóa tất cả sự kiện"""
        success, message = self.event_handlers.delete_all_events()
        if success:
            messagebox.showinfo("Thành công", message)
            self.populate_event_list()

    def _show_calendar(self):
        """Hiển thị lịch dạng lưới"""
        self.calendar_view.show()
