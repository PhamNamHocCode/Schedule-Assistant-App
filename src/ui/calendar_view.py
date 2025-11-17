"""
Calendar View - Hiển thị lịch dạng lưới
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta


class CalendarView:
    """Hiển thị lịch theo ngày/tuần/tháng"""
    def __init__(self, root, database):
        self.root = root
        self.db = database
        self.current_date = datetime.now()
        self.view_mode = "month"
    
    def show(self):
        """Mở cửa sổ lịch"""
        window = tk.Toplevel(self.root)
        window.title("Lịch - Xem theo Ngày/Tuần/Tháng")
        window.geometry("1000x700")
        
        # Control frame
        control = ttk.Frame(window, padding="10")
        control.pack(fill="x")
        
        ttk.Button(control, text="<- Trước", command=lambda: self._navigate(-1, window)).pack(side="left", padx=5)
        ttk.Button(control, text="Hôm nay", command=lambda: self._go_today(window)).pack(side="left", padx=5)
        ttk.Button(control, text="Sau ->", command=lambda: self._navigate(1, window)).pack(side="left", padx=5)
        
        self.title_label = ttk.Label(control, text="", font=("Arial", 14, "bold"))
        self.title_label.pack(side="left", padx=20)
        
        mode_var = tk.StringVar(value="month")
        ttk.Radiobutton(control, text="Ngày", variable=mode_var, value="day", 
                       command=lambda: self._change_mode("day", window)).pack(side="right", padx=5)
        ttk.Radiobutton(control, text="Tuần", variable=mode_var, value="week", 
                       command=lambda: self._change_mode("week", window)).pack(side="right", padx=5)
        ttk.Radiobutton(control, text="Tháng", variable=mode_var, value="month", 
                       command=lambda: self._change_mode("month", window)).pack(side="right", padx=5)
        
        # Content frame
        self.content_frame = ttk.Frame(window, padding="10")
        self.content_frame.pack(fill="both", expand=True)
        
        self._render(window)
    
    def _navigate(self, direction, window):
        """Di chuyển lịch"""
        if self.view_mode == "day":
            self.current_date += timedelta(days=direction)
        elif self.view_mode == "week":
            self.current_date += timedelta(weeks=direction)
        else:
            month = self.current_date.month + direction
            year = self.current_date.year
            if month > 12:
                month = 1
                year += 1
            elif month < 1:
                month = 12
                year -= 1
            self.current_date = self.current_date.replace(year=year, month=month, day=1)
        self._render(window)
    
    def _go_today(self, window):
        """Về hôm nay"""
        self.current_date = datetime.now()
        self._render(window)
    
    def _change_mode(self, mode, window):
        """Đổi chế độ xem"""
        self.view_mode = mode
        self._render(window)
    
    def _render(self, window):
        """Render lịch"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if self.view_mode == "day":
            self._render_day()
        elif self.view_mode == "week":
            self._render_week()
        else:
            self._render_month()
    
    def _render_day(self):
        """Hiển thị theo ngày"""
        self.title_label.config(text=self.current_date.strftime("%A, %d/%m/%Y"))
        
        start = self.current_date.replace(hour=0, minute=0, second=0)
        end = start + timedelta(days=1)
        events = self.db.get_events_for_range(start.isoformat(), end.isoformat())
        
        canvas = tk.Canvas(self.content_frame, bg="white")
        scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=canvas.yview)
        frame = ttk.Frame(canvas)
        
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for hour in range(24):
            h_frame = ttk.Frame(frame, relief="solid", borderwidth=1)
            h_frame.pack(fill="x", pady=1)
            
            ttk.Label(h_frame, text=f"{hour:02d}:00", width=8).pack(side="left", padx=5)
            
            event_frame = ttk.Frame(h_frame)
            event_frame.pack(side="left", fill="x", expand=True, padx=5)
            
            hour_events = [e for e in events if datetime.fromisoformat(e['start_time']).hour == hour]
            for event in hour_events:
                dt = datetime.fromisoformat(event['start_time'])
                tk.Label(event_frame, text=f"🔷 {event['event']} ({dt.strftime('%H:%M')})",
                        bg="#e3f2fd", fg="#1976d2", anchor="w", padx=5, pady=3).pack(fill="x", pady=1)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _render_week(self):
        """Hiển thị theo tuần"""
        start = self.current_date - timedelta(days=self.current_date.weekday())
        end = start + timedelta(days=7)
        
        self.title_label.config(text=f"Tuần {start.strftime('%d/%m')} - {end.strftime('%d/%m/%Y')}")
        
        days = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ Nhật"]
        
        for col, day_name in enumerate(days):
            day_date = start + timedelta(days=col)
            
            header = ttk.Label(self.content_frame, text=f"{day_name}\n{day_date.strftime('%d/%m')}", 
                              font=("Arial", 10, "bold"), anchor="center", relief="solid", borderwidth=1)
            header.grid(row=0, column=col, sticky="ew", padx=1, pady=1)
            
            day_start = day_date.replace(hour=0, minute=0, second=0)
            day_end = day_start + timedelta(days=1)
            events = self.db.get_events_for_range(day_start.isoformat(), day_end.isoformat())
            
            frame = tk.Frame(self.content_frame, bg="white", relief="solid", borderwidth=1)
            frame.grid(row=1, column=col, sticky="nsew", padx=1, pady=1)
            
            for event in events:
                dt = datetime.fromisoformat(event['start_time'])
                tk.Label(frame, text=f"{dt.strftime('%H:%M')}\n{event['event']}", 
                        bg="#fff3e0", fg="#e65100", anchor="w", padx=3, pady=2, 
                        wraplength=100, justify="left").pack(fill="x", pady=1, padx=2)
        
        for col in range(7):
            self.content_frame.columnconfigure(col, weight=1)
        self.content_frame.rowconfigure(1, weight=1)
    
    def _render_month(self):
        """Hiển thị theo tháng"""
        year, month = self.current_date.year, self.current_date.month
        self.title_label.config(text=f"Tháng {month}/{year}")
        
        first_day = datetime(year, month, 1)
        if month == 12:
            last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        
        days = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ Nhật"]
        for col, day in enumerate(days):
            ttk.Label(self.content_frame, text=day, font=("Arial", 10, "bold"), 
                     anchor="center", relief="solid", borderwidth=1).grid(row=0, column=col, sticky="ew", padx=1, pady=1)
        
        current = first_day
        row, col = 1, first_day.weekday()
        
        while current <= last_day:
            start = current.replace(hour=0, minute=0, second=0)
            end = start + timedelta(days=1)
            events = self.db.get_events_for_range(start.isoformat(), end.isoformat())
            
            frame = tk.Frame(self.content_frame, bg="white", relief="solid", borderwidth=1)
            frame.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
            
            is_today = current.date() == datetime.now().date()
            tk.Label(frame, text=str(current.day), 
                    font=("Arial", 12, "bold" if is_today else "normal"),
                    fg="red" if is_today else "black", bg="white", anchor="ne").pack(fill="x", padx=2, pady=1)
            
            for i, event in enumerate(events[:3]):
                tk.Label(frame, text=f"• {event['event'][:15]}", 
                        bg="#e8f5e9", fg="#2e7d32", anchor="w", 
                        font=("Arial", 8), wraplength=80).pack(fill="x", padx=2, pady=1)
            
            if len(events) > 3:
                tk.Label(frame, text=f"+{len(events) - 3} khác", 
                        bg="white", fg="gray", font=("Arial", 7)).pack(fill="x", padx=2)
            
            col += 1
            if col > 6:
                col = 0
                row += 1
            current += timedelta(days=1)
        
        for c in range(7):
            self.content_frame.columnconfigure(c, weight=1)
        for r in range(1, row + 1):
            self.content_frame.rowconfigure(r, weight=1)
