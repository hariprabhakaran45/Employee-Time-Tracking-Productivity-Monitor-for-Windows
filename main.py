import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import threading
import time
from datetime import datetime
import ctypes
import win32api
import jwt
from PIL import Image, ImageTk, ImageOps, ImageDraw
from pynput import keyboard  # Add this import for keyboard monitoring
import pyautogui    
import io
import base64
import sys
import os
import random

# Handle executable path for compiled version
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    application_path = sys._MEIPASS
else:
    # Running as script
    application_path = os.path.dirname(os.path.abspath(__file__))

AUTH_TOKEN = None

# -----------------------------
# Windows Idle Detector Class
# -----------------------------
class WindowsIdleDetector:
    def __init__(self, threshold_seconds=10):
        self.threshold = threshold_seconds

    def get_idle_time(self):
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        millis = win32api.GetTickCount() - lii.dwTime
        return millis / 1000

    def is_idle(self):
        return self.get_idle_time() > self.threshold
    

# -----------------------------
# Screenshot monitor
# -----------------------------
class screenshotmanager:
    def __init__(self,app_instance):
        self.app = app_instance
        self.screenshot_thread = None
        self.screenshot_running = False
        self.screenshot_interval = self.generate_random_interval()
        self.screenshot_count = 0
        self.screenshot_folder = os.path.join(application_path, "Screenshots")  

        self.create_screenshot_folder()
        
    def create_screenshot_folder(self):
        """Create the screenshot folder if it doesn't exist"""
        try:
            if not os.path.exists(self.screenshot_folder):
                os.makedirs(self.screenshot_folder)
                print(f"📁 Created screenshot folder: {self.screenshot_folder}")
            else:
                print(f"📁 Screenshot folder already exists: {self.screenshot_folder}")
        except Exception as e:
            print(f"❌ Error creating screenshot folder: {e}")

    def generate_random_interval(self):
        """Generate random interval between 5 to 15 minutes (300 to 900 seconds)"""
        return random.randint(300, 900)  # 5-15 minutes in seconds

    def start_screenshot_capture(self):
        """start automatic screenshot capture"""
        if not self.screenshot_running:
            self.screenshot_running = True
            self.screenshot_thread = threading.Thread(target=self._screenshot_loop, daemon=True)
            self.screenshot_thread.start()
            print(f"Screenshot capture started with first interval: {self.screenshot_interval} seconds")

    def stop_screenshot_capture(self):
        """Stop automatic screeenshot"""
        if self.screenshot_running:
            self.screenshot_running = False
            if self.screenshot_thread and self.screenshot_thread.is_alive():
                self.screenshot_thread.join(timeout=2)

            print("Screenshot capture stopped")

    def _screenshot_loop(self):
        """main loop for taking screenshot"""
        while self.screenshot_running:
            try:
                #check if we should take screenshot (timer running and not on break)
                if(self.app.timer_running and not self.app.on_break and not self.app.keyboard_monitor.keyboard_break_active):

                    self.take_screenshot()

                    self.screenshot_interval = self.generate_random_interval()
                    print(f"📸 Next screenshot in {self.screenshot_interval} seconds ({self.screenshot_interval//60} minutes)")

                     # Wait for the random interval
                wait_time = 0
                while wait_time < self.screenshot_interval and self.screenshot_running:
                    time.sleep(1)
                    wait_time += 1

            except Exception as e:
                print(f"screenshot error: {e}")
                time.sleep(60)



    def take_screenshot(self):
        """Take a single screenshot and save to folder with compression (50-100KB)"""
        try:
            # Take screenshot
            screenshot = pyautogui.screenshot()
            
            # Generate filename with timestamp and user info
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            username_clean = "".join(c for c in self.app.current_user if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"screenshot_{username_clean}_{timestamp}_{self.screenshot_count + 1:04d}.jpeg"
            filepath = os.path.join(self.screenshot_folder, filename)
            
            # Compress image to target size (50-100KB)
            self.compress_image(screenshot, filepath, target_size_kb=75)  # Target 75KB (middle of 50-100KB)
            
            self.screenshot_count += 1
            
            # Get actual file size for logging
            file_size_kb = os.path.getsize(filepath) / 1024
            print(f"📸 Screenshot #{self.screenshot_count} saved: {filename} ({file_size_kb:.1f} KB)")
            
            # # Optional: Also send to API if needed
            # try:
            #     # Read the compressed image for API
            #     with open(filepath, 'rb') as f:
            #         img_byte_arr = f.read()
                
            #     # Convert to base64 for API
            #     img_base64 = base64.b64encode(img_byte_arr).decode('utf-8')
                
            #     # Prepare data for API
            #     data = {
            #         "user": self.app.current_user,
            #         "timestamp": datetime.now().isoformat(),
            #         "imageData": img_base64,
            #         "imageFormat": "jpeg"
            #     }
                
            #     # Send to API
            #     result = self.app.make_api_request("POST", "/Screenshot/Capture", data)
                
            #     if result.get("success"):
            #         print(f"📸 Screenshot #{self.screenshot_count} also sent to API successfully")
            #     else:
            #         print(f"❌ Failed to send screenshot to API: {result.get('error', 'Unknown error')}")
                    
            # except Exception as api_error:
            #     print(f"API send error: {api_error}")
                
        except Exception as e:
            print(f"Screenshot capture error: {e}")

    def compress_image(self, image, filepath, target_size_kb=50, quality=70, step=10):
        """
        Compress jpeg image to target file size with more aggressive compression
        """
        try:
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])
                image = background
            
            min_quality = 20  # Lower minimum quality
            max_quality = 80  # Lower maximum quality
            
            best_quality = quality
            best_size = float('inf')
            
            # More aggressive quality reduction
            for current_quality in range(quality, min_quality - 1, -step):
                try:
                    temp_filepath = filepath + ".temp"
                    image.save(temp_filepath, "jpeg", optimize=True)
                    
                    current_size_kb = os.path.getsize(temp_filepath) / 1024
                    
                    # If within target range, use this setting
                    if current_size_kb <= target_size_kb:
                        best_quality = current_quality
                        best_size = current_size_kb
                        if os.path.exists(filepath):
                            os.remove(filepath)
                        os.rename(temp_filepath, filepath)
                        break
                        
                    # Keep track of best size
                    if current_size_kb < best_size:
                        best_quality = current_quality
                        best_size = current_size_kb
                        if os.path.exists(filepath):
                            os.remove(filepath)
                        os.rename(temp_filepath, filepath)
                    else:
                        if os.path.exists(temp_filepath):
                            os.remove(temp_filepath)
                            
                except Exception as e:
                    print(f"Compression attempt failed at quality {current_quality}: {e}")
                    if os.path.exists(temp_filepath):
                        os.remove(temp_filepath)
                    continue
            
            # If still too large, resize more aggressively
            final_size_kb = os.path.getsize(filepath) / 1024
            if final_size_kb > target_size_kb:
                self.resize_and_compress(image, filepath, target_size_kb)
                
        except Exception as e:
            print(f"Image compression error: {e}")
            # Final fallback with maximum compression
            image.save(filepath, "jpeg", optimize=True)


    def resize_and_compress(self, image, filepath, target_size_kb):
        """
        Resize image and compress to achieve target file size
        """
        try:
            width, height = image.size
            
            # Calculate target dimensions (reduce by 10% each step)
            scale_factor = 0.9
            current_scale = 1.0
            

            
            while current_scale > 0.5:  # Don't go below 50% of original size
                current_scale *= scale_factor
                new_width = int(width * current_scale)
                new_height = int(height * current_scale)
                
                # Resize image - FIXED: Use correct resampling method
                # Try different resampling methods for compatibility
                try:
                    # For newer PIL versions
                    resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                except AttributeError:
                    try:
                        # For older PIL versions
                        resized_image = image.resize((new_width, new_height), Image.LANCZOS)
                    except AttributeError:
                        # Fallback to basic resampling
                        resized_image = image.resize((new_width, new_height), Image.ANTIALIAS)
                
                # Try to save with compression
                resized_image.save(filepath, "jpeg", optimize=True)
                
                # Check if we're within target range
                current_size_kb = os.path.getsize(filepath) / 1024
                if current_size_kb <= target_size_kb * 1.2:
                    print(f"📏 Image resized to {new_width}x{new_height} to achieve target size")
                    break
                    
        except Exception as e:
            print(f"Resize and compress error: {e}")
            # Final fallback: save with maximum compression
            image.save(filepath, "jpeg", optimize=True)


        
        



