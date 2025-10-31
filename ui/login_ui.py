import tkinter as tk
from tkinter import messagebox
import threading
import time
from datetime import datetime
from PIL import Image, ImageTk
import os
import sys

class LoginUI:
    def __init__(self, root, app_instance):
        self.root = root
        self.app = app_instance
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the complete login UI"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # Enable close button on login screen
        self.enable_close_button()

        # Load logo if not already loaded
        if not hasattr(self.app, 'logo_images') or not self.app.logo_images:
            self.load_logo()

        # Main container with gradient-like background
        main_container = tk.Frame(self.root, bg='#f0f2f5')
        main_container.pack(fill='both', expand=True)

        # Header section with gradient effect
        header_frame = tk.Frame(main_container, bg='#667eea', height=180)
        header_frame.pack(fill='x', pady=(0, 30))
        header_frame.pack_propagate(False)

        # Company Logo/Icon with modern design
        logo_frame = tk.Frame(header_frame, bg='#667eea')
        logo_frame.pack(expand=True)

        # Use actual logo if available, otherwise fallback to emoji
        if hasattr(self.app, 'logo_images') and self.app.logo_images and 'login' in self.app.logo_images:
            logo_icon = tk.Label(logo_frame, image=self.app.logo_images['login'], 
                                bg='#667eea')
            logo_icon.pack(pady=(20, 10))
        else:
            logo_icon = tk.Label(logo_frame, text="⏱️", font=('Arial', 48), 
                                bg='#667eea', fg='white')
            logo_icon.pack(pady=(20, 10))

        # Company Name
        company_label = tk.Label(logo_frame, text="ChinTam Technologies", 
                                font=('Arial', 24, 'bold'), fg='white', bg='#667eea')
        company_label.pack()

        

        # Login Form Container with card-like appearance
        form_container = tk.Frame(main_container, bg='white', relief='flat', 
                                 highlightbackground='#e1e5eb', highlightthickness=1)
        form_container.pack(fill='x', padx=40, pady=20)

        # Form header
        form_header = tk.Frame(form_container, bg='#f8f9fa', height=50)
        form_header.pack(fill='x', pady=(0, 20))
        form_header.pack_propagate(False)
        
        form_title = tk.Label(form_header, text="Sign In to Your Account", 
                             font=('Arial', 16, 'bold'), fg='#2d3748', bg='#f8f9fa')
        form_title.pack(expand=True)

        # Form content
        form_content = tk.Frame(form_container, bg='white', padx=30, pady=10)
        form_content.pack(fill='both', expand=True)

        # Email Field
        email_frame = tk.Frame(form_content, bg='white')
        email_frame.pack(fill='x', pady=(0, 15))
        
        email_label = tk.Label(email_frame, text="Email Address", 
                              font=('Arial', 10, 'bold'), fg='#4a5568', bg='white', anchor='w')
        email_label.pack(fill='x', pady=(0, 5))
        
        self.email_entry = tk.Entry(email_frame, font=('Arial', 12), 
                                   bg='#f7fafc', relief='solid', bd=1, highlightthickness=1,
                                   highlightcolor='#4299e1', highlightbackground='#e2e8f0')
        self.email_entry.pack(fill='x', pady=(0, 0), ipady=8)
        
        # Password Field
        password_frame = tk.Frame(form_content, bg='white')
        password_frame.pack(fill='x', pady=(0, 15))
        
        password_label = tk.Label(password_frame, text="Password", 
                                 font=('Arial', 10, 'bold'), fg='#4a5568', bg='white', anchor='w')
        password_label.pack(fill='x', pady=(0, 5))
        
        self.password_entry = tk.Entry(password_frame, font=('Arial', 12), show="•", 
                                      bg='#f7fafc', relief='solid', bd=1, highlightthickness=1,
                                      highlightcolor='#4299e1', highlightbackground='#e2e8f0')
        self.password_entry.pack(fill='x', pady=(0, 0), ipady=8)
        
        # Company Code Field
        company_frame = tk.Frame(form_content, bg='white')
        company_frame.pack(fill='x', pady=(0, 20))
        
        company_label = tk.Label(company_frame, text="Company Code", 
                                font=('Arial', 10, 'bold'), fg='#4a5568', bg='white', anchor='w')
        company_label.pack(fill='x', pady=(0, 5))
        
        self.company_entry = tk.Entry(company_frame, font=('Arial', 12), 
                                     bg='#f7fafc', relief='solid', bd=1, highlightthickness=1,
                                     highlightcolor='#4299e1', highlightbackground='#e2e8f0')
        self.company_entry.pack(fill='x', pady=(0, 0), ipady=8)
        self.company_entry.insert(0, "ChinTam")

        # Big Login Button with modern styling
        button_frame = tk.Frame(form_content, bg="white")
        button_frame.pack(fill='x', pady=(10, 20))

        self.login_button = tk.Button(
            button_frame, 
            text="Login", 
            font=('Arial', 14, 'bold'),
            bg='#667eea',
            fg='white',
            relief='flat',
            cursor='hand2',
            command=self.login,
            bd=0,
            height=2
        )
        self.login_button.pack(fill='x', ipady=8)
        self.login_button.configure(
            activebackground='#5a6fd8', 
            activeforeground='white'
        )

        # Status label
        self.status_label = tk.Label(form_content, text="", font=('Arial', 10), 
                                    fg='#e53e3e', bg='white', height=2)
        self.status_label.pack(fill='x')

        # Footer
        footer_frame = tk.Frame(main_container, bg='#f0f2f5', height=50)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        current_year = self.app.get_current_year()
        footer_label = tk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved.  CTion v1.0.0", 
                       font=('Arial', 9), fg='#a0aec0', bg='#f0f2f5')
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

    def load_logo(self):
        """Load and resize logo images for different uses"""
        try:
            # Initialize logo_images in app if not exists
            if not hasattr(self.app, 'logo_images'):
                self.app.logo_images = {}

            # Load the logo file
            logo_path = "logo.png"
            if not os.path.exists(logo_path):
                print("⚠️ Logo file not found, using fallback")
                self.app.logo_images = None
                return

            original_logo = Image.open(logo_path)
            original_width, original_height = original_logo.size
            print(f'Original Dimension: {original_width}x{original_height}')

            # Resize for login screen (larger)
            login_size = (140, 110)
            login_logo = original_logo.resize(login_size, Image.Resampling.LANCZOS)
            self.app.logo_images['login'] = ImageTk.PhotoImage(login_logo)
            
            # Resize for dashboard header (smaller)
            header_size = (50, 50)
            header_logo = original_logo.resize(header_size, Image.Resampling.LANCZOS)
            self.app.logo_images['header'] = ImageTk.PhotoImage(header_logo)
            
            print("✅ Logo loaded successfully")
            
        except Exception as e:
            print(f"❌ Logo loading error: {e}")
            # Fallback to text if logo can't be loaded
            self.app.logo_images = None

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
            self.login_button.config(state='disabled', text="AUTHENTICATING...", bg='#a0aec0')
            self.status_label.config(text="Authenticating...", fg='#667eea')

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
            self.login_button.config(state='normal', text="SIGN IN", bg='#667eea')
        
        if not result.get("success"):
            error_msg = result.get("error", "Unknown error")
            messagebox.showerror("Login Failed", error_msg)
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="Login failed", fg='#e53e3e')
            return

        # Extract token and user data
        response_data = result.get("response", {})
        token = response_data.get("token")
        
        if not token:
            messagebox.showerror("Login Failed", "No authentication token received")
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="Login failed - no token", fg='#e53e3e')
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
            self.status_label.config(text="Login successful! Loading dashboard...", fg='#38a169')
            
        self.root.after(1000, lambda: self.app.handle_successful_login(self.app.current_user))