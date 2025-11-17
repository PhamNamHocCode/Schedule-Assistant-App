"""
Export Service - Xuất dữ liệu ra JSON và ICS
"""
import json
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox
import icalendar
import uuid


class ExportService:
    """Dịch vụ xuất dữ liệu"""
    
    def __init__(self, database):
        self.db = database
    
    def export_to_json(self):
        """Xuất tất cả sự kiện ra file JSON"""
        events = self.db.get_all_events()
        if not events:
            messagebox.showinfo("Rỗng", "Không có sự kiện nào để xuất.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Lưu file JSON"
        )
        
        if not file_path:
            return

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(events, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Thành công", f"Đã xuất {len(events)} sự kiện ra {file_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo file JSON: {e}")
    
    def export_to_ics(self):
        """Xuất tất cả sự kiện ra file .ics"""
        events = self.db.get_all_events()
        if not events:
            messagebox.showinfo("Rỗng", "Không có sự kiện nào để xuất.")
            return

        try:
            cal = icalendar.Calendar()

            for event_data in events:
                event = icalendar.Event()
                event.add('summary', event_data['event'])
                
                start_dt = datetime.fromisoformat(event_data['start_time'])
                event.add('dtstart', start_dt)
                
                if event_data['end_time']:
                    end_dt = datetime.fromisoformat(event_data['end_time'])
                    event.add('dtend', end_dt)
                
                if event_data['location']:
                    event.add('location', event_data['location'])
                
                event.add('uid', str(uuid.uuid4()))
                
                # Thêm alarm nếu có reminder
                if event_data['reminder_minutes'] and event_data['reminder_minutes'] > 0:
                    alarm = icalendar.Alarm()
                    alarm.add("action", "DISPLAY")
                    alarm.add("description", f"Nhắc nhở: {event_data['event']}")
                    trigger = timedelta(minutes=-int(event_data['reminder_minutes']))
                    alarm.add("trigger", trigger)
                    event.add_component(alarm)

                cal.add_component(event)

            file_path = filedialog.asksaveasfilename(
                defaultextension=".ics",
                filetypes=[("iCalendar files", "*.ics"), ("All files", "*.*")],
                title="Lưu file .ics"
            )
            
            if not file_path:
                return

            with open(file_path, 'wb') as f:
                f.write(cal.to_ical())
            
            messagebox.showinfo("Thành công", f"Đã xuất {len(events)} sự kiện ra {file_path}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo file .ics: {e}")
