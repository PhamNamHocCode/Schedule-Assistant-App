"""
Event Handlers - Xử lý các thao tác với sự kiện
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class EventHandlers:
    def __init__(self, database, nlp_parser):
        self.db = database
        self.nlp = nlp_parser
    
    def add_event_from_nlp(self, sentence):
        """Thêm sự kiện từ câu NLP"""
        try:
            result = self.nlp.parse_sentence(sentence)
            
            if not result.get("event"):
                return False, "Không thể xác định tên sự kiện."
            
            if not result.get("start_time"):
                return False, "Không thể xác định thời gian."
            
            event_id = self.db.add_event(result)
            return True, f"Đã thêm sự kiện ID {event_id}: {result['event']}"
            
        except Exception as e:
            return False, f"Lỗi: {e}"
    
    def delete_event(self, event_id):
        """Xóa một sự kiện"""
        if messagebox.askyesno("Xác nhận", f"Xóa sự kiện ID {event_id}?"):
            try:
                self.db.delete_event(event_id)
                return True, "Đã xóa sự kiện."
            except Exception as e:
                return False, f"Lỗi: {e}"
        return False, "Đã hủy."
    
    def delete_all_events(self):
        """Xóa tất cả sự kiện"""
        events = self.db.get_all_events()
        event_count = len(events)
        
        if event_count == 0:
            messagebox.showinfo("Thông báo", "Không có sự kiện nào.")
            return False, ""
        
        confirm1 = messagebox.askyesno(
            "Xác nhận",
            f"Xóa TẤT CẢ {event_count} sự kiện?\n\nKhông thể hoàn tác!",
            icon="warning"
        )
        
        if not confirm1:
            return False, "Đã hủy."
        
        confirm2 = messagebox.askyesno(
            "Xác nhận lần 2",
            f"Xác nhận cuối!\n\nXóa {event_count} sự kiện?",
            icon="warning"
        )
        
        if confirm2:
            try:
                deleted = self.db.delete_all_events()
                return True, f"Đã xóa {deleted} sự kiện."
            except Exception as e:
                return False, f"Lỗi: {e}"
        
        return False, "Đã hủy."
    
    def edit_event(self, event_id, root):
        """Sửa sự kiện"""
        try:
            event = self.db.get_event_by_id(event_id)
            if not event:
                messagebox.showerror("Lỗi", "Không tìm thấy sự kiện.")
                return False, ""
            
            self._show_edit_dialog(event_id, event, root)
            return True, ""
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể sửa: {e}")
            return False, ""
    
    def _show_edit_dialog(self, event_id, event, root):
        """Sửa sự kiện"""
        dialog = tk.Toplevel(root)
        dialog.title(f"Sửa sự kiện ID {event_id}")
        dialog.geometry("600x500")
        dialog.transient(root)
        dialog.grab_set()
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # Các trường nhập liệu
        fields = []
        
        # Tên sự kiện
        ttk.Label(main_frame, text="Tên sự kiện:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky="w", pady=5)
        event_var = tk.StringVar(value=event['event'])
        event_entry = ttk.Entry(main_frame, textvariable=event_var, width=50)
        event_entry.grid(row=0, column=1, pady=5, padx=5)
        fields.append(('event', event_var))
        
        # Thời gian bắt đầu
        ttk.Label(main_frame, text="Bắt đầu:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky="w", pady=5)
        start_var = tk.StringVar(value=event['start_time'])
        start_entry = ttk.Entry(main_frame, textvariable=start_var, width=50)
        start_entry.grid(row=1, column=1, pady=5, padx=5)
        ttk.Label(main_frame, text="(YYYY-MM-DDTHH:MM:SS)", font=('Arial', 8), foreground="gray").grid(row=2, column=1, sticky="w", padx=5)
        fields.append(('start_time', start_var))
        
        # Thời gian kết thúc
        ttk.Label(main_frame, text="Kết thúc:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky="w", pady=5)
        end_var = tk.StringVar(value=event['end_time'] if event['end_time'] else "")
        end_entry = ttk.Entry(main_frame, textvariable=end_var, width=50)
        end_entry.grid(row=3, column=1, pady=5, padx=5)
        fields.append(('end_time', end_var))
        
        # Địa điểm
        ttk.Label(main_frame, text="Địa điểm:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky="w", pady=5)
        loc_var = tk.StringVar(value=event['location'] if event['location'] else "")
        loc_entry = ttk.Entry(main_frame, textvariable=loc_var, width=50)
        loc_entry.grid(row=4, column=1, pady=5, padx=5)
        fields.append(('location', loc_var))
        
        # Nhắc nhở
        ttk.Label(main_frame, text="Nhắc trước (phút):", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky="w", pady=5)
        rem_var = tk.StringVar(value=str(event['reminder_minutes'] if event['reminder_minutes'] else 0))
        rem_entry = ttk.Entry(main_frame, textvariable=rem_var, width=50)
        rem_entry.grid(row=5, column=1, pady=5, padx=5)
        fields.append(('reminder_minutes', rem_var))
        
        # Nút lưu và hủy
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def save():
            try:
                updated_data = {}
                for field_name, var in fields:
                    value = var.get().strip()
                    if field_name == 'reminder_minutes':
                        updated_data[field_name] = int(value) if value else 0
                    else:
                        updated_data[field_name] = value if value else None
                
                self.db.update_event(event_id, updated_data)
                messagebox.showinfo("Thành công", "Đã cập nhật sự kiện.")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")
        
        ttk.Button(btn_frame, text="Lưu", command=save, width=15).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Hủy", command=dialog.destroy, width=15).pack(side="left", padx=10)
        
        dialog.bind('<Return>', lambda e: save())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
