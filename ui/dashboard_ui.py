import tkinter as tk
from tkinter import messagebox
import threading
import time
from datetime import datetime
from PIL import Image, ImageTk

class DashboardUI:
    def __init__(self, root, app_instance):
        self.root = root
        self.app = app_instance
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the complete dashboard UI"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # FIXED: Use self.app.current_user instead of username
        self.root.title(f"ChinTam - Employee Timer - {self.app.current_user}")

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
        if hasattr(self.app, 'logo_images') and self.app.logo_images and 'header' in self.app.logo_images:
            logo_label = tk.Label(left_header, image=self.app.logo_images['header'], 
                                 bg='white')
            logo_label.pack(side='left')
        else:
            logo_label = tk.Label(left_header, text="⏱️", font=('Arial', 20), 
                                 fg='#667eea', bg='white')
            logo_label.pack(side='left')

        # Right side - User info and logout
        right_header = tk.Frame(header_frame, bg='white')
        right_header.pack(side='right', padx=25, pady=15)

        user_label = tk.Label(right_header, text=f"Welcome, {self.app.current_user}", 
                             font=('Arial', 12), fg='#4a5568', bg='white')
        user_label.pack(side='left', padx=(0, 15))

        self.logout_button = tk.Button(right_header, text="Logout", font=('Arial', 10), 
                              bg='#e53e3e', fg='white', relief='flat', bd=0,
                              command=self.show_logout_confirmation, cursor='hand2',
                              padx=15, pady=5)
        self.logout_button.pack(side='left')
        self.logout_button.configure(activebackground='#c53030', activeforeground='white')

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
        if hasattr(self.app, 'logo_images') and self.app.logo_images and 'login' in self.app.logo_images:
            logo_label = tk.Label(logo_frame, image=self.app.logo_images['login'], 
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

        # work controls
        work_controls_frame = tk.Frame(timer_card, bg='white', pady=15)
        work_controls_frame.pack(fill='x')

        work_button_container = tk.Frame(work_controls_frame, bg='white')
        work_button_container.pack(expand=True)

        self.start_work_button = tk.Button(work_button_container, text="START WORK", font=("Arial", 12, "bold"), bg='#38a169', fg='white', width=15, height=2, relief='flat', bd=0, command=self.start_work, cursor='hand2')
        self.start_work_button.pack(side='left', padx=10)
        self.start_work_button.configure(activebackground='#2f855a', activeforeground='white')

        self.stop_work_button = tk.Button(work_button_container, text="STOP WORK", font=('Arial', 12, 'bold'), bg='#e53e3e', fg='white', width=15, height=2, relief='flat', bd=0, state='disabled', command=self.stop_work, cursor='hand2')
        self.stop_work_button.pack(side='left', padx=10)
        self.stop_work_button.configure(activebackground='#c53030', activeforeground='white')

        # Break controls with modern buttons
        self.break_controls_frame = tk.Frame(timer_card, bg='white', pady=25)
        self.break_controls_frame.pack(fill='x')

        # Button container for better alignment
        break_button_container = tk.Frame(self.break_controls_frame, bg='white')
        break_button_container.pack(expand=True)

        self.start_break_button = tk.Button(break_button_container, text="START BREAK", 
                                         font=('Arial', 12, 'bold'), bg='#ed8936', fg='white',
                                         width=15, height=2, relief='flat', bd=0, state='disabled',
                                         command=self.start_break_dialog, cursor='hand2')
        self.start_break_button.pack(side='left', padx=10)
        self.start_break_button.configure(activebackground='#dd6b20', activeforeground='white')

        self.stop_break_button = tk.Button(break_button_container, text="STOP BREAK", 
                                        font=('Arial', 12, 'bold'), bg='#38a169', fg='white',
                                        width=15, height=2, relief='flat', bd=0, state='disabled',
                                        command=self.stop_break, cursor='hand2')
        self.stop_break_button.pack(side='left', padx=10)
        self.stop_break_button.configure(activebackground='#2f855a', activeforeground='white')

        # Footer
        footer_frame = tk.Frame(main_container, bg='#f7fafc', height=40)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        current_year = self.app.get_current_year()
        footer_label = tk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved.| CTion v1.0.0 ", 
                       font=('Arial', 9), fg='#000000', bg='#f0f2f5')
        footer_label.pack(expand=True)

        self.timer_label.config(text="00:00:00")
    
        # Make sure work state is reset
        self.app.work_started = False
        self.app.timer_running = False
        self.app.start_time = 0
        self.app.elapsed_time = 0

    def update_work_started_ui(self):
        """Update UI when work start"""
        self.start_work_button.config(state='disabled', bg='#a0aec0')
        self.stop_work_button.config(state='normal', bg='#e53e3e')  # FIXED: This was set to start_work_button
        self.start_break_button.config(state='normal', bg='#ed8936')
        self.logout_button.config(state='disabled', bg='#a0aec0')

        # Start timer
        if not self.app.timer_running:
            self.app.start_time = time.time()
            self.app.timer_running = True
            self.update_timer()

        print("✅ UI updated for work start")

    def update_work_stopped_ui(self):
        """update ui when works stop"""
        self.start_work_button.config(state='normal', bg='#38a169')
        self.stop_work_button.config(state='disabled', bg='#a0aec0')
        self.start_break_button.config(state='disabled', bg='#a0aec0')
        self.stop_break_button.config(state='disabled',bg='#a0aec0')
        self.logout_button.config(state='normal', bg='#e53e3e')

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
        self.start_work_button.config(state='disabled', text="START WORK", bg='#a0aec0')
        self.stop_work_button.config(state='normal', bg='#e53e3e')
        self.start_break_button.config(state='normal', bg='#ed8936')
        self.logout_button.config(state='disabled', bg='#a0aec0')  # Disable logout during work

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

        break_window = tk.Toplevel(self.root)
        break_window.title("Start Break")
        break_window.geometry("500x400")
        break_window.transient(self.root)
        break_window.grab_set()
        break_window.resizable(False, False)
        break_window.configure(bg='#f7fafc')
    
        # Center the break window
        break_window.update_idletasks()
        x = (break_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (break_window.winfo_screenheight() // 2) - (350 // 2)
        break_window.geometry(f"500x400+{x}+{y}")

        # Store reference to the current break window
        self.current_break_window = break_window
        
        # Header
        header_frame = tk.Frame(break_window, bg='#667eea', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(header_frame, text="Start Break", 
                            font=('Arial', 16, 'bold'), fg='white', bg='#667eea')
        header_label.pack(expand=True)
        
        # Main form
        main_frame = tk.Frame(break_window, bg='#f7fafc', padx=30, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Break type selection
        type_label = tk.Label(main_frame, text="Break Type:*", font=('Arial', 11, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w') 
        type_label.pack(fill='x', pady=(0, 10))
        
        self.break_type_var = tk.StringVar(value="Short")
        
        break_types_frame = tk.Frame(main_frame, bg='#f7fafc')
        break_types_frame.pack(fill='x', pady=(0, 15))
        
        short_rb = tk.Radiobutton(break_types_frame, text="Short", variable=self.break_type_var, 
                    value="Short", font=('Arial', 10), bg='#f7fafc', 
                    command=self.toggle_reason_field)
        short_rb.pack(anchor='w')

        lunch_rb = tk.Radiobutton(break_types_frame, text="Lunch", variable=self.break_type_var, 
                    value="Lunch", font=('Arial', 10), bg='#f7fafc',
                    command=self.toggle_reason_field)
        lunch_rb.pack(anchor='w')
        
        custom_rb = tk.Radiobutton(break_types_frame, text="Custom", variable=self.break_type_var, 
                    value="Custom", font=('Arial', 10), bg='#f7fafc',
                    command=self.toggle_reason_field)
        custom_rb.pack(anchor='w')
        
        # Reason field (initially hidden)
        self.reason_frame = tk.Frame(main_frame, bg='#f7fafc')
        
        reason_label = tk.Label(self.reason_frame, text="Reason:*", font=('Arial', 11, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w')
        reason_label.pack(fill='x', pady=(0, 5))

        # Use Text widget for multi-line input
        self.reason_text = tk.Text(self.reason_frame, height=6, font=('Arial', 10), 
                            bg='white', relief='solid', bd=1, wrap='word')
        self.reason_text.pack(fill='x', pady=(0, 0))

        

        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='#f7fafc')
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
        
        submit_btn = tk.Button(button_frame, text="START BREAK", 
                            font=('Arial', 11, 'bold'), bg='#ed8936', fg='white',
                            relief='flat', command=submit_break, cursor='hand2',
                            bd=0, height=2)
        submit_btn.pack(side='left', padx=(0, 10), ipadx=15, ipady=6)
        submit_btn.configure(activebackground='#dd6b20', activeforeground='white')
        
        cancel_btn = tk.Button(button_frame, text="CANCEL", 
                            font=('Arial', 11, 'bold'), bg='#a0aec0', fg='white',
                            relief='flat', command=break_window.destroy, cursor='hand2',
                            bd=0, height=2)
        cancel_btn.pack(side='left', ipadx=15, ipady=6)
        cancel_btn.configure(activebackground='#718096', activeforeground='white')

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
                break_window.geometry("500x550")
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
        self.start_break_button.config(state='disabled', bg='#a0aec0')
        self.stop_break_button.config(state='normal', bg='#38a169')
        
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
        self.start_break_button.config(state='normal', bg='#ed8936')
        self.stop_break_button.config(state='disabled', bg='#a0aec0')
        
        # Call BreakEnd API
        def thread_call():
            print("▶️ Calling BreakEnd API")
            result = self.app.make_api_request("POST", "/EmployeeBreak/End")
            self.root.after(0, lambda: self.process_break_response(result, "BreakEnd"))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_break_response(self, result, api_name):
        """Process break API response"""
        if result.get("success"):
            messagebox.showinfo("Success", f"{api_name} recorded successfully!")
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
        form_window = tk.Toplevel(self.root)
        form_window.title("Work Summary - Stop Work")
        form_window.geometry("600x700")
        form_window.transient(self.root)
        form_window.grab_set()
        form_window.resizable(False, False)
        form_window.configure(bg='#f7fafc')
        
        # Center the form window
        form_window.update_idletasks()
        x = (form_window.winfo_screenwidth() // 2) - (600 // 2)
        y = (form_window.winfo_screenheight() // 2) - (700 // 2)
        form_window.geometry(f"600x700+{x}+{y}")
        
        # Header with modern design
        header_frame = tk.Frame(form_window, bg='#667eea', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(header_frame, text="Work Summary", 
                               font=('Arial', 20, 'bold'), fg='white', bg='#667eea')
        header_label.pack(expand=True)
        
        subheader_label = tk.Label(header_frame, text="Please provide your work summary before stopping work", 
                                  font=('Arial', 12), fg='#e6e6ff', bg='#667eea')
        subheader_label.pack(pady=(0, 10))
        
        # Main form container
        main_frame = tk.Frame(form_window, bg='#f7fafc', padx=30, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Tasks Completed
        tk.Label(main_frame, text="Tasks:*", font=('Arial', 12, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w').pack(fill='x', pady=(0, 8))
        
        tasks_frame = tk.Frame(main_frame, bg='#f7fafc')
        tasks_frame.pack(fill='x', pady=(0, 20))
        
        self.tasks_text = tk.Text(tasks_frame, height=6, font=('Arial', 11), 
                                 bg='white', relief='solid', bd=1, wrap='word')
        self.tasks_text.pack(fill='x', pady=(0, 0))
        
        
        
        # Achievements
        tk.Label(main_frame, text="Achievements:*", font=('Arial', 12, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w').pack(fill='x', pady=(0, 8))
        
        achievements_frame = tk.Frame(main_frame, bg='#f7fafc')
        achievements_frame.pack(fill='x', pady=(0, 20))
        
        self.achievements_text = tk.Text(achievements_frame, height=4, font=('Arial', 11), 
                                        bg='white', relief='solid', bd=1, wrap='word')
        self.achievements_text.pack(fill='x', pady=(0, 0))
        
       
        
        # Concerns
        tk.Label(main_frame, text="Concerns:*", font=('Arial', 12, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w').pack(fill='x', pady=(0, 8))
        
        concerns_frame = tk.Frame(main_frame, bg='#f7fafc')
        concerns_frame.pack(fill='x', pady=(0, 30))
        
        self.concerns_text = tk.Text(concerns_frame, height=4, font=('Arial', 11), 
                                    bg='white', relief='solid', bd=1, wrap='word')
        self.concerns_text.pack(fill='x', pady=(0, 0))
        
       
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='#f7fafc')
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
            self.logout_button.config(state='normal', bg='#e53e3e')
            
            # Call LogoutTime API with work summary - FIXED: This method should exist in main.py
            self.app.call_logout_time(tasks, achievements, concerns)
        
        submit_btn = tk.Button(button_frame, text="STOP WORK", 
                              font=('Arial', 12, 'bold'), bg='#e53e3e', fg='white',
                              relief='flat', command=submit_work_summary, cursor='hand2',
                              bd=0, height=2)
        submit_btn.pack(side='left', padx=(0, 10), ipadx=20, ipady=8)
        submit_btn.configure(activebackground='#c53030', activeforeground='white')
        
        cancel_btn = tk.Button(button_frame, text="CANCEL", 
                              font=('Arial', 12, 'bold'), bg='#a0aec0', fg='white',
                              relief='flat', command=form_window.destroy, cursor='hand2',
                              bd=0, height=2)
        cancel_btn.pack(side='left', ipadx=20, ipady=8)
        cancel_btn.configure(activebackground='#718096', activeforeground='white')

        form_window.update()