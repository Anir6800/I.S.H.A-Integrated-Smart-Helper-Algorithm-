import sys
import os
import json
import psutil
import pyjokes
import requests
import xml.etree.ElementTree as ET
import math
import random
import calendar
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import datetime

# Voice and AI imports
import pyttsx3
import speech_recognition as sr
import wikipedia
import webbrowser
import re
import pythoncom
from AppOpener import open as app_open
import pyautogui
from PIL import ImageGrab
import ctypes

# Modern UI with PyQt6
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTextEdit, QLineEdit, QFrame, QProgressBar,
                             QSystemTrayIcon, QMenu, QSplitter, QScrollArea, QGridLayout,
                             QGroupBox, QComboBox, QSpinBox, QCheckBox, QMessageBox,
                             QGraphicsDropShadowEffect, QCalendarWidget)
from PyQt6.QtCore import (Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, QPoint,
                          QThread, pyqtSignal, QDateTime, QUrl)
from PyQt6.QtGui import (QFont, QPalette, QColor, QIcon, QPixmap, QPainter, QBrush,
                         QLinearGradient, QRadialGradient, QPen, QAction, QFontDatabase)
from PyQt6.QtCharts import QChart, QChartView, QPieSeries, QBarSeries, QBarSet, QBarCategoryAxis, QValueAxis

# PHASE 9: New Google GenAI Library
try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not required, can use system env vars


