import tkinter as tk
from tkinter import messagebox
import threading
import time
from modules.idle_monitor import IdleMonitor

class DashboardUI:
    def __init__(self, root, app_instance):
        self.root = root
        self.app = app_instance
        
        self.setup_ui()

    def handle_successful_login(self, username):
        # Disable close button on dashboard
        self.disable_close_button()
        
        # Call LoginTime API immediately after successful login
        self.call_login_time()
        
        # Start idle monitoring immediately after login
        self.monitor_idle_flag = True
        threading.Thread(target=self.monitor_idle, daemon=True).start()
        print("✅ Idle monitor started after login")
        
        # Start keyboard monitoring
        self.keyboard_monitor.start_monitoring()

        # screenshot manager
        self.screenshot_manager.start_screenshot_capture()
        print("Screenshot Capture start after login")

        
        self.setup_dashboard_ui(username)
        self.root.geometry("800x700")
        self.center_window()
        
    def setup_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title(f"ChinTam - Employee Timer - {username}")

        # Main container with modern background
        main_container = tk.Frame(self.root, bg='#f7fafc')
        main_container.pack(fill='both', expand=True)

        # Header with modern design
        header_frame = tk.Frame(main_container, bg='white', height=70, 
                               relief='flat', highlightbackground='#e2e8f0', 
                               highlightthickness=1)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)

        # Left side - Logo and company name
        left_header = tk.Frame(header_frame, bg='white')
        left_header.pack(side='left', padx=25, pady=15)

        # Use logo in header if available
        if self.logo_images and 'header' in self.logo_images:
            logo_label = tk.Label(left_header, image=self.logo_images['header'], 
                                 bg='white')
            logo_label.pack(side='left')
        else:
            logo_label = tk.Label(left_header, text="⏱️", font=('Arial', 20), 
                                 fg='#667eea', bg='white')
            logo_label.pack(side='left')

        
        # Right side - User info and logout
        right_header = tk.Frame(header_frame, bg='white')
        right_header.pack(side='right', padx=25, pady=15)

        user_label = tk.Label(right_header, text=f"Welcome, {username}", 
                             font=('Arial', 12), fg='#4a5568', bg='white')
        user_label.pack(side='left', padx=(0, 15))

        logout_btn = tk.Button(right_header, text="Logout", font=('Arial', 10), 
                              bg='#e53e3e', fg='white', relief='flat', bd=0,
                              command=self.show_logout_form, cursor='hand2',
                              padx=15, pady=5)
        logout_btn.pack(side='left')
        logout_btn.configure(activebackground='#c53030', activeforeground='white')

        # Main content area
        content_frame = tk.Frame(main_container, bg='#f7fafc', padx=25)
        content_frame.pack(fill='both', expand=True)

        # Timer section with card design
        timer_card = tk.Frame(content_frame, bg='white', relief='flat',
                             highlightbackground='#e2e8f0', highlightthickness=1)
        timer_card.pack(fill='both', expand=True, pady=(0, 20))

            # Large logo in center (no header background)
        logo_frame = tk.Frame(timer_card, bg='white', height=120)
        logo_frame.pack(fill='x', pady=20)
        logo_frame.pack_propagate(False)
    
        # Use large logo if available
        if self.logo_images and 'login' in self.logo_images:
            logo_label = tk.Label(logo_frame, image=self.logo_images['login'], 
                                bg='white')
            logo_label.pack(expand=True)
        else:
            logo_label = tk.Label(logo_frame, text="⏱️", font=('Arial', 64), 
                                fg='#667eea', bg='white')
            logo_label.pack(expand=True)

        # Timer display with modern design
        timer_display_frame = tk.Frame(timer_card, bg='#2d3748', height=180)
        timer_display_frame.pack(fill='x', pady=25)
        timer_display_frame.pack_propagate(False)

        self.timer_label = tk.Label(timer_display_frame, text="00:00:00", 
                                   font=('Arial', 48, 'bold'), fg='#68d391', bg='#2d3748')
        self.timer_label.pack(expand=True)

        # Break controls with modern buttons
        controls_frame = tk.Frame(timer_card, bg='white', pady=25)
        controls_frame.pack(fill='x')

        # Button container for better alignment
        button_container = tk.Frame(controls_frame, bg='white')
        button_container.pack(expand=True)

        self.start_break_button = tk.Button(button_container, text="START BREAK", 
                                         font=('Arial', 12, 'bold'), bg='#ed8936', fg='white',
                                         width=15, height=2, relief='flat', bd=0,
                                         command=self.start_break_dialog, cursor='hand2')
        self.start_break_button.pack(side='left', padx=10)
        self.start_break_button.configure(activebackground='#dd6b20', activeforeground='white')

        self.stop_break_button = tk.Button(button_container, text="STOP BREAK", 
                                        font=('Arial', 12, 'bold'), bg='#38a169', fg='white',
                                        width=15, height=2, relief='flat', bd=0, state='disabled',
                                        command=self.stop_break, cursor='hand2')
        self.stop_break_button.pack(side='left', padx=10)
        self.stop_break_button.configure(activebackground='#2f855a', activeforeground='white')

        # Footer
        footer_frame = tk.Frame(main_container, bg='#f7fafc', height=40)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        current_year = self.get_current_year()
        footer_label = tk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved.| CTion v1.0.0 ", 
                       font=('Arial', 9), fg='#000000', bg='#f0f2f5')
        footer_label.pack(expand=True)

        # Start timer display
        self.start_time = time.time()
        self.timer_running = True
        self.update_timer()
        
    def pause_timer(self):
        """Pause the timer when break starts"""
        if self.app.timer_running:
            self.app.timer_running = False
            self.paused_time = time.time() - self.start_time
            print(f"⏸️ Timer paused at {self.paused_time:.0f} seconds")

    def resume_timer(self):
        """Resume the timer when break ends"""
        if not self.app.timer_running:
            self.app.timer_running = True
            self.start_time = time.time() - self.paused_time
            print(f"▶️ Timer resumed from {self.paused_time:.0f} seconds")
            self.update_timer()
            
            
    def update_timer(self):
        if self.timer_running:
            self.elapsed_time = time.time() - self.start_time
            hours = int(self.elapsed_time // 3600)
            minutes = int((self.elapsed_time % 3600) // 60)
            seconds = int(self.elapsed_time % 60)
            self.timer_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            self.root.after(1000, self.update_timer)