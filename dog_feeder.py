import json
import os
import threading
import time
from datetime import datetime
import customtkinter as ctk
from plyer import notification

DATA_FILE = "feeding_schedule.json"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DogFoodReminderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🐾 PawFeed — Dog Food Reminder")
        self.geometry("420x520")
        self.resizable(False, False)

        self.schedules = self.load_data()
        self.triggered_today = set()

        self.build_ui()
        # Start background clock checker thread
        threading.Thread(target=self.check_schedule_loop, daemon=True).start()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        return [
            {"meal": "Morning Kibble", "time": "08:00", "portion": "1.5 cups", "fed_today": False},
            {"meal": "Evening Dinner", "time": "19:30", "portion": "1.5 cups", "fed_today": False},
        ]

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.schedules, f, indent=2)

    def build_ui(self):
        header = ctk.CTkLabel(self, text="🐾 Daily Feeding Schedule", font=("Segoe UI", 22, "bold"))
        header.pack(pady=(20, 5))

        sub = ctk.CTkLabel(self, text="Pops up automatically on screen at mealtime", text_color="gray")
        sub.pack(pady=(0, 15))

        # Add new meal frame
        add_frame = ctk.CTkFrame(self)
        add_frame.pack(padx=20, pady=5, fill="x")

        self.meal_entry = ctk.CTkEntry(add_frame, placeholder_text="Meal (e.g., Lunch)", width=130)
        self.meal_entry.pack(side="left", padx=5, pady=10)

        self.time_entry = ctk.CTkEntry(add_frame, placeholder_text="HH:MM (24h)", width=95)
        self.time_entry.pack(side="left", padx=5, pady=10)

        self.portion_entry = ctk.CTkEntry(add_frame, placeholder_text="Portion", width=80)
        self.portion_entry.pack(side="left", padx=5, pady=10)

        add_btn = ctk.CTkButton(add_frame, text="+", width=35, command=self.add_meal)
        add_btn.pack(side="left", padx=5)

        # Schedule list container
        self.list_frame = ctk.CTkScrollableFrame(self, width=360, height=270)
        self.list_frame.pack(padx=20, pady=15, fill="both", expand=True)

        # Test popup button so you can preview the alert anytime
        test_btn = ctk.CTkButton(
            self,
            text="🔔 Preview On-Screen Pop-up Now",
            fg_color="#2b7a0b",
            hover_color="#1e5607",
            command=lambda: self.show_popup_alert({"meal": "Test Treat", "portion": "2 biscuits", "time": "Now"}),
        )
        test_btn.pack(pady=(0, 15))

        self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for idx, item in enumerate(self.schedules):
            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=5, padx=5)

            status = "✅" if item.get("fed_today") else "⏰"
            label_text = f"{status} {item['time']} — {item['meal']} ({item['portion']})"
            lbl = ctk.CTkLabel(row, text=label_text, font=("Segoe UI", 13))
            lbl.pack(side="left", padx=10, pady=8)

            del_btn = ctk.CTkButton(
                row, text="✕", width=28, fg_color="#8b1e1e", hover_color="#5c1212",
                command=lambda i=idx: self.delete_meal(i)
            )
            del_btn.pack(side="right", padx=6)

    def add_meal(self):
        meal = self.meal_entry.get().strip()
        meal_time = self.time_entry.get().strip()
        portion = self.portion_entry.get().strip() or "1 cup"
        if meal and len(meal_time) == 5 and ":" in meal_time:
            self.schedules.append({"meal": meal, "time": meal_time, "portion": portion, "fed_today": False})
            self.save_data()
            self.refresh_list()
            self.meal_entry.delete(0, "end")
            self.time_entry.delete(0, "end")
            self.portion_entry.delete(0, "end")

    def delete_meal(self, idx):
        self.schedules.pop(idx)
        self.save_data()
        self.refresh_list()

    def check_schedule_loop(self):
        while True:
            now_str = datetime.now().strftime("%H:%M")
            today_key = datetime.now().strftime("%Y-%m-%d")

            for item in self.schedules:
                unique_id = f"{today_key}_{item['meal']}_{item['time']}"
                if item["time"] == now_str and unique_id not in self.triggered_today:
                    self.triggered_today.add(unique_id)
                    self.after(0, lambda m=item: self.show_popup_alert(m))

            time.sleep(15)

    def show_popup_alert(self, meal_item):
        # 1. Windows Native Notification
        try:
            notification.notify(
                title="🐾 Dog Feeding Time!",
                message=f"Time for {meal_item['meal']} ({meal_item['portion']})",
                timeout=10,
            )
        except Exception:
            pass

        # 2. Always-on-top Desktop Pop-up Card
        popup = ctk.CTkToplevel(self)
        popup.title("🐾 Feeding Time!")
        popup.geometry("360x220")
        popup.attributes("-topmost", True)  # Forces popup above all open windows!
        popup.lift()
        popup.focus_force()

        ctk.CTkLabel(popup, text="🐶 Time to Feed Your Dog!", font=("Segoe UI", 20, "bold")).pack(pady=(20, 8))
        ctk.CTkLabel(
            popup,
            text=f"Meal: {meal_item['meal']}\nPortion: {meal_item['portion']}",
            font=("Segoe UI", 15),
        ).pack(pady=8)

        def mark_fed():
            for s in self.schedules:
                if s["meal"] == meal_item["meal"] and s["time"] == meal_item["time"]:
                    s["fed_today"] = True
            self.save_data()
            self.refresh_list()
            popup.destroy()

        ctk.CTkButton(popup, text="✅ Mark as Fed", fg_color="#2b7a0b", command=mark_fed).pack(pady=15)


if __name__ == "__main__":
    app = DogFoodReminderApp()
    app.mainloop()

    def check_schedule_loop(self):
        last_date = datetime.now().strftime("%Y-%m-%d")

        while True:
            now = datetime.now()
            today_key = now.strftime("%Y-%m-%d")
            now_str = now.strftime("%H:%M")

            # Automatically reset checkmarks at midnight for the new day
            if today_key != last_date:
                for item in self.schedules:
                    item["fed_today"] = False
                self.save_data()
                self.after(0, self.refresh_list)
                last_date = today_key

            for item in self.schedules:
                unique_id = f"{today_key}_{item['meal']}_{item['time']}"
                if item["time"] == now_str and unique_id not in self.triggered_today:
                    self.triggered_today.add(unique_id)
                    self.after(0, lambda m=item: self.show_popup_alert(m))

            time.sleep(15)
