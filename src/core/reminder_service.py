"""
Reminder Service - Nhắc nhở chạy nền
"""
import threading
import time
from datetime import datetime
from tkinter import messagebox


class ReminderService:
    """Dịch vụ nhắc nhở chạy trên thread riêng"""
    
    def __init__(self, root, database):
        self.root = root
        self.db = database
        self.reminder_thread = None
        
    def start(self):
        """Khởi tạo luồng chạy nền kiểm tra nhắc nhở"""
        self.reminder_thread = threading.Thread(target=self._check_loop, daemon=True)
        self.reminder_thread.start()
        
    def _check_loop(self):
        """Vòng lặp kiểm tra sự kiện cần nhắc nhở"""
        print("[Reminder] Thread đã khởi động - kiểm tra mỗi 60s")
        check_count = 0
        
        while True:
            try:
                check_count += 1
                now = datetime.now()
                now_iso = now.isoformat()
                
                # Gọi hàm get_events_to_notify từ database
                events_to_notify = self.db.get_events_to_notify(now_iso)
                
                # 60s một lần
                if check_count % 6 == 1:
                    print(f"[Reminder] Lần check #{check_count} lúc {now.strftime('%H:%M:%S')} - "
                          f"Tìm thấy {len(events_to_notify)} sự kiện cần nhắc")

                if events_to_notify:
                    print(f"[Reminder] Phát hiện {len(events_to_notify)} sự kiện cần nhắc!")
                    
                for event in events_to_notify:
                    start_dt = datetime.fromisoformat(event['start_time'])
                    time_str = start_dt.strftime('%H:%M %d/%m/%Y')
                    
                    print(f"[Reminder] Nhắc nhở: {event['event']} (ID: {event['id']})")
                    
                    self.root.after(0, self._show_notification, event, time_str)
                    
                    # Đánh dấu là đã thông báo
                    self.db.set_event_notified(event['id'])

            except Exception as e:
                print(f"[Reminder Error] {e}")
                import traceback
                traceback.print_exc()

            time.sleep(60)
    
    def _show_notification(self, event, time_str):
        """Hiển thị thông báo nhắc nhở"""
        # Phát âm thanh nhắc nhở
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except:
            pass
        
        messagebox.showinfo(
            "Nhắc nhở Sự kiện!", 
            f"Sự kiện sắp diễn ra:\n\n"
            f"Tên: {event['event']}\n"
            f"Lúc: {time_str}\n"
            f"Tại: {event.get('location', 'N/A')}"
        )