# -----------------------------
# Keyboard Monitor Class
# -----------------------------
class KeyboardMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
        self.last_key = None
        self.key_count = 0
        self.key_threshold = 5  # Number of consecutive presses to trigger break
        self.monitoring = False
        self.listener = None
        self.keyboard_break_active = False
        
    def start_monitoring(self):
        """Start keyboard monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.listener = keyboard.Listener(on_press=self.on_key_press)
            self.listener.start()
            print("⌨️ Keyboard monitoring started")
    
    def stop_monitoring(self):
        """Stop keyboard monitoring"""
        if self.monitoring and self.listener:
            self.monitoring = False
            self.listener.stop()
            self.last_key = None
            self.key_count = 0
            self.keyboard_break_active = False
            print("⌨️ Keyboard monitoring stopped")
    
    def on_key_press(self, key):
        """Handle key press events"""
        try:
            # Get the key character if possible
            if hasattr(key, 'char') and key.char:
                current_key = key.char
            else:
                # For special keys like enter, shift, etc.
                current_key = str(key).split('.')[-1]
            
            
            # Check if same key is pressed consecutively
            if current_key == self.last_key:
                self.key_count += 1
                print(f"🔑 Same key pressed, count: {self.key_count} \n")
            else:
                # Different key pressed, reset counter
                self.last_key = current_key
                self.key_count = 1
                
                # If different key pressed and we were on break due to repeated keys, end break
                if self.keyboard_break_active:
                    print(f"🔑 Ending keyboard break - different key pressed \n")
                    self.end_keyboard_break()
            
            # Check if threshold reached for same key
            if (self.key_count >= self.key_threshold and 
                not self.keyboard_break_active and 
                self.app.monitor_idle_flag):
                print(f"🔑 Starting keyboard break - threshold reached")
                self.start_keyboard_break(current_key)
                
        except Exception as e:
            print(f"Keyboard monitoring error: {e}")
    
    def start_keyboard_break(self, key):
        """Start break due to repeated key presses"""
        self.keyboard_break_active = True
        
        print(f"⏸️ Keyboard break started - Key '{key}' pressed {self.key_count} times")
        
        # Stop idle monitoring during break
        self.app.monitor_idle_flag = False
        print("🛑 Idle monitor stopped during keyboard break")

        self.app.screenshot_manager.stop_screenshot_capture()
        print("Screenshot capture stopped during keyboard break")
        
        # Pause timer
        self.app.pause_timer()
        
        # Call BreakStart API using app's method
        if AUTH_TOKEN:
            data = {
                "BreakType": "Custom", 
                "Reason": f"You continuously pressed '{key}' key {self.key_count} times so system is inactive",
                "user": self.app.current_user
            }
            result = self.app.make_api_request("POST", "/EmployeeBreak/Start", data)
            if result.get("status_code") == 401:
                self.app.root.after(0, self.app.handle_token_expired)
    
    def end_keyboard_break(self):
        """End break due to different key press"""
        if not self.keyboard_break_active:
            return
            
        self.keyboard_break_active = False
        self.key_count = 0
        self.last_key = None
        
        print("▶️ Keyboard break ended - Different key pressed")
        
        # Restart idle monitoring after break
        self.app.monitor_idle_flag = True
        print("✅ Idle monitor restarted after keyboard break")

        #restart screenshot
        self.app.screenshot_manager.start_screenshot_capture()
        print('ReStart the screenshot Capture after keyboard Break')
        
        # Resume timer
        self.app.resume_timer()
        
        # Call BreakEnd API using app's method
        if AUTH_TOKEN:
            result = self.app.make_api_request("POST", "/EmployeeBreak/End")
            if result.get("status_code") == 401:
                self.app.root.after(0, self.app.handle_token_expired)

# -----------------------------
# Main Application
# -----------------------------
class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ChinTam - Employee Timer System")
        
        # Set fixed window size and disable maximize
        self.root.geometry("700x700")
        self.root.resizable(False, False)
        
        self.root.configure(bg='#f0f2f5')
        
        # Store logo images
        self.logo_images = {}
        
        # API configuration
        self.api_url = "https://api.ction.in/api/v1"
        self.api_timeout = 120

        # Authentication/session
        self.auth_token = None
        self.current_user = None
        self.user_id = None

        # Timer
        self.timer_running = False
        self.start_time = 0
        self.elapsed_time = 0
        self.paused_time = 0  # Track time when break starts

        # Break detection
        self.idle_detector = WindowsIdleDetector(threshold_seconds=120)
        self.on_break = False
        self.monitor_idle_flag = False
        self.break_start_time = 0
        
        # Keyboard monitor
        self.keyboard_monitor = KeyboardMonitor(self)

        #screenshot manager
        self.screenshot_manager = screenshotmanager(self)
        
        # Load logo
        self.load_logo()
        
        # Setup UI
        self.center_window()
        self.setup_login_ui()

    def disable_close_button(self):
        """Disable the close button functionality on dashboard"""
        self.root.protocol("WM_DELETE_WINDOW", self.do_nothing)

    def enable_close_button(self):
        """Enable the close button functionality on login screen"""
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

    def do_nothing(self):
        """Do nothing when close button is clicked on dashboard"""
        pass

    def get_current_year(self):
        """Get current year dynamically"""
        return datetime.now().year

    def load_logo(self):
        """Load and resize logo images for different uses"""
        try:
            # Load the logo file
            original_logo = Image.open("logo.png")

            original_width, original_height = original_logo.size
            print(f'Original Dimension: {original_width}x{original_height}')

            def high_quality_resize(image,target_size):
                return image.resize(target_size, Image.Resampling.LANCZOS)
            
            # Resize for login screen (larger)
            login_size = (140,110)
            
            login_logo = original_logo.resize(login_size, Image.Resampling.LANCZOS)
            self.logo_images['login'] = ImageTk.PhotoImage(login_logo)
           
            
            # Resize for dashboard header (smaller)
            header_size = (50,50)
            header_logo = original_logo.resize(header_size, Image.Resampling.LANCZOS)
            self.logo_images['header'] = ImageTk.PhotoImage(header_logo)
            
        except Exception as e:
            print(f"Logo loading error: {e}")
            # Fallback to text if logo can't be loaded
            self.logo_images = None

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    # -----------------------------
    # Enhanced API Request Method
    # -----------------------------
    def make_api_request(self, method, endpoint, payload=None, headers=None):
        """Handles all API calls with token support and better error handling."""
        global AUTH_TOKEN
        url = f"{self.api_url}{endpoint}"
        
        if headers is None:
            headers = {}
        headers["Content-Type"] = "application/json"
        
        if AUTH_TOKEN:
            headers['Authorization'] = AUTH_TOKEN

        print(f"\n[API CALL] {method} -> {url}")
        print(f"Payload: {payload}")

        try:
            response = requests.request(
                method, url, 
                json=payload, 
                headers=headers, 
                timeout=self.api_timeout
            )
            
            print(f"HTTP Status: {response.status_code}")
            
            if response.status_code == 401:
                print("🔴 Token rejected by server")
                return {
                    "success": False, 
                    "error": "Token expired or invalid", 
                    "status_code": 401
                }

            # Check if response is successful (2xx status code)
            if 200 <= response.status_code < 300:
                try:
                    result = response.json()
                    result["success"] = True
                    result["status_code"] = response.status_code
                    return result
                except ValueError:
                    return {
                        "success": True, 
                        "message": "Request successful",
                        "status_code": response.status_code
                    }
            else:
                try:
                    result = response.json()
                    result["success"] = False
                    result["status_code"] = response.status_code
                    return result
                except ValueError:
                    return {
                        "success": False, 
                        "error": f"HTTP {response.status_code}: {response.text}",
                        "status_code": response.status_code
                    }
                
        except requests.exceptions.RequestException as e:
            print(f"🔴 Request failed: {e}")
            return {"success": False, "error": str(e)}

    # -----------------------------
    # Modern Login UI
    # -----------------------------
    def setup_login_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        # Enable close button on login screen
        self.enable_close_button()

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
        if self.logo_images and 'login' in self.logo_images:
            logo_icon = tk.Label(logo_frame, image=self.logo_images['login'], 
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

        # Tagline - FIXED: Using proper hex color instead of RGBA
        tagline_label = tk.Label(logo_frame, text="Employee Timer System", 
                                font=('Arial', 12), fg='#e6e6ff', bg='#667eea')
        tagline_label.pack(pady=(8, 0))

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
        
        current_year = self.get_current_year()
        footer_label = tk.Label(footer_frame, 
                       text=f"© {current_year} ChinTam Technologies. All rights reserved.  CTion v1.0.0 | Released: Oct 22, 2025", 
                       font=('Arial', 9), fg='#a0aec0', bg='#f0f2f5')
        footer_label.pack(expand=True)

        # Bind Enter key to login
        self.email_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.company_entry.focus())
        self.company_entry.bind('<Return>', lambda e: self.login())

        # Set focus to email field
        self.email_entry.focus_set()

    def login(self):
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
            result = self.make_api_request("POST", "/Auth/EmployeeLogin", login_data)
            self.root.after(0, self.process_login_response, result)

        threading.Thread(target=thread_login, daemon=True).start()

    def process_login_response(self, result):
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
        global AUTH_TOKEN
        AUTH_TOKEN = token
        self.auth_token = token

        # Extract user data
        self.user_id = response_data.get("Id")
        self.current_user = f"{response_data.get('FirstName', '')} {response_data.get('LastName', '')}".strip()
        
        if not self.current_user:
            self.current_user = self.email_entry.get().strip()

        # Update status and proceed to dashboard
        if hasattr(self, 'status_label') and self.status_label.winfo_exists():
            self.status_label.config(text="Login successful! Loading dashboard...", fg='#38a169')
            
        self.root.after(1000, lambda: self.handle_successful_login(self.current_user))

    # -----------------------------
    # Modern Dashboard UI
    # -----------------------------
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

    def setup_dashboard_ui(self, username):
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

    # -----------------------------
    # Break Methods
    # -----------------------------
    def start_break_dialog(self):
        """Show break type selection dialog"""
        break_window = tk.Toplevel(self.root)
        break_window.title("Start Break")
        break_window.geometry("500x400")  # Increased height for reason field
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
        
        short_rb = tk.Radiobutton(break_types_frame, text="Short Break", variable=self.break_type_var, 
                    value="Short", font=('Arial', 10), bg='#f7fafc', 
                    command=self.toggle_reason_field)
        short_rb.pack(anchor='w')

        lunch_rb = tk.Radiobutton(break_types_frame, text="Lunch Break", variable=self.break_type_var, 
                    value="Lunch", font=('Arial', 10), bg='#f7fafc',
                    command=self.toggle_reason_field)
        lunch_rb.pack(anchor='w')
        
        custom_rb = tk.Radiobutton(break_types_frame, text="Custom Break", variable=self.break_type_var, 
                    value="Custom", font=('Arial', 10), bg='#f7fafc',
                    command=self.toggle_reason_field)
        custom_rb.pack(anchor='w')
        
        # Reason field (initially hidden)
        self.reason_frame = tk.Frame(main_frame, bg='#f7fafc')
        
        reason_label = tk.Label(self.reason_frame, text="Reason for Custom Break:*", font=('Arial', 11, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w')
        reason_label.pack(fill='x', pady=(0, 5))

        # Use Text widget for multi-line input
        self.reason_text = tk.Text(self.reason_frame, height=6, font=('Arial', 10), 
                            bg='white', relief='solid', bd=1, wrap='word')
        self.reason_text.pack(fill='x', pady=(0, 0))

        # Scrollbar for the text area
        scrollbar = tk.Scrollbar(self.reason_frame, command=self.reason_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.reason_text.config(yscrollcommand=scrollbar.set)

        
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
        self.monitor_idle_flag = False
        print("🛑 Idle monitor stopped during break")

        # stop screenshot during break
        self.screenshot_manager.stop_screenshot_capture()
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
                "user": self.current_user
            }
            result = self.make_api_request("POST", "/EmployeeBreak/Start", data)
            self.root.after(0, lambda: self.process_break_response(result, "BreakStart"))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def stop_break(self):
        """Stop break and call API"""
        # Restart idle monitoring after break
        self.monitor_idle_flag = True
        print("✅ Idle monitor restarted after break")

        #restart the screenshot capture
        self.screenshot_manager.start_screenshot_capture()
        print("Restart the screenshot capture after break")
        
        # Resume timer
        self.resume_timer()
        
        # Update UI
        self.start_break_button.config(state='normal', bg='#ed8936')
        self.stop_break_button.config(state='disabled', bg='#a0aec0')
        
        # Call BreakEnd API
        def thread_call():
            print("▶️ Calling BreakEnd API")
            result = self.make_api_request("POST", "/EmployeeBreak/End")
            self.root.after(0, lambda: self.process_break_response(result, "BreakEnd"))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_break_response(self, result, api_name):
        """Process break API response"""
        if result.get("success"):
            messagebox.showinfo("Success", f"{api_name} recorded successfully!")
        else:
            error_msg = result.get("error", "Unknown error occurred")
            messagebox.showerror("API Error", f"Failed to record {api_name}:\n\nError: {error_msg}")

    # -----------------------------
    # Timer Control Methods
    # -----------------------------
    def pause_timer(self):
        """Pause the timer when break starts"""
        if self.timer_running:
            self.timer_running = False
            self.paused_time = time.time() - self.start_time
            print(f"⏸️ Timer paused at {self.paused_time:.0f} seconds")

    def resume_timer(self):
        """Resume the timer when break ends"""
        if not self.timer_running:
            self.timer_running = True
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

    # -----------------------------
    # Idle Monitoring System
    # -----------------------------
    def monitor_idle(self):
        """Monitor system idle time and automatically trigger breaks"""
        print("🔄 Idle monitor running...")
        while True:
            if self.monitor_idle_flag and not self.on_break:
                try:
                    idle_time = self.idle_detector.get_idle_time()

                    if idle_time > 120 and not self.on_break:
                        self.on_break = True
                        self.break_start_time = time.time()
                        print(f"⏸️ Break started (idle for {idle_time:.1f}s)")
                        
                        # Stop idle monitoring during break
                        self.monitor_idle_flag = False

                        #stop the screenshot capture
                        self.screenshot_manager.stop_screenshot_capture()
                        print("Screenshot capture Stopped during IDLE break")
                        
                        # Pause timer
                        self.pause_timer()
                        
                        if AUTH_TOKEN:
                            data = {
                                "BreakType": "Custom", 
                                "Reason": "System Inactivity", 
                                "user": self.current_user
                            }
                            result = self.make_api_request("POST", "/EmployeeBreak/Start", data)
                            if result.get("status_code") == 401:
                                self.root.after(0, self.handle_token_expired)

                except Exception as e:
                    print(f"Idle monitor error: {e}")
            
            elif self.on_break:
                try:
                    idle_time = self.idle_detector.get_idle_time()
                    
                    if idle_time < 1:  # User became active
                        self.on_break = False
                        elapsed_break = int(time.time() - self.break_start_time)
                        print(f"▶️ Break ended (duration: {elapsed_break}s)")
                        
                        # Restart idle monitoring
                        self.monitor_idle_flag = True

                        #start the screenshot
                        self.screenshot_manager.start_screenshot_capture()
                        print("Restart the Screenshot capture after IDLE break")
                        
                        # Resume timer
                        self.resume_timer()
                        
                        if AUTH_TOKEN:
                            result = self.make_api_request("POST", "/EmployeeBreak/End")
                            if result.get("status_code") == 401:
                                self.root.after(0, self.handle_token_expired)

                except Exception as e:
                    print(f"Idle monitor error: {e}")
            
            time.sleep(5)

    def show_logout_form(self):
        """Show form for Tasks, Achievements, and Concerns before calling LogoutTime"""
       
        
        form_window = tk.Toplevel(self.root)
        form_window.title("Work Summary - Logout")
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
        
        subheader_label = tk.Label(header_frame, text="Please provide your work summary before logging out", 
                                  font=('Arial', 12), fg='#e6e6ff', bg='#667eea')
        subheader_label.pack(pady=(0, 10))
        
        # Main form container
        main_frame = tk.Frame(form_window, bg='#f7fafc', padx=30, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Tasks Completed
        tk.Label(main_frame, text="Tasks Completed:*", font=('Arial', 12, 'bold'), 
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
        tk.Label(main_frame, text="Concerns/Challenges:*", font=('Arial', 12, 'bold'), 
                fg='#2d3748', bg='#f7fafc', anchor='w').pack(fill='x', pady=(0, 8))
        
        concerns_frame = tk.Frame(main_frame, bg='#f7fafc')
        concerns_frame.pack(fill='x', pady=(0, 30))
        
        self.concerns_text = tk.Text(concerns_frame, height=4, font=('Arial', 11), 
                                    bg='white', relief='solid', bd=1, wrap='word')
        self.concerns_text.pack(fill='x', pady=(0, 0))
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='#f7fafc')
        button_frame.pack(fill='x', pady=10)
        
        def submit_logout():

                # Stop idle monitoring when logging out
            self.monitor_idle_flag = False
            print("🛑 Idle monitor stopped for logout")
            
            # Stop keyboard monitoring
            self.keyboard_monitor.stop_monitoring()

            #stop the screenshot
            self.screenshot_manager.stop_screenshot_capture()
            print("Screenshot capture stopped for logout")


            tasks = self.tasks_text.get("1.0", tk.END).strip()
            achievements = self.achievements_text.get("1.0", tk.END).strip()
            concerns = self.concerns_text.get("1.0", tk.END).strip()
            
            if not tasks or not achievements or not concerns:
                messagebox.showwarning("Input Required", "Please fill in all fields before logging out.")
                return
                
            form_window.destroy()
            self.call_logout_time(tasks, achievements, concerns)
        
        submit_btn = tk.Button(button_frame, text="SUBMIT & LOGOUT", 
                              font=('Arial', 12, 'bold'), bg='#e53e3e', fg='white',
                              relief='flat', command=submit_logout, cursor='hand2',
                              bd=0, height=2)
        submit_btn.pack(side='left', padx=(0, 10), ipadx=20, ipady=8)
        submit_btn.configure(activebackground='#c53030', activeforeground='white')
        
        cancel_btn = tk.Button(button_frame, text="CANCEL", 
                              font=('Arial', 12, 'bold'), bg='#a0aec0', fg='white',
                              relief='flat', command=form_window.destroy, cursor='hand2',
                              bd=0, height=2)
        cancel_btn.pack(side='left', ipadx=20, ipady=8)
        cancel_btn.configure(activebackground='#718096', activeforeground='white')

    # -----------------------------
    # API Methods
    # -----------------------------
    def call_login_time(self):
        """Call LoginTime API after successful login"""
        def thread_call():
            print("🔐 Calling LoginTime API")
            data = {
                "user": self.current_user
            }
            result = self.make_api_request("POST", "/Attendance/LoginTime", data)
            self.root.after(0, lambda: self.process_login_time_response(result))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_login_time_response(self, result):
        """Process LoginTime API response"""
        if result.get("success"):
            print("✅ LoginTime recorded successfully")
        else:
            error_msg = result.get("error", "Unknown error occurred")
            print(f"❌ LoginTime API Error: {error_msg}")

    def call_logout_time(self, tasks, achievements, concerns):
        """Call LogoutTime API with work summary"""
        def thread_call():
            print("🚪 Calling LogoutTime API")
            data = {
                "Tasks": tasks,
                "Achievements": achievements,
                "Concerns": concerns,
                "user": self.current_user
            }
            result = self.make_api_request("POST", "/Attendance/LogoutTime", data)
            self.root.after(0, lambda: self.process_logout_response(result))
        
        threading.Thread(target=thread_call, daemon=True).start()

    def process_logout_response(self, result):
        """Process logout response and return to login screen"""
        if result.get("success"):
            messagebox.showinfo("Success", "Logout successful! Work summary recorded.")
        else:
            error_msg = result.get("error", "Unknown error occurred")
            messagebox.showerror("Logout Error", f"Logout recorded but API call failed:\n\nError: {error_msg}")
        
        # Return to login screen regardless of API result
        self.return_to_login()

    def handle_token_expired(self):
        """Handle expired token by returning to login"""
        messagebox.showwarning("Session Expired", "Your session has expired. Please login again.")
        self.return_to_login()

    def return_to_login(self):
        """Return to login screen"""
        global AUTH_TOKEN
        AUTH_TOKEN = None
        self.auth_token = None
        self.current_user = None
        self.user_id = None
        self.timer_running = False
        self.monitor_idle_flag = False
        
        # Stop keyboard monitoring
        self.keyboard_monitor.stop_monitoring()

        # stop the screenshot
        self.screenshot_manager.stop_screenshot_capture()
        
        # Reset window size and setup login UI
        self.root.geometry("700x700")
        self.setup_login_ui()
        self.center_window()

# -----------------------------
# Application Entry Point
# -----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()