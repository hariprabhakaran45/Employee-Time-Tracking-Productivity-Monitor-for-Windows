import tkinter as tk
from tkinter import messagebox
import threading
import time
from datetime import datetime
from PIL import Image, ImageTk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class DashboardUI:
    def __init__(self, root, app_instance):
        self.root = root
        self.app = app_instance
        
        # Create custom styles
        self.create_styles()
        self.setup_ui()
        
    def create_styles(self):
        """Create custom styles for dashboard widgets"""
        style = ttk.Style()
        
        # Timer label style
        style.configure('Timer.TLabel', font=('Arial', 48, 'bold'))
        
        # Button styles
        style.configure('Primary.TButton', font=('Arial', 12, 'bold'))
        style.configure('Success.TButton', font=('Arial', 12, 'bold'))
        style.configure('Danger.TButton', font=('Arial', 12, 'bold'))
        style.configure('Warning.TButton', font=('Arial', 12, 'bold'))
        
        # Header label style
        style.configure('Header.TLabel', font=('Arial', 12))
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        
        # Custom style for white background areas
        style.configure('WhiteHeader.TFrame', background='white')
        style.configure('WhiteHeader.TLabel', background='white', foreground='black')
        
        
    def setup_ui(self):
        """Setup the complete dashboard UI with ttkbootstrap"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title(f"ChinTam - Employee Timer - {self.app.current_user}")

        # Main container - use default theme for main structure
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True)

        # Header with superhero theme (unchanged)
        header_frame = ttk.Frame(main_container, style='WhiteHeader.TFrame')
        header_frame.pack(fill='x', pady=(0, 20))

        # Left side - Logo and company name
        left_header = ttk.Frame(header_frame, style='WhiteHeader.TFrame')
        left_header.pack(side='left', padx=25, pady=15)

        # Use logo in header if available
        if hasattr(self.app, 'logo_images') and self.app.logo_images and 'header' in self.app.logo_images:
            logo_label = ttk.Label(left_header, image=self.app.logo_images['header'], style='WhiteHeader.TLabel')
            logo_label.pack(side='left')
        else:
            logo_label = ttk.Label(left_header, text="⏱️", bootstyle="inverse-dark")
            logo_label.pack(side='left')

        # Right side - User info and logout
        right_header = ttk.Frame(header_frame, style='WhiteHeader.TFrame')
        right_header.pack(side='right', padx=25, pady=15)

        user_label = ttk.Label(right_header, text=f"Welcome, {self.app.current_user}", 
                             style='WhiteHeader.TLabel', bootstyle="inverse-dark")
        user_label.pack(side='left', padx=(0, 15))

        self.logout_button = ttk.Button(right_header, text="Logout", 
                              style='Danger.TButton',
                              bootstyle="danger-outline",
                              command=self.show_logout_confirmation)
        self.logout_button.pack(side='left')

        # Main content area - apply white background style
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill='both', expand=True, padx=25, pady=25)

        # Timer section with card design - white background
        timer_card = ttk.Frame(content_frame)
        timer_card.pack(fill='both', expand=True, pady=(0, 20))

        # # Large logo in center
        # logo_frame = ttk.Frame(timer_card, style='White.TFrame')
        # logo_frame.pack(fill='x', pady=20)
    
        # Use large logo if available
        # if hasattr(self.app, 'logo_images') and self.app.logo_images and 'login' in self.app.logo_images:
        #     logo_label = ttk.Label(logo_frame, image=self.app.logo_images['login'], style='White.TLabel')
        #     logo_label.pack(expand=True)
        # else:
        #     logo_label = ttk.Label(logo_frame, text="⏱️", style='White.TLabel')
        #     logo_label.pack(expand=True)

        # Timer display with modern design - keep dark for contrast
        timer_display_frame = ttk.Frame(timer_card, bootstyle="dark")
        timer_display_frame.pack(fill='x', pady=25)

        self.timer_label = ttk.Label(timer_display_frame, text="00:00:00", 
                                   style='Timer.TLabel',
                                   bootstyle="inverse-dark")
        self.timer_label.pack(expand=True, pady=20)

        # Work controls with white background
        work_controls_frame = ttk.Frame(timer_card)
        work_controls_frame.pack(fill='x', pady=15)

        work_button_container = ttk.Frame(work_controls_frame)
        work_button_container.pack(expand=True)

        self.start_work_button = ttk.Button(work_button_container, text="START WORK ", 
                                          style='Success.TButton',
                                          bootstyle="success",
                                          command=self.start_work)
        self.start_work_button.pack(side='left', padx=10)

        self.stop_work_button = ttk.Button(work_button_container, text="STOP WORK ", 
                                         style='Danger.TButton',
                                         bootstyle="danger",
                                         state='disabled', 
                                         command=self.stop_work)
        self.stop_work_button.pack(side='left', padx=10)

        # Break controls with white background
        self.break_controls_frame = ttk.Frame(timer_card)
        self.break_controls_frame.pack(fill='x', pady=25)

        # Button container for better alignment
        break_button_container = ttk.Frame(self.break_controls_frame)
        break_button_container.pack(expand=True)

        self.start_break_button = ttk.Button(break_button_container, text="START BREAK", 
                                         style='Warning.TButton',
                                         bootstyle="warning",
                                         state='disabled',
                                         command=self.start_break_dialog)
        self.start_break_button.pack(side='left', padx=10)

        self.stop_break_button = ttk.Button(break_button_container, text="STOP BREAK", 
                                        style='Success.TButton',
                                        bootstyle="success",
                                        state='disabled',
                                        command=self.stop_break)
        self.stop_break_button.pack(side='left', padx=10)

        # Footer with white background
        footer_frame = ttk.Frame(main_container)
        footer_frame.pack(fill='x', side='bottom', pady=10)
        
        current_year = self.app.get_current_year()
        footer_label = ttk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved. | CTion v1.0.0"
                       )
        footer_label.pack(expand=True)

        self.timer_label.config(text="00:00:00")
    
        # Make sure work state is reset
        self.app.work_started = False
        self.app.timer_running = False
        self.app.start_time = 0
        self.app.elapsed_time = 0

    def update_work_started_ui(self):
        """Update UI when work start"""
        self.start_work_button.config(state='disabled')
        self.stop_work_button.config(state='normal')
        self.start_break_button.config(state='normal')
        self.logout_button.config(state='disabled')

        # Start timer
        if not self.app.timer_running:
            self.app.start_time = time.time()
            self.app.timer_running = True
            self.update_timer()

        print("✅ UI updated for work start")

    def update_work_stopped_ui(self):
        """Update UI when work stops"""
        self.start_work_button.config(state='normal')
        self.stop_work_button.config(state='disabled')
        self.start_break_button.config(state='disabled')
        self.stop_break_button.config(state='disabled')
        self.logout_button.config(state='normal')

        # Reset timer display
        self.timer_label.config(text="00:00:00")

    def update_timer(self):
        """Update the timer display"""
        if self.app.timer_running and self.app.work_started:
            self.app.elapsed_time = time.time() - self.app.start_time
            hours = int(self.app.elapsed_time // 3600)
            minutes = int((self.app.elapsed_time % 3600) // 60)
            seconds = int(self.app.elapsed_time % 60)
            self.timer_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            self.root.after(1000, self.update_timer)

    def start_work(self):
        """Start work - call LoginTime API and start timer immediately"""
        # Start timer and monitoring immediately for better UX
        self.app.work_started = True
        self.app.monitor_idle_flag = True
        self.app.start_time = time.time()
        self.app.timer_running = True
        
        # Update UI immediately
        self.start_work_button.config(state='disabled')
        self.stop_work_button.config(state='normal')
        self.start_break_button.config(state='normal')
        self.logout_button.config(state='disabled')  # Disable logout during work

        self.root.after(3000, lambda:self.app.start_web_sync())
        
        # Start timer display
        self.update_timer()
        
        # Start monitoring modules immediately
        self.app.idle_monitor.start_monitoring()
        print("✅ Idle monitor started after work start")
        
        self.app.keyboard_monitor.start_monitoring()
        print("Keyboard monitor start after work start")

        self.app.screenshot_manager.start_screenshot_capture()
        print("Screenshot Capture start after work start")
        
        # Call API in background (but don't wait for response to start timer)
        def thread_call():
            print("🔐 Calling LoginTime API")
            data = {
                "user": self.app.current_user
            }
            result = self.app.make_api_request("POST", "/Attendance/LoginTime", data)
            self.root.after(0, lambda: self.process_login_time_response(result))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_login_time_response(self, result):
        """Process LoginTime API response"""
        if result.get("success"):
            print("✅ LoginTime recorded successfully")
            # Everything is already running, just log success
        else:
            error_msg = result.get("error", "Unknown error occurred")
            print(f"❌ LoginTime API Error: {error_msg}")
            # Show error but don't stop the timer (user already started working)
            messagebox.showwarning("API Warning", f"Work started but API call failed:\n\nError: {error_msg}\n\nYour work time is still being tracked locally.")

    def stop_work(self):
        """Stop work - show work summary form"""
        if not self.app.work_started:
            return
            
        self.show_work_summary_form()

    def pause_timer(self):
        """Pause the timer when break starts"""
        if self.app.timer_running:
            self.app.timer_running = False
            self.app.paused_time = time.time() - self.app.start_time
            print(f"⏸️ Timer paused at {self.app.paused_time:.0f} seconds")

    def resume_timer(self):
        """Resume the timer when break ends"""
        if not self.app.timer_running:
            self.app.timer_running = True
            self.app.start_time = time.time() - self.app.paused_time
            print(f"▶️ Timer resumed from {self.app.paused_time:.0f} seconds")
            self.update_timer()

    def start_break_dialog(self):
        """Show break type selection dialog"""
        if not self.app.work_started:
            messagebox.showwarning("Work Not Started", "Please start work first before taking a break.")
            return  

        break_window = ttk.Toplevel(self.root)
        break_window.title("Start Break")
        break_window.geometry("500x400")
        break_window.transient(self.root)
        break_window.grab_set()
        break_window.resizable(False, False)


       
        
        # Center the break window
        break_window.update_idletasks()
        x = (break_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (break_window.winfo_screenheight() // 2) - (350 // 2)
        break_window.geometry(f"500x400+{x}+{y}")

        # Store reference to the current break window
        self.current_break_window = break_window
        
        # Header (keep dark for consistency)
        header_frame = ttk.Frame(break_window, bootstyle="primary")
        header_frame.pack(fill='x')
        
        header_label = ttk.Label(header_frame, text="Start Break", 
                            style='Title.TLabel',
                            bootstyle="inverse-primary")
        header_label.pack(expand=True, pady=10)
        
        # Main form with white background
        main_frame = ttk.Frame(break_window, style='WhiteHeader.Tframe')
        main_frame.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Break type selection
        type_label = ttk.Label(main_frame, text="Break Type:*", style='White.TLabel')
        type_label.pack(fill='x', pady=(0, 10))
        
        self.break_type_var = tk.StringVar(value="Short")
        
        break_types_frame = ttk.Frame(main_frame)
        break_types_frame.pack(fill='x', pady=(0, 15))
        
        short_rb = ttk.Radiobutton(break_types_frame, text="Short", variable=self.break_type_var, 
                    value="Short", command=self.toggle_reason_field)
        short_rb.pack(anchor='w')

        lunch_rb = ttk.Radiobutton(break_types_frame, text="Lunch", variable=self.break_type_var, 
                    value="Lunch", command=self.toggle_reason_field)
        lunch_rb.pack(anchor='w')
        
        custom_rb = ttk.Radiobutton(break_types_frame, text="Custom", variable=self.break_type_var, 
                    value="Custom", command=self.toggle_reason_field)
        custom_rb.pack(anchor='w')
        
        # Reason field (initially hidden)
        self.reason_frame = ttk.Frame(main_frame)
        
        reason_label = ttk.Label(self.reason_frame, text="Reason:*", style='White.TLabel')
        reason_label.pack(fill='x', pady=(0, 5))

        # Use Text widget for multi-line input
        self.reason_text = tk.Text(self.reason_frame, height=6, font=('Arial', 10), wrap='word')
        self.reason_text.pack(fill='x', pady=(0, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=20)
        
        def submit_break():
            break_type_val = self.break_type_var.get()
            reason = ""

            if break_type_val == "Custom":
                reason = self.reason_text.get('1.0', 'end-1c').strip()
            
            if break_type_val == "Custom" and not reason:
                messagebox.showwarning("Input Required", "Please provide a reason for custom break.")
                return
                
            break_window.destroy()
            self.start_break(break_type_val, reason)
        
        submit_btn = ttk.Button(button_frame, text="START BREAK", 
                            style='Warning.TButton',
                            bootstyle="warning",
                            command=submit_break)
        submit_btn.pack(side='left', padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="CANCEL", 
                            style='Secondary.TButton',
                            bootstyle="secondary",
                            command=break_window.destroy)
        cancel_btn.pack(side='left')

        self.reason_frame.pack_forget()
        
    def toggle_reason_field(self):
        """Show/hide reason field based on break type selection"""
        if not hasattr(self, 'break_type_var') or not hasattr(self, 'reason_frame'):
            return
    
        # Get the break window from stored reference
        break_window = getattr(self, 'current_break_window', None)
    
        if self.break_type_var.get() == "Custom":
            # Show reason field
            self.reason_frame.pack(fill='x', pady=(0, 20))
            # Resize window to accommodate the reason field
            if break_window:
                break_window.geometry("500x500")
            # Focus on reason field when Custom is selected
            if hasattr(self, 'reason_text'):
                self.reason_text.focus_set()
        else:
            # Hide reason field
            self.reason_frame.pack_forget()
            # Reset window size
            if break_window:
                break_window.geometry("500x400")

    def start_break(self, break_type, reason=""):
        """Start break and call API"""
        # Stop idle monitoring during break
        self.app.monitor_idle_flag = False
        print("🛑 Idle monitor stopped during break")

        # stop screenshot during break
        self.app.screenshot_manager.stop_screenshot_capture()
        print("Screenshot capture stopped during break")
        
        # Pause timer
        self.pause_timer()
        
        # Update UI
        self.start_break_button.config(state='disabled')
        self.stop_break_button.config(state='normal')
        self.stop_work_button.config(state='disabled')  
        
        # Call BreakStart API
        def thread_call():
            print(f"⏸️ Calling BreakStart API - Type: {break_type}")
            data = {
                "BreakType": break_type,
                "Reason": reason if break_type == "Custom" else f"{break_type} Break",
                "user": self.app.current_user
            }
            result = self.app.make_api_request("POST", "/EmployeeBreak/Start", data)
            self.root.after(0, lambda: self.process_break_response(result, "BreakStart"))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def stop_break(self):
        """Stop break and call API"""
        if not self.app.work_started:
            return
        
        # Restart idle monitoring after break
        self.app.monitor_idle_flag = True
        print("✅ Idle monitor restarted after break")

        #restart the screenshot capture
        self.app.screenshot_manager.start_screenshot_capture()
        print("Restart the screenshot capture after break")
        
        # Resume timer
        self.resume_timer()
        
        # Update UI
        self.start_break_button.config(state='normal')
        self.stop_break_button.config(state='disabled')
        self.stop_work_button.config(state='normal')
        
        # Call BreakEnd API
        def thread_call():
            print("▶️ Calling BreakEnd API")
            result = self.app.make_api_request("POST", "/EmployeeBreak/End")
            self.root.after(0, lambda: self.process_break_response(result, "BreakEnd"))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_break_response(self, result, api_name):
        """Process break API response"""
        if result.get("success"):
            pass
        else:
            error_msg = result.get("error", "Unknown error occurred")
            messagebox.showerror("API Error", f"Failed to record {api_name}:\n\nError: {error_msg}")

    def show_logout_confirmation(self):
        """Show simple logout confirmation without work summary"""
        # Check if work is in progress and disable logout
        if self.app.work_started:
            messagebox.showwarning("Work in Progress", "Please stop work first before logging out.")
            return
            
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
            # Return to login screen
            self.app.return_to_login()

    def show_work_summary_form(self):
        """Show form for Tasks, Achievements, and Concerns before calling stop work"""
        form_window = ttk.Toplevel(self.root)
        form_window.title("Work Summary - Stop Work")
        form_window.geometry("600x700")
        form_window.transient(self.root)
        form_window.grab_set()
        form_window.resizable(False, False)
        
        # Center the form window
        form_window.update_idletasks()
        x = (form_window.winfo_screenwidth() // 2) - (600 // 2)
        y = (form_window.winfo_screenheight() // 2) - (700 // 2)
        form_window.geometry(f"600x700+{x}+{y}")
        
        # Header with dark design (unchanged)
        header_frame = ttk.Frame(form_window, bootstyle="primary")
        header_frame.pack(fill='x')
        
        header_label = ttk.Label(header_frame, text="Work Summary", 
                              
                               bootstyle="inverse-primary")
        header_label.pack(expand=True, pady=10)
        
        subheader_label = ttk.Label(header_frame, text="Please provide your work summary before stopping work", 
                                  bootstyle="inverse-primary")
        subheader_label.pack(pady=(0, 10))
        
        # Main form container with white background
        main_frame = ttk.Frame(form_window)
        main_frame.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Tasks Completed
        ttk.Label(main_frame, text="Tasks:*", style='White.TLabel').pack(fill='x', pady=(0, 8))
        
        tasks_frame = ttk.Frame(main_frame)
        tasks_frame.pack(fill='x', pady=(0, 20))
        
        self.tasks_text = tk.Text(tasks_frame, height=6, font=('Arial', 11), wrap='word')
        self.tasks_text.pack(fill='x', pady=(0, 0))
        
        # Achievements
        ttk.Label(main_frame, text="Achievements:*", style='White.TLabel').pack(fill='x', pady=(0, 8))
        
        achievements_frame = ttk.Frame(main_frame)
        achievements_frame.pack(fill='x', pady=(0, 20))
        
        self.achievements_text = tk.Text(achievements_frame, height=4, font=('Arial', 11), wrap='word')
        self.achievements_text.pack(fill='x', pady=(0, 0))
        
        # Concerns
        ttk.Label(main_frame, text="Concerns:*", style='White.TLabel').pack(fill='x', pady=(0, 8))
        
        concerns_frame = ttk.Frame(main_frame)
        concerns_frame.pack(fill='x', pady=(0, 30))
        
        self.concerns_text = tk.Text(concerns_frame, height=4, font=('Arial', 11), wrap='word')
        self.concerns_text.pack(fill='x', pady=(0, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=10)
        
        def submit_work_summary():
            tasks = self.tasks_text.get("1.0", tk.END).strip()
            achievements = self.achievements_text.get("1.0", tk.END).strip()
            concerns = self.concerns_text.get("1.0", tk.END).strip()
            
            if not tasks or not achievements or not concerns:
                messagebox.showwarning("Input Required", "Please fill in all fields before stopping work.")
                return
                
            form_window.destroy()
            
            # Stop monitoring when submitting work summary
            self.app.monitor_idle_flag = False
            print("🛑 Idle monitor stopped for stop work")
            
            # Stop keyboard monitoring
            self.app.keyboard_monitor.stop_monitoring()
            print("Keyboard monitoring stopped for stop work")

            # Stop the screenshot
            self.app.screenshot_manager.stop_screenshot_capture()
            print("Screenshot capture stopped for stop work")

            # Enable logout button immediately
            self.logout_button.config(state='normal')
            
            # Call LogoutTime API with work summary
            self.app.call_logout_time(tasks, achievements, concerns)
        
        submit_btn = ttk.Button(button_frame, text="STOP WORK", 
                              style='Danger.TButton',
                              bootstyle="danger",
                              command=submit_work_summary)
        submit_btn.pack(side='left', padx=(0, 10))

        cancel_btn = ttk.Button(button_frame, text="CANCEL", 
                              style='Secondary.TButton',
                              bootstyle="secondary",
                              command=form_window.destroy)
        cancel_btn.pack(side='left')

        form_window.update()