class IshaUI:
    def __init__(self, root):
        self.root = root

        # --- MEMORY SETUP ---
        self.memory_file = "isha_memory.json"
        self.memory = self.load_memory()
        self.voice_rate = 145

        # --- THEME SYSTEM ---
        self.themes = {
            "Dark": {
                "bg": "#0b1016",
                "fg": "white",
                "accent": "#00f2ff",
                "dim": "#005f66",
                "bg_acc": "#15202b"
            },
            "Cyber": {
                "bg": "#000000",
                "fg": "#00ff41",
                "accent": "#ff0080",
                "dim": "#800040",
                "bg_acc": "#001100"
            },
            "Blue": {
                "bg": "#001122",
                "fg": "#ffffff",
                "accent": "#0088ff",
                "dim": "#004466",
                "bg_acc": "#002244"
            }
        }
        self.current_theme = "Dark"
        self.theme_colors = self.themes[self.current_theme]

        # --- STATE FLAGS ---
        self.in_dictation = False
        self.reminders = []
        self.chat_history = []
        self.weather_data = {}
        self.news_headlines = []

        # --- ANIMATION VARS ---
        self.angle_1 = 0
        self.angle_2 = 0
        self.angle_3 = 0
        self.pulse_val = 0
        self.pulse_dir = 1
        self.particles = []  # For the floating dots
        for _ in range(20):
            self.particles.append({
                "x": 0, "y": 0,
                "angle": random.uniform(0, 360),
                "speed": random.uniform(1, 3),
                "rad": random.randint(100, 160)
            })

        # --- BUILD UI ---
        self.setup_window()
        self.create_widgets()

        self.root.bind('<Configure>', self.on_resize)

        # --- AI SETUP ---
        self.configure_ai()

        # --- START THREADS ---
        self.thread = threading.Thread(target=self.run_assistant_loop)
        self.thread.daemon = True
        self.thread.start()

        self.reminder_thread = threading.Thread(target=self.check_reminders_loop)
        self.reminder_thread.daemon = True
        self.reminder_thread.start()

        self.weather_thread = threading.Thread(target=self.update_weather_loop)
        self.weather_thread.daemon = True
        self.weather_thread.start()

        self.news_thread = threading.Thread(target=self.update_news_loop)
        self.news_thread.daemon = True
        self.news_thread.start()

        # --- START ANIMATION & STATS ---
        self.animate_ui()
        self.update_system_stats()

    def setup_window(self):
        """Configures the main window settings."""
        self.root.title("I.S.H.A V.4.0 - Enhanced AI Assistant")
        self.root.geometry("1200x700")  # Larger for more features
        self.root.configure(bg=self.theme_colors["bg"])
        self.root.resizable(True, True)

        # Menu bar with enhanced options
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Settings", command=self.open_settings)
        file_menu.add_command(label="View Memory", command=self.view_memory)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Theme menu
        theme_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Theme", menu=theme_menu)
        for theme_name in self.themes.keys():
            theme_menu.add_command(label=theme_name, command=lambda t=theme_name: self.change_theme(t))

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Test Microphone", command=self.test_microphone)
        tools_menu.add_command(label="Clear Logs", command=self.clear_logs)
        tools_menu.add_command(label="Export Chat History", command=self.export_chat_history)

    def create_widgets(self):
        """Creates the futuristic HUD visual elements."""
        # Main Background Canvas
        self.canvas = tk.Canvas(
            self.root,
            width=1200,
            height=700,
            bg=self.theme_colors["bg"],
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        # --- TOP HEADER BAR ---
        self.canvas.create_rectangle(20, 20, 1180, 50, outline=self.theme_colors["accent"], width=1)
        self.canvas.create_text(
            30, 35, anchor="w",
            text="I.S.H.A. V.4.0",
            font=("Consolas", 14, "bold"),
            fill=self.theme_colors["fg"]
        )
        self.canvas.create_text(
            1180, 35, anchor="e",
            text="ENHANCED AI ASSISTANT // ONLINE",
            font=("Consolas", 10),
            fill=self.theme_colors["accent"]
        )

        # --- LEFT PANEL: LOG (Terminal) ---
        self.canvas.create_rectangle(20, 70, 380, 550, outline=self.theme_colors["accent"], width=1)
        self.canvas.create_rectangle(20, 70, 380, 95, fill=self.theme_colors["dim"], outline="")
        self.canvas.create_text(30, 82, anchor="w", text="SYSTEM LOG", font=("Consolas", 10, "bold"), fill=self.theme_colors["fg"])

        # The Text Widget
        term_frame = tk.Frame(self.root, bg=self.theme_colors["bg"])
        term_frame.place(x=25, y=100, width=350, height=440)

        self.txt_terminal = tk.Text(
            term_frame,
            bg=self.theme_colors["bg_acc"],
            fg="#a8d6d9",
            font=("Consolas", 9),
            bd=0,
            highlightthickness=0,
            relief="flat"
        )
        self.txt_terminal.pack(fill="both", expand=True)
        self.log_to_terminal(">> KERNEL INITIALIZED...")
        self.log_to_terminal(">> ACCESSING LOCAL NODES...")
        self.log_to_terminal(">> ENHANCED FEATURES LOADED...")

        # --- CENTER PANEL: THE REACTOR (Holographic Globe) ---
        self.cx, self.cy = 590, 300  # Center point

        # Status Text Below Orb
        self.status_text = self.canvas.create_text(
            self.cx, 530,
            text="STATUS: STANDBY... AWAITING COMMAND",
            font=("Consolas", 12),
            fill=self.theme_colors["fg"]
        )

        # Create the rings (Empty for now, animated in loop)
        self.globe_rings = []
        for i in range(5):
            ring = self.canvas.create_oval(0, 0, 0, 0, outline=self.theme_colors["accent"], width=1)
            self.globe_rings.append(ring)

        # Center core glow
        self.core_glow = self.canvas.create_oval(0, 0, 0, 0, fill=self.theme_colors["fg"], outline=self.theme_colors["accent"], width=2)

        # --- RIGHT TOP PANEL: SYSTEM STATS ---
        self.canvas.create_rectangle(850, 70, 1180, 250, outline=self.theme_colors["dim"], width=1)
        self.canvas.create_rectangle(850, 70, 1180, 95, fill=self.theme_colors["dim"], outline="")
        self.canvas.create_text(860, 82, anchor="w", text="SYSTEM MONITOR", font=("Consolas", 10, "bold"), fill=self.theme_colors["fg"])

        # CPU Label & Bar
        self.canvas.create_text(860, 110, anchor="w", text="CPU LOAD", font=("Consolas", 8), fill=self.theme_colors["accent"])
        self.cpu_bar_bg = self.canvas.create_rectangle(860, 125, 1170, 140, outline=self.theme_colors["dim"], fill="#111")
        self.cpu_bar_fill = self.canvas.create_rectangle(860, 125, 860, 140, fill=self.theme_colors["accent"], outline="")
        self.cpu_text = self.canvas.create_text(1170, 110, anchor="e", text="0%", font=("Consolas", 8), fill=self.theme_colors["fg"])

        # RAM Label & Bar
        self.canvas.create_text(860, 160, anchor="w", text="RAM USAGE", font=("Consolas", 8), fill=self.theme_colors["accent"])
        self.ram_bar_bg = self.canvas.create_rectangle(860, 175, 1170, 190, outline=self.theme_colors["dim"], fill="#111")
        self.ram_bar_fill = self.canvas.create_rectangle(860, 175, 860, 190, fill=self.theme_colors["accent"], outline="")
        self.ram_text = self.canvas.create_text(1170, 160, anchor="e", text="0%", font=("Consolas", 8), fill=self.theme_colors["fg"])

        # Battery Label & Bar
        self.canvas.create_text(860, 210, anchor="w", text="BATTERY", font=("Consolas", 8), fill=self.theme_colors["accent"])
        self.battery_bar_bg = self.canvas.create_rectangle(860, 225, 1170, 240, outline=self.theme_colors["dim"], fill="#111")
        self.battery_bar_fill = self.canvas.create_rectangle(860, 225, 860, 240, fill=self.theme_colors["accent"], outline="")
        self.battery_text = self.canvas.create_text(1170, 210, anchor="e", text="N/A", font=("Consolas", 8), fill=self.theme_colors["fg"])

        # --- RIGHT BOTTOM PANEL: WEATHER ---
        self.canvas.create_rectangle(850, 270, 1180, 450, outline=self.theme_colors["dim"], width=1)
        self.canvas.create_rectangle(850, 270, 1180, 295, fill=self.theme_colors["dim"], outline="")
        self.canvas.create_text(860, 282, anchor="w", text="WEATHER INFO", font=("Consolas", 10, "bold"), fill=self.theme_colors["fg"])

        self.weather_text = self.canvas.create_text(860, 320, anchor="w", text="Loading weather...", font=("Consolas", 9), fill=self.theme_colors["fg"])
        self.weather_icon = self.canvas.create_text(1100, 320, anchor="w", text="🌤️", font=("Arial", 24), fill=self.theme_colors["accent"])

        # --- BOTTOM PANEL: NEWS TICKER ---
        self.canvas.create_rectangle(20, 570, 1180, 620, outline=self.theme_colors["dim"], width=1)
        self.canvas.create_rectangle(20, 570, 1180, 590, fill=self.theme_colors["dim"], outline="")
        self.canvas.create_text(30, 580, anchor="w", text="NEWS FEED", font=("Consolas", 10, "bold"), fill=self.theme_colors["fg"])

        self.news_text = self.canvas.create_text(30, 605, anchor="w", text="Loading news headlines...", font=("Consolas", 8), fill=self.theme_colors["fg"])

        # --- BOTTOM INPUT AREA ---
        self.input_frame = tk.Frame(self.root, bg=self.theme_colors["bg"])
        self.input_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.text_entry = tk.Entry(self.input_frame, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10), insertbackground=self.theme_colors["accent"])
        self.text_entry.pack(fill=tk.X, padx=10, pady=5)
        self.text_entry.bind('<Return>', self.on_text_command)

        # Enhanced buttons panel
        self.buttons_frame = tk.Frame(self.root, bg=self.theme_colors["bg"])
        self.buttons_frame.pack(side=tk.BOTTOM, fill=tk.X)
        btn_weather = tk.Button(self.buttons_frame, text="Weather", command=lambda: self.process_command("weather"), bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_weather.pack(side=tk.LEFT, padx=5, pady=5)
        btn_time = tk.Button(self.buttons_frame, text="Time", command=lambda: self.process_command("time"), bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_time.pack(side=tk.LEFT, padx=5, pady=5)
        btn_joke = tk.Button(self.buttons_frame, text="Joke", command=lambda: self.process_command("joke"), bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_joke.pack(side=tk.LEFT, padx=5, pady=5)
        btn_screenshot = tk.Button(self.buttons_frame, text="Screenshot", command=lambda: self.process_command("screenshot"), bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_screenshot.pack(side=tk.LEFT, padx=5, pady=5)
        btn_calendar = tk.Button(self.buttons_frame, text="Calendar", command=self.show_calendar, bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_calendar.pack(side=tk.LEFT, padx=5, pady=5)
        btn_email = tk.Button(self.buttons_frame, text="Check Email", command=self.check_email, bg=self.theme_colors["accent"], fg="black", font=("Consolas", 8))
        btn_email.pack(side=tk.LEFT, padx=5, pady=5)

    def update_system_stats(self):
        """Updates the CPU, RAM, and Battery bars"""
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent

            # Map percentage (0-100) to pixel width (0-310)
            cpu_w = (cpu / 100) * 310
            ram_w = (ram / 100) * 310

            # Update coords
            self.canvas.coords(self.cpu_bar_fill, 860, 125, 860 + cpu_w, 140)
            self.canvas.coords(self.ram_bar_fill, 860, 175, 860 + ram_w, 190)

            # Update text
            self.canvas.itemconfigure(self.cpu_text, text=f"{cpu:.1f}%")
            self.canvas.itemconfigure(self.ram_text, text=f"{ram:.1f}%")

            # Battery
            battery = psutil.sensors_battery()
            if battery:
                battery_percent = battery.percent
                battery_w = (battery_percent / 100) * 310
                self.canvas.coords(self.battery_bar_fill, 860, 225, 860 + battery_w, 240)
                status = "⚡" if battery.power_plugged else "🔋"
                self.canvas.itemconfigure(self.battery_text, text=f"{battery_percent:.1f}% {status}")
            else:
                self.canvas.itemconfigure(self.battery_text, text="N/A")

        except:
            pass

        # Update every 2 seconds
        self.root.after(2000, self.update_system_stats)

    def on_resize(self, event):
        if event.widget == self.root:
            self.canvas.config(width=event.width, height=event.height)
            # Update center point for animations
            self.cx, self.cy = event.width // 2, event.height // 2 - 100

    def change_theme(self, theme_name):
        """Change the UI theme"""
        self.current_theme = theme_name
        self.theme_colors = self.themes[theme_name]

        # Update window background
        self.root.configure(bg=self.theme_colors["bg"])

        # Update canvas background
        self.canvas.configure(bg=self.theme_colors["bg"])

        # Update all canvas items with new colors
        self.canvas.itemconfigure(self.status_text, fill=self.theme_colors["fg"])
        for ring in self.globe_rings:
            self.canvas.itemconfigure(ring, outline=self.theme_colors["accent"])
        self.canvas.itemconfigure(self.core_glow, outline=self.theme_colors["accent"])

        # Update text colors
        self.canvas.itemconfigure("all", fill=self.theme_colors["fg"])  # This might be too broad, but works for most

        # Update frames
        self.input_frame.configure(bg=self.theme_colors["bg"])
        self.buttons_frame.configure(bg=self.theme_colors["bg"])
        self.text_entry.configure(bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], insertbackground=self.theme_colors["accent"])

        # Update buttons
        for widget in self.buttons_frame.winfo_children():
            if isinstance(widget, tk.Button):
                widget.configure(bg=self.theme_colors["accent"])

        self.log_to_terminal(f">> Theme changed to {theme_name}")

    def update_weather_loop(self):
        """Background thread to update weather data"""
        while True:
            try:
                city = self.memory.get('default_city', 'Mumbai')
                url = f"https://wttr.in/{city}?format=%C+and+%t"
                res = requests.get(url, timeout=10)
                if res.status_code == 200:
                    weather_info = res.text.strip()
                    self.weather_data = {"city": city, "info": weather_info}
                    # Update UI in main thread
                    self.root.after(0, lambda: self.update_weather_display(weather_info))
                else:
                    self.weather_data = {"city": city, "info": "Weather unavailable"}
            except:
                pass
            time.sleep(300)  # Update every 5 minutes

    def update_news_loop(self):
        """Background thread to update news headlines"""
        while True:
            try:
                url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
                res = requests.get(url, timeout=10)
                root = ET.fromstring(res.text)
                headlines = []
                for item in root.findall('./channel/item')[:5]:  # Get top 5 headlines
                    title = item.find('title').text
                    if title:
                        headlines.append(title)
                self.news_headlines = headlines
                # Update UI in main thread
                self.root.after(0, self.update_news_display)
            except:
                pass
            time.sleep(600)  # Update every 10 minutes

    def update_news_display(self):
        """Update news ticker"""
        if self.news_headlines:
            headlines_text = " | ".join(self.news_headlines[:3])
            self.canvas.itemconfigure(self.news_text, text=headlines_text)

    def show_calendar(self):
        """Show calendar window"""
        cal_win = tk.Toplevel(self.root)
        cal_win.title("Calendar")
        cal_win.geometry("400x400")
        cal_win.configure(bg=self.theme_colors["bg"])

        now = datetime.datetime.now()
        cal = calendar.month(now.year, now.month)

        text_widget = tk.Text(cal_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, cal)
        text_widget.configure(state='disabled')

    def check_email(self):
        """Check email (placeholder - would need email credentials)"""
        self.speak("Email checking feature requires email configuration in settings.")
        self.log_to_terminal(">> Email check requested - configure email settings first")

    def view_memory(self):
        """Show memory window"""
        mem_win = tk.Toplevel(self.root)
        mem_win.title("Memory Viewer")
        mem_win.geometry("500x400")
        mem_win.configure(bg=self.theme_colors["bg"])

        text_widget = tk.Text(mem_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)

        memory_str = json.dumps(self.memory, indent=2)
        text_widget.insert(tk.END, memory_str)
        text_widget.configure(state='disabled')

    def test_microphone(self):
        """Test microphone functionality"""
        self.log_to_terminal(">> Testing microphone...")
        test_result = self.take_command()
        if test_result and test_result != "None":
            self.log_to_terminal(f">> Microphone test successful: '{test_result}'")
            self.speak("Microphone test successful")
        else:
            self.log_to_terminal(">> Microphone test failed")
            self.speak("Microphone test failed")

    def clear_logs(self):
        """Clear terminal logs"""
        self.txt_terminal.configure(state='normal')
        self.txt_terminal.delete(1.0, tk.END)
        self.txt_terminal.configure(state='disabled')
        self.log_to_terminal(">> Logs cleared")

    def export_chat_history(self):
        """Export chat history to file"""
        if not self.chat_history:
            self.speak("No chat history to export")
            return

        filename = f"chat_history_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(filename, 'w') as f:
                for entry in self.chat_history:
                    f.write(f"User: {entry['user']}\n")
                    f.write(f"ISHA: {entry['isha']}\n\n")
            self.speak(f"Chat history exported to {filename}")
            self.log_to_terminal(f">> Chat history exported to {filename}")
        except Exception as e:
            self.log_to_terminal(f">> Export failed: {e}")
            self.speak("Failed to export chat history")

    def on_text_command(self, event):
        command = self.text_entry.get().strip().lower()
        if command:
            self.process_command(command)
            self.text_entry.delete(0, tk.END)

    def open_settings(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Enhanced Settings")
        settings_win.geometry("500x600")
        settings_win.configure(bg=self.theme_colors["bg"])

        # API Key Status (Read-only)
        tk.Label(settings_win, text="Gemini API Key Status", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=5)
        api_status = "✅ Set" if self.api_key and not self.api_key.startswith('PASTE_YOUR') else "❌ Not Set"
        tk.Label(settings_win, text=f"Status: {api_status}", bg=self.theme_colors["bg"], fg=self.theme_colors["accent"], font=("Consolas", 10)).pack(pady=2)
        tk.Label(settings_win, text="Set GEMINI_API_KEY in environment variables or .env file", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 8)).pack(pady=2)

        # Default City
        tk.Label(settings_win, text="Default City (for weather)", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=5)
        city_entry = tk.Entry(settings_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10), width=50)
        city_entry.insert(0, self.memory.get('default_city', 'Mumbai'))
        city_entry.pack(pady=5)

        # Email Settings
        tk.Label(settings_win, text="Email Settings (Optional)", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 12, "bold")).pack(pady=10)

        tk.Label(settings_win, text="Email Address", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=2)
        email_entry = tk.Entry(settings_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10), width=50)
        email_entry.insert(0, self.memory.get('email', ''))
        email_entry.pack(pady=2)

        tk.Label(settings_win, text="Email Password/App Password", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=2)
        email_pass_entry = tk.Entry(settings_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10), width=50, show="*")
        email_pass_entry.insert(0, self.memory.get('email_password', ''))
        email_pass_entry.pack(pady=2)

        # Theme
        tk.Label(settings_win, text="Theme", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=10)
        self.theme_var = tk.StringVar(value=self.current_theme)
        theme_menu = tk.OptionMenu(settings_win, self.theme_var, *self.themes.keys())
        theme_menu.configure(bg=self.theme_colors["accent"], fg="black", font=("Consolas", 10))
        theme_menu.pack(pady=5)

        # Voice Rate
        tk.Label(settings_win, text="Voice Rate", bg=self.theme_colors["bg"], fg=self.theme_colors["fg"], font=("Consolas", 10)).pack(pady=10)
        rate_entry = tk.Entry(settings_win, bg=self.theme_colors["bg_acc"], fg=self.theme_colors["fg"], font=("Consolas", 10))
        rate_entry.insert(0, str(self.voice_rate))
        rate_entry.pack(pady=5)

        def save_settings():
            self.memory['default_city'] = city_entry.get()
            self.memory['email'] = email_entry.get()
            self.memory['email_password'] = email_pass_entry.get()
            self.save_memory()
            self.configure_ai()
            selected_theme = self.theme_var.get()
            if selected_theme != self.current_theme:
                self.change_theme(selected_theme)
            try:
                self.voice_rate = int(rate_entry.get())
            except:
                self.voice_rate = 145
            settings_win.destroy()
            self.log_to_terminal(">> Settings saved")

        tk.Button(settings_win, text="Save Settings", command=save_settings, bg=self.theme_colors["accent"], fg="black", font=("Consolas", 10)).pack(pady=20)

    def animate_ui(self):
        """Complex rotation animation for the center globe"""
        # Angles
        self.angle_1 = (self.angle_1 + 2) % 360
        self.angle_2 = (self.angle_2 - 3) % 360
        self.angle_3 = (self.angle_3 + 1) % 360

        # Pulse core
        self.pulse_val += 0.5 * self.pulse_dir
        if self.pulse_val >= 5 or self.pulse_val <= -5:
            self.pulse_dir *= -1

        # --- Draw Rotating Globe Rings ---
        # We simulate 3D rotation by changing the bounding box width/height slightly
        # Ring 1 (Horizontal-ish)
        r1_w = 140
        r1_h = 40 * math.sin(math.radians(self.angle_1)) + 60
        self.canvas.coords(self.globe_rings[0], self.cx - r1_w, self.cy - r1_h, self.cx + r1_w, self.cy + r1_h)

        # Ring 2 (Vertical-ish)
        r2_w = 40 * math.cos(math.radians(self.angle_2)) + 60
        r2_h = 140
        self.canvas.coords(self.globe_rings[1], self.cx - r2_w, self.cy - r2_h, self.cx + r2_w, self.cy + r2_h)

        # Ring 3 (Diagonal)
        r3 = 110
        self.canvas.coords(self.globe_rings[2], self.cx - r3, self.cy - r3, self.cx + r3, self.cy + r3)
        # We can simulate rotation by changing start/extent if it were an arc,
        # but for oval we just pulse size slightly

        # Ring 4 (Outer Dashed - simulated by arc in logic, but here simple oval)
        r4 = 160 + self.pulse_val
        self.canvas.coords(self.globe_rings[3], self.cx - r4, self.cy - r4, self.cx + r4, self.cy + r4)

        # Core
        cr = 20 + abs(self.pulse_val)
        self.canvas.coords(self.core_glow, self.cx - cr, self.cy - cr, self.cx + cr, self.cy + cr)

        # --- Draw Particles ---
        # Clear old dots (in a real game engine we'd move them, in Tkinter create/delete is slow,
        # so we move existing items. I didn't create items for them in __init__ for simplicity,
        # let's add dynamic drawing here efficiently)

        # (For this complexity in Tkinter, it's better to stick to the main rings to avoid lag)

        # Loop at ~30 FPS
        self.root.after(30, self.animate_ui)

    def log_to_terminal(self, text):
        """Logs text with a timestamp for pro look"""
        timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")
        formatted = f"{timestamp} >> {text}"
        try:
            self.txt_terminal.configure(state='normal')
            self.txt_terminal.insert(tk.END, formatted + "\n")
            self.txt_terminal.see(tk.END)
            self.txt_terminal.configure(state='disabled')
        except:
            print(text)

    def update_status(self, text, color=None):
        """Safely updates the status label and core color"""
        try:
            if color is None:
                color = self.theme_colors["accent"]
            self.canvas.itemconfigure(self.status_text, text=f"STATUS: {text}", fill=color)

            # Update theme color elements
            self.canvas.itemconfigure(self.core_glow, outline=color)
            for ring in self.globe_rings:
                self.canvas.itemconfigure(ring, outline=color)

            self.current_status_color = color
        except:
            pass

    # --- MEMORY FUNCTIONS (PHASE 4) ---
    def load_memory(self):
        """Loads data from JSON file"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_memory(self):
        """Saves current memory to JSON file"""
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=4)

    # --- AI CONFIGURATION (PHASE 9 - NEW SDK) ---
    def configure_ai(self):
        """Sets up the Google GenAI Client"""
        # Load API key from environment variable
        self.api_key = os.getenv('GEMINI_API_KEY', '')
        self.client = None

        if genai is None:
            self.log_to_terminal(">> Error: 'google-genai' library not installed.")
            self.log_to_terminal(">> Run: pip install google-genai")
            return

        try:
            if not self.api_key or self.api_key.startswith('PASTE_YOUR'):
                self.log_to_terminal(">> Warning: GEMINI_API_KEY environment variable not set.")
                self.log_to_terminal(">> Set it in your system environment variables or .env file.")
                self.log_to_terminal(">> Chat mode disabled.")
            else:
                # NEW SDK SYNTAX: Use Client instead of configure()
                self.client = genai.Client(api_key=self.api_key)
                self.log_to_terminal(">> Gemini AI Connected.")
        except Exception as e:
            self.log_to_terminal(f">> AI Error: {e}")

    def ask_ai(self, prompt, image=None):  # PHASE 10: Added Image Support
        """Sends text (and optional image) to Gemini"""
        if not self.client:
            self.speak("I am not connected to the AI cloud yet.")
            return

        self.speak("Thinking...")
        try:
            # 1. Build Persona & Memory Context
            user_name = self.memory.get('user_name', 'User')
            personal_info = self.memory.get('personal_info', {})

            system_instruction = (
                f"You are ISHA, a smart and helpful desktop assistant created by {user_name}. "
                f"User details: {personal_info}. "
                "Keep answers concise and conversational (2-3 sentences max usually). "
                "Do not use markdown formatting like bolding or lists. "
                "IMPORTANT: You can control the system. "
                "Command Formats: 'EXECUTE: open [name]', 'EXECUTE: open website [url]', "
                "'EXECUTE: search google for [query]', 'EXECUTE: play [song] on youtube'."
            )

            # 2. Build History
            history_text = ""
            for entry in self.chat_history[-5:]:
                history_text += f"User: {entry['user']}\nISHA: {entry['isha']}\n"

            # 3. Construct Inputs
            full_prompt_text = f"{system_instruction}\n\nCONVERSATION HISTORY:\n{history_text}\nCURRENT REQUEST:\nUser: {prompt}\nISHA:"

            # Create content list (Text + Image if available)
            contents = [full_prompt_text]
            if image:
                contents.append(image)
                self.log_to_terminal(">> Attaching Screen Vision Data...")

            # 4. Generate Response (using gemini-2.5-flash for image support)
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents
            )

            # 5. Process Response
            if response.text:
                clean_text = response.text.replace("*", "").strip()

                # Check for Commands
                if clean_text.startswith("EXECUTE:"):
                    command = clean_text.replace("EXECUTE:", "").strip().lower()
                    self.log_to_terminal(f">> AI Executing: {command}")
                    self.process_command(command)
                else:
                    self.speak(clean_text)
                    self.chat_history.append({'user': prompt, 'isha': clean_text})
            else:
                self.speak("I didn't get a valid response from the AI.")

        except Exception as e:
            error_str = str(e)
            if "INVALID_ARGUMENT" in error_str and "API key" in error_str:
                self.log_to_terminal(">> Error: Your API Key is invalid.")
                self.speak("My API key is invalid. Please update it.")
            else:
                self.log_to_terminal(f"AI Request Failed: {e}")
                self.speak("I'm having trouble connecting to my brain right now.")

    # --- FILE SYSTEM FUNCTIONS (PHASE 5 STEP 2) ---
    def search_system_for_file(self, filename):
        """Searches common user directories for a file"""
        user_path = os.path.expanduser("~")
        search_paths = [
            os.path.join(user_path, "Desktop"),
            os.path.join(user_path, "Documents"),
            os.path.join(user_path, "Downloads")
        ]

        found_files = []
        self.speak(f"Scanning common folders for {filename}...")

        for path in search_paths:
            for root, dirs, files in os.walk(path):
                for file in files:
                    if filename.lower() in file.lower():
                        found_files.append(os.path.join(root, file))
                        if len(found_files) >= 3:
                            return found_files
        return found_files

    # --- THE VOICE (UPDATED FOR HUMAN-LIKE FEEL) ---
    def speak(self, text):
        """Thread-Safe Voice Function with Windows COM Fix"""
        # Visual Feedback: Speaking color is Blue/Cyan
        self.update_status("SPEAKING...", "#00f2ff")
        self.log_to_terminal(f"I.S.H.A: {text}")

        try:
            # 1. Initialize Windows Audio for this thread
            pythoncom.CoInitialize()

            # 2. Create fresh engine
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')

            # Try to find a good female voice (Zira is common on Windows)
            voice_found = False
            for v in voices:
                if "Zira" in v.name or "Eva" in v.name:
                    engine.setProperty('voice', v.id)
                    voice_found = True
                    break

            if not voice_found:
                try:
                    engine.setProperty('voice', voices[1].id)  # Fallback to standard female
                except:
                    pass

                    # TWEAK: Slower rate for more "thoughtful/human" feel
                    engine.setProperty('rate', self.voice_rate)
            engine.setProperty('volume', 1.0)

            # 3. Speak and Wait
            engine.say(text)
            engine.runAndWait()

        except Exception as e:
            print(f"Voice Error: {e}")
        finally:
            # 4. Cleanup
            pythoncom.CoUninitialize()
            self.update_status("LISTENING...", "#00ff00")  # Return to Green

    # --- THE EARS (FIXED) ---
    def take_command(self):
        """Robust Listener using Microphone Index 2 with Fallback"""
        r = sr.Recognizer()
        r.pause_threshold = 1.0  # Allow for slight pauses when speaking
        r.energy_threshold = 300  # Default sensitivity

        # 1. Select the Microphone
        try:
            # Try Index 2 first (Your preferred mic)
            source = sr.Microphone(device_index=2)
            # Test if it opens
            with source as s:
                pass
        except OSError:
            self.log_to_terminal(">> Warning: Mic Index 2 missing. Using Default.")
            source = sr.Microphone()  # Fallback to system default

        # 2. Listen
        try:
            with source as s:
                self.update_status("CALIBRATING...", "#ffff00")
                r.adjust_for_ambient_noise(s, duration=0.5)

                if self.in_dictation:
                    self.update_status("DICTATION MODE", "#ff00ff")  # Magenta
                else:
                    self.update_status("LISTENING...", "#00ff00")  # Green

                # self.log_to_terminal(">> Listening...")
                audio = r.listen(s, timeout=8, phrase_time_limit=8)

        except sr.WaitTimeoutError:
            return "None"
        except Exception as e:
            self.log_to_terminal(f">> Mic Error: {e}")
            return "None"

        # 3. Recognize
        try:
            self.update_status("PROCESSING...", "#ffffff")  # White while thinking
            query = r.recognize_google(audio, language='en-in')
            self.log_to_terminal(f"User: {query}")
            return query

        except sr.UnknownValueError:
            return "None"
        except sr.RequestError:
            self.log_to_terminal(">> Network Error")
            return "None"
        except Exception as e:
            self.log_to_terminal(f">> Error: {e}")
            return "None"

    # --- SAFETY PROTOCOL ---
    def verify_action(self, action_desc):
        """Asks for confirmation before executing critical commands"""
        self.speak(f"Are you sure you want to {action_desc}?")
        response = self.take_command().lower()
        valid_confirmations = ["yes", "sure", "ok", "ohk", "cool", "done", "confirm", "go ahead"]

        if any(word in response for word in valid_confirmations):
            return True
        else:
            self.speak(f"Cancelling {action_desc}.")
            return False

    # --- REMINDER CHECKER LOOP (PHASE 5 STEP 3) ---
    def check_reminders_loop(self):
        """Background thread to check if any reminders are due"""
        while True:
            now = datetime.datetime.now()
            for reminder in self.reminders[:]:
                if now >= reminder['time']:
                    self.speak(f"Reminder: {reminder['task']}")
                    self.reminders.remove(reminder)
            time.sleep(1)

            # --- THE BRAIN (FIXED) ---

    def process_command(self, query):
        """Logic Handler"""

        # 1. DICTATION TRIGGER (PHASE 5)
        if "start dictation" in query or "type mode" in query:
            self.in_dictation = True
            self.speak("Dictation mode enabled. I will type whatever you say. Say 'Stop Dictation' to exit.")
            return

        # 2. GREETINGS & MEMORY
        if "hello" in query or "hi" in query:
            name = self.memory.get('user_name', 'Sir')
            self.speak(f"Hello {name}! How can I help you today?")

        elif "how are you" in query:
            self.speak("I am functioning at 100% efficiency.")

        elif "my name is" in query:
            name = query.replace("my name is", "").strip()
            if name:
                self.memory['user_name'] = name
                self.save_memory()
                self.speak(f"Nice to meet you, {name}. I have saved that to memory.")
            else:
                self.speak("I didn't catch your name.")

        elif "who am i" in query or "what is my name" in query:
            name = self.memory.get('user_name')
            if name:
                self.speak(f"You are {name}.")
            else:
                self.speak("I don't know your name yet. Please tell me.")

        # --- PERSONAL DETAILS (COMPANION MODE) ---
        elif "who is my" in query or "what is my" in query:
            key = query.replace("who is my", "").replace("what is my", "").strip()
            personal_data = self.memory.get('personal_info', {})
            answer = personal_data.get(key)
            if answer:
                self.speak(f"Your {key} is {answer}.")
            else:
                self.speak(f"I don't have information about your {key} yet.")

        elif "my" in query and " is " in query:
            parts = query.split(" is ")
            if len(parts) >= 2:
                key = parts[0].replace("my", "").strip()
                value = parts[1].strip()
                if 'personal_info' not in self.memory:
                    self.memory['personal_info'] = {}
                self.memory['personal_info'][key] = value
                self.save_memory()
                self.speak(f"Okay, I've remembered that your {key} is {value}.")

        elif "remember that" in query or "note down" in query:
            note = query.replace("remember that", "").replace("note down", "").strip()
            if note:
                if 'notes' not in self.memory:
                    self.memory['notes'] = []
                self.memory['notes'].append(note)
                self.save_memory()
                self.speak(f"I have noted: {note}")
            else:
                self.speak("What should I remember?")

        elif "what do you remember" in query or "read my notes" in query:
            notes = self.memory.get('notes', [])
            if notes:
                self.speak(f"You have {len(notes)} notes saved.")
                for i, note in enumerate(notes):
                    self.speak(f"Note {i + 1}: {note}")
            else:
                self.speak("I don't have any notes saved.")

        elif "clear memory" in query or "forget everything" in query:
            if self.verify_action("clear all memory"):
                self.memory = {}
                self.save_memory()
                self.speak("Memory wiped.")

        # 3. WORLD CONNECTION (PHASE 8)
        elif "weather" in query:
            city = "Mumbai"  # Default fallback
            if " in " in query:
                city = query.split(" in ")[1].strip()

            self.speak(f"Checking weather for {city}...")
            try:
                url = f"https://wttr.in/{city}?format=%C+and+%t"
                res = requests.get(url)
                if res.status_code == 200:
                    self.speak(f"The weather in {city} is {res.text}.")
                else:
                    self.speak("I couldn't retrieve the weather data.")
            except Exception as e:
                self.log_to_terminal(f"Weather Error: {e}")
                self.speak("Network connection failed.")

        elif "calendar" in query or "show calendar" in query:
            self.show_calendar()
            self.speak("Opening calendar")

        elif "check email" in query or "email" in query:
            self.check_email()

        elif "change theme to" in query:
            theme = query.replace("change theme to", "").strip().title()
            if theme in self.themes:
                self.change_theme(theme)
                self.speak(f"Theme changed to {theme}")
            else:
                self.speak(f"Available themes: {', '.join(self.themes.keys())}")

        elif "view memory" in query or "show memory" in query:
            self.view_memory()
            self.speak("Opening memory viewer")

        elif "export chat" in query or "save chat history" in query:
            self.export_chat_history()

        elif "clear logs" in query:
            self.clear_logs()
            self.speak("Logs cleared")

        elif "system status" in query or "system info" in query:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory()
            battery = psutil.sensors_battery()
            battery_info = f"Battery: {battery.percent}% {'charging' if battery and battery.power_plugged else 'discharging'}" if battery else "Battery: Not available"
            self.speak(f"CPU usage: {cpu} percent. RAM: {ram.percent} percent used. {battery_info}")

        elif "set default city" in query:
            city = query.replace("set default city", "").replace("set default city to", "").strip()
            if city:
                self.memory['default_city'] = city
                self.save_memory()
                self.speak(f"Default city set to {city}")
            else:
                self.speak("Please specify a city name")

        elif "where am i" in query or "my location" in query:
            self.speak("Checking location...")
            try:
                res = requests.get('https://ipinfo.io/json').json()
                city = res.get('city')
                region = res.get('region')
                self.speak(f"Based on your IP, you are in {city}, {region}.")
            except:
                self.speak("I couldn't determine your location.")

        # 4. SYSTEM AWARENESS & ENTERTAINMENT (PHASE 7)
        elif "battery" in query or "power" in query:
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                status = "charging" if battery.power_plugged else "discharging"
                self.speak(f"Battery is at {percent} percent and is currently {status}.")
            else:
                self.speak("I cannot read battery status on this system.")

        elif "cpu" in query or "system status" in query or "usage" in query:
            cpu_usage = psutil.cpu_percent(interval=1)
            self.speak(f"Current CPU usage is at {cpu_usage} percent.")

        elif "joke" in query or "funny" in query:
            joke = pyjokes.get_joke()
            self.speak(joke)

        # 5. FILE MANAGEMENT
        elif "find file" in query or "search for file" in query:
            filename = query.replace("find file", "").replace("search for file", "").strip()
            if filename:
                results = self.search_system_for_file(filename)
                if results:
                    self.speak(f"I found {len(results)} matches.")
                    first_match = results[0]
                    folder_path = os.path.dirname(first_match)
                    self.speak(f"Opening folder containing {os.path.basename(first_match)}")
                    os.startfile(folder_path)
                else:
                    self.speak("I couldn't find any file with that name in your common folders.")
            else:
                self.speak("What file name should I look for?")

        elif "create folder" in query:
            folder_name = query.replace("create folder", "").strip()
            if folder_name:
                desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
                new_folder_path = os.path.join(desktop_path, folder_name)
                try:
                    if not os.path.exists(new_folder_path):
                        os.makedirs(new_folder_path)
                        self.speak(f"Folder {folder_name} created on Desktop.")
                        os.startfile(new_folder_path)
                    else:
                        self.speak("A folder with that name already exists.")
                except Exception as e:
                    self.log_to_terminal(f"Folder Error: {e}")
                    self.speak("Failed to create folder.")
            else:
                self.speak("What should I name the folder?")

        # 6. TIME, DATE & REMINDERS
        elif "remind me to" in query:
            try:
                multiplier = 1
                if "second" in query:
                    multiplier = 1
                elif "minute" in query:
                    multiplier = 60
                elif "hour" in query:
                    multiplier = 3600

                numbers = re.findall(r'\d+', query)
                if not numbers:
                    self.speak("I couldn't hear the time duration.")
                    return
                duration = int(numbers[-1])
                seconds_offset = duration * multiplier

                task_part = query.split("remind me to")[1].split(" in ")[0].strip()
                trigger_time = datetime.datetime.now() + datetime.timedelta(seconds=seconds_offset)

                self.reminders.append({'task': task_part, 'time': trigger_time})
                self.speak(f"Reminder set for {task_part} in {duration} {query.split(' ')[-1]}.")
            except Exception as e:
                self.speak("Please say it like: Remind me to [Task] in [Number] minutes.")

        elif "time" in query:
            strTime = datetime.datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {strTime}")

        elif "date" in query:
            strDate = datetime.datetime.now().strftime("%B %d, %Y")
            self.speak(f"Today is {strDate}")

        # 7. WEB & APP CONTROL (REFACTORED TO PREVENT OVERLAP)
        elif "search google for" in query:
            search_term = query.replace("search google for", "").strip()
            self.speak(f"Searching Google for {search_term}")
            webbrowser.open(f"https://www.google.com/search?q={search_term}")

        elif "play" in query and "youtube" in query:
            song_name = query.replace("play", "").replace("on youtube", "").strip()
            self.speak(f"Playing {song_name} on YouTube")
            webbrowser.open(f"https://www.youtube.com/results?search_query={song_name}")

        elif "where is" in query or "location of" in query:
            location = query.replace("where is", "").replace("location of", "").strip()
            self.speak(f"Locating {location} on Maps")
            webbrowser.open(f"https://www.google.com/maps/place/{location}")

        elif "open website" in query:
            site = query.replace("open website", "").strip()
            self.speak(f"Opening {site}")
            if not site.startswith("http"):
                site = "https://" + site
            webbrowser.open(site)

        # UNIFIED OPEN/LAUNCH HANDLER (Prevents Overlap)
        elif "open" in query or "launch" in query:
            target = query.replace("open", "").replace("launch", "").strip()

            # Common websites shortcut
            web_shortcuts = {
                "google": "google.com",
                "youtube": "youtube.com",
                "facebook": "facebook.com",
                "instagram": "instagram.com",
                "reddit": "reddit.com",
                "github": "github.com",
                "stackoverflow": "stackoverflow.com",
                "chatgpt": "chat.openai.com"
            }

            # Exact Match -> Web
            if target in web_shortcuts:
                self.speak(f"Opening {target}...")
                webbrowser.open(f"https://{web_shortcuts[target]}")
            # Anything Else -> App
            elif target:
                self.speak(f"Launching {target}...")
                try:
                    app_open(target, match_closest=True, output=False)
                except Exception:
                    self.speak(f"I couldn't find an app named {target}.")
            else:
                self.speak("What should I open?")

        # 8. HARDWARE & MEDIA CONTROL
        elif "volume" in query or "mute" in query:
            vol_change = 0
            numbers = re.findall(r'\d+', query)
            if numbers:
                vol_change = int(numbers[0])

            if "mute" in query or "silence" in query:
                self.speak("Muting system")
                pyautogui.press("volumemute")

            elif "set" in query and vol_change > 0:
                self.speak(f"Setting volume to {vol_change} percent")
                for _ in range(50):
                    pyautogui.press("volumedown")
                steps = int(vol_change / 2)
                for _ in range(steps):
                    pyautogui.press("volumeup")

            elif "up" in query or "increase" in query:
                steps = 1
                if vol_change > 0:
                    steps = int(vol_change / 2)
                self.speak(f"Increasing volume by {steps * 2} percent")
                for _ in range(steps):
                    pyautogui.press("volumeup")

            elif "down" in query or "decrease" in query:
                steps = 1
                if vol_change > 0:
                    steps = int(vol_change / 2)
                self.speak(f"Decreasing volume by {steps * 2} percent")
                for _ in range(steps):
                    pyautogui.press("volumedown")

        elif "screenshot" in query:
            self.speak("Taking screenshot")
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"screenshot_{timestamp}.png"
            try:
                im = ImageGrab.grab()
                im.save(filename)
                self.speak(f"Screenshot saved as {filename}")
            except Exception as e:
                self.log_to_terminal(f"Screenshot Error: {e}")
                self.speak("I failed to save the screenshot.")

        elif "play music" in query or "pause music" in query or "resume music" in query:
            self.speak("Toggling media playback.")
            pyautogui.press("playpause")

        elif "next song" in query or "next track" in query or "skip song" in query:
            self.speak("Playing next track.")
            pyautogui.press("nexttrack")

        elif "previous song" in query or "previous track" in query:
            self.speak("Playing previous track.")
            pyautogui.press("prevtrack")

        elif "stop music" in query:
            self.speak("Stopping playback.")
            pyautogui.press("stop")

        # 9. POWER MANAGEMENT
        elif "lock" in query and ("screen" in query or "pc" in query or "system" in query):
            if self.verify_action("lock the system"):
                self.speak("Locking the system.")
                ctypes.windll.user32.LockWorkStation()

        elif "restart" in query and "system" in query:
            if self.verify_action("restart the system"):
                self.speak("Restarting the system in 5 seconds.")
                os.system("shutdown /r /t 5")

        elif "shutdown" in query and "system" in query:
            if self.verify_action("shutdown the system"):
                self.speak("Shutting down the system in 5 seconds.")
                os.system("shutdown /s /t 5")

        elif "sleep" in query and ("system" in query or "pc" in query):
            if self.verify_action("put the system to sleep"):
                self.speak("Putting system to sleep.")
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

        elif "abort" in query or "cancel shutdown" in query:
            self.speak("Cancelling scheduled shutdown.")
            os.system("shutdown /a")

        # 10. WIKIPEDIA
        elif "who is" in query or "what is" in query or "wikipedia" in query:
            self.speak("Searching...")
            search_term = query.replace("who is", "").replace("what is", "").replace("wikipedia", "")
            try:
                results = wikipedia.search(search_term)
                if not results:
                    self.speak("I found no results.")
                    return
                first_result = results[0]
                self.speak(f"Found info on {first_result}")
                summary = wikipedia.summary(first_result, sentences=2, auto_suggest=False)
                self.speak("According to Wikipedia")
                self.speak(summary)
            except Exception as e:
                self.log_to_terminal(f">> Wiki Error: {e}")
                self.speak("I encountered an error reading that page.")

        # 11. EXIT
        elif "exit" in query or "stop" in query or "terminate" in query:
            self.speak("Disabling ISHA protocols. Goodbye.")
            self.root.quit()
            os._exit(0)

        # 12. AI FALLBACK (PHASE 9) & VISION (PHASE 10)
        # Updated to handle "analyse" (s) vs "analyze" (z) and other variations
        elif "screen" in query and ("analy" in query or "look" in query or "see" in query or "what is on" in query):
            self.speak("Analyzing screen...")
            try:
                # Capture screen
                screen_img = ImageGrab.grab()
                # Send to AI
                self.ask_ai("What do you see on my screen? Be concise.", image=screen_img)
            except Exception as e:
                self.log_to_terminal(f"Vision Error: {e}")
                self.speak("I couldn't capture the screen.")

        elif "clear chat" in query or "reset chat" in query:
            self.chat_history = []
            self.speak("Chat history cleared.")

        else:
            # If no command matches, ask the AI Brain
            self.ask_ai(query)

    def run_assistant_loop(self):
        """Main Loop"""
        time.sleep(1)  # Wait for UI to load

        # MEMORY GREETING
        name = self.memory.get('user_name', 'Sir')
        self.speak(f"Systems Online. Hello {name}. I.S.H.A ready.")

        while True:
            # Get raw text (Case Sensitive)
            raw_query = self.take_command()

            if raw_query == "None":
                continue

            # Convert to lower for command matching
            query_lower = raw_query.lower()

            # --- PHASE 5: DICTATION BRANCH ---
            if self.in_dictation:
                if "stop dictation" in query_lower or "exit dictation" in query_lower:
                    self.in_dictation = False
                    self.speak("Dictation mode disabled.")
                else:
                    pyautogui.write(raw_query + " ")
            else:
                self.process_command(query_lower)


# --- EXECUTION ---
if __name__ == "__main__":
    root = tk.Tk()
    app = IshaUI(root)
    root.mainloop()