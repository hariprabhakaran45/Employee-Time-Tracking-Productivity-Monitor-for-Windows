import tkinter as tk
from tkinter import messagebox
import threading
import time
from datetime import datetime
from PIL import Image, ImageTk
import os
import sys
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class LoginUI:
    def __init__(self, root, app_instance):
        self.root = root
        self.app = app_instance
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the complete login UI with ttkbootstrap"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # Enable close button on login screen
        self.enable_close_button()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header section
        header_frame = ttk.Frame(main_container, bootstyle="primary")
        header_frame.pack(fill='x', pady=(0, 30))

        # Company Logo/Icon
        logo_frame = ttk.Frame(header_frame, bootstyle="primary")
        logo_frame.pack(expand=True, pady=20)

        # Use logo from app if available, otherwise fallback to emoji
        if hasattr(self.app, 'logo_images') and self.app.logo_images and 'login' in self.app.logo_images:
            logo_icon = ttk.Label(logo_frame, image=self.app.logo_images['login'],bootstyle="inverse-primary")
            logo_icon.pack(pady=(20, 20))
        else:
            logo_icon = ttk.Label(logo_frame, text="⏱️", font=('Arial', 48), bootstyle="inverse-primary")
            logo_icon.pack(pady=(20, 10))

        # Login Form Container
        form_container = ttk.Labelframe(main_container, text="Sign In", bootstyle="info")
        form_container.pack(fill='both', expand=True, padx=40, pady=20)

        # Form content
        form_content = ttk.Frame(form_container)
        form_content.pack(fill='both', expand=True, padx=30, pady=30)

        # Email Field
        email_label = ttk.Label(form_content, text="Email Address")
        email_label.pack(fill='x', pady=(0, 5))
        
        self.email_entry = ttk.Entry(form_content, font=('Arial', 12))
        self.email_entry.pack(fill='x', pady=(0, 15))
        
        # Password Field
        password_label = ttk.Label(form_content, text="Password")
        password_label.pack(fill='x', pady=(0, 5))
        
        self.password_entry = ttk.Entry(form_content, font=('Arial', 12), show="•")
        self.password_entry.pack(fill='x', pady=(0, 15))
        
        # Company Code Field
        company_label = ttk.Label(form_content, text="Company Code")
        company_label.pack(fill='x', pady=(0, 5))
        
        self.company_entry = ttk.Entry(form_content, font=('Arial', 12))
        self.company_entry.pack(fill='x', pady=(0, 20))
        self.company_entry.insert(0, "ChinTam")

        # Login Button
        button_frame = ttk.Frame(form_content)
        button_frame.pack(fill='x', pady=(10, 20))

        # Create custom style for login button
        style = ttk.Style()
        style.configure('Login.TButton', font=('Arial', 14, 'bold'))

        self.login_button = ttk.Button(
            button_frame, 
            text="Login", 
            style='Login.TButton',
            bootstyle="primary",
            command=self.login
        )
        self.login_button.pack(fill='x')

        # Status label
        self.status_label = ttk.Label(form_content, text="")
        self.status_label.pack(fill='x')

        # Footer
        footer_frame = ttk.Frame(main_container)
        footer_frame.pack(fill='x', side='bottom', pady=10)
        
        current_year = self.app.get_current_year()
        footer_label = ttk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved. CTion v1.0.0")
        footer_label.pack(expand=True)

        # Bind Enter key to login
        self.email_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.company_entry.focus())
        self.company_entry.bind('<Return>', lambda e: self.login())

        # Set focus to email field
        self.email_entry.focus_set()

    def enable_close_button(self):
        """Enable the close button functionality on login screen"""
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

    def disable_close_button(self):
        """Disable the close button functionality on dashboard"""
        self.root.protocol("WM_DELETE_WINDOW", self.do_nothing)

    def do_nothing(self):
        """Do nothing when close button is clicked on dashboard"""
        pass

    def login(self):
        """Handle login process"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        company_code = self.company_entry.get().strip()

        if not email or not password:
            messagebox.showwarning("Input Error", "Please enter both Email and Password")
            return

        # Update button state
        if hasattr(self, 'login_button') and self.login_button.winfo_exists():
            self.login_button.config(state='disabled', text="AUTHENTICATING...")
            self.status_label.config(text="Authenticating...")

        def thread_login():
            login_data = {
                "Email": email, 
                "Password": password, 
                "CompanyCode": company_code
            }
            result = self.app.make_api_request("POST", "/Auth/EmployeeLogin", login_data)
            self.root.after(0, self.process_login_response, result)

        threading.Thread(target=thread_login, daemon=True).start()

    def process_login_response(self, result):
        """Process the login API response"""
        # Only update UI if we're still on login screen
        if hasattr(self, 'login_button') and self.login_button.winfo_exists():
            self.login_button.config(state='normal', text="Login")
        
        if not result.get("success"):
            error_msg = result.get("error", "Login failed")
            messagebox.showerror("Email id or Passwword is incorrect",
                                   "Please enter correct email id and password")
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="Login failed")
            return

        # Extract token and user data
        response_data = result.get("response", {})
        token = response_data.get("token")
        
        if not token:
            messagebox.showerror("Login Failed", "No authentication token received")
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="Login failed - no token")
            return

        # Store token globally
        self.app.AUTH_TOKEN = token

        # Extract user data
        self.app.user_id = response_data.get("Id")
        self.app.current_user = f"{response_data.get('FirstName', '')} {response_data.get('LastName', '')}".strip()
        
        if not self.app.current_user:
            self.app.current_user = self.email_entry.get().strip()

        # Update status and proceed to dashboard
        if hasattr(self, 'status_label') and self.status_label.winfo_exists():
            self.status_label.config(text="Login successful! Loading dashboard...")
            
        self.root.after(1000, lambda: self.app.handle_successful_login(self.app.current_user))