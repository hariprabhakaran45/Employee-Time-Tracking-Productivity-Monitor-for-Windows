import tkinter as tk
import threading
import os
import sys
from tkinter import messagebox
import pystray  
from PIL import Image, ImageDraw, ImageTk
import base64
from io import BytesIO
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import from modules
from modules.idle_monitor import IdleMonitor
from modules.keyboard_monitor import KeyboardMonitor
from modules.screenshot_manager import ScreenshotManager
from modules.web_sync import WebSyncManager
from ui.login_ui import LoginUI
from embedded_logo import get_embedded_logo
from embedded_logo1 import get_embedded_logo1

class ChinTamTimerApp:
    def __init__(self):
        self.root = ttk.Window(
            title="ChinTam - Employee Timer System", 
            themename="superhero", 
            size=(700, 700),
            
        )
       
        
        # Set fixed window size
        self.root.geometry("700x700")
        self.root.resizable(False, False)
       

        self.set_window_icon()

        

        # System tray variables
        self.tray_icon = None
        self.is_minimized_to_tray = False
        
        # API configuration
        self.api_url = "https://api.ction.in/api/v1"
        self.api_timeout = 120

        # Store logo images - initialize first
        self.logo_images = {}
        self.load_logo()
        
        # Load logo IMMEDIATELY before any UI
        self.load_logo()
        print(f"Logo images after loading: {self.logo_images}")

        # Initialize modules
        self.idle_monitor = IdleMonitor(self)
        self.keyboard_monitor = KeyboardMonitor(self)
        self.screenshot_manager = ScreenshotManager(self)
        self.web_sync = WebSyncManager(self)
        
        # Global variables
        self.AUTH_TOKEN = None
        self.current_user = None
        self.user_id = None
        self.timer_running = False
        self.monitor_idle_flag = False
        self.on_break = False
        self.start_time = 0
        self.elapsed_time = 0
        self.paused_time = 0
        self.work_started = False
        
        # Initialize UI AFTER logo is loaded
        self.login_ui = LoginUI(self.root, self)

        # Modify window protocol for minimize to tray
        self.root.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)
        self.root.bind("<Unmap>", self.on_window_minimize)

    def load_logo(self):
        """Load logo from embedded source"""
        try:
            print("🔄 Loading embedded logo...")
            embedded_logo = get_embedded_logo()
            if embedded_logo:
                print(f"✅ Embedded logo loaded, size: {embedded_logo.size}")
                if embedded_logo.mode != 'RGBA':
                    embedded_logo = embedded_logo.convert('RGBA')
                    print("✅ Converted logo to RGBA mode")
                # calculate logo
                original_width, original_height = embedded_logo.size
                original_ratio = original_width / original_height


                # Resize for login screen (larger) - maintain aspect ratio
                login_height = 110
                login_width = int(login_height * original_ratio)
                login_size = (login_width, login_height)
                login_logo = embedded_logo.resize(login_size, Image.Resampling.LANCZOS)
                self.logo_images['login'] = ImageTk.PhotoImage(login_logo)
                print("✅ Login logo created")
                
                # Resize for dashboard header (smaller)
                header_height = 50
                header_width = int(header_height * original_ratio)
                header_size = (header_width, header_height)
                header_logo = embedded_logo.resize(header_size, Image.Resampling.LANCZOS)
                self.logo_images['header'] = ImageTk.PhotoImage(header_logo)
                print("✅ Header logo created")
                
                print("✅ All logo images loaded successfully")
                return True
            else:
                print("❌ Embedded logo is None")
        except Exception as e:
            print(f"❌ Error loading embedded logo: {e}")
            import traceback
            traceback.print_exc()
        
        # If we get here, create fallback
        print("🔄 Creating fallback logo...")
        return self.create_fallback_logo()

    def create_fallback_logo(self):
        """Create fallback logo if embedded logo fails"""
        try:
            print("🔄 Creating fallback logo...")
            from PIL import ImageDraw
            
            # Create login size logo
            login_img = Image.new('RGB', (140, 110), color='#667eea')
            draw = ImageDraw.Draw(login_img)
            # Draw a simple clock
            draw.ellipse([20, 10, 120, 100], outline='white', width=4)
            draw.line([70, 55, 70, 30], fill='white', width=4)  
            draw.line([70, 55, 100, 55], fill='white', width=3) 
            self.logo_images['login'] = ImageTk.PhotoImage(login_img)
            print("✅ Fallback login logo created")
            
            # Create header size logo
            header_img = Image.new('RGB', (50, 50), color='#667eea')
            draw = ImageDraw.Draw(header_img)
            draw.ellipse([5, 5, 45, 45], outline='white', width=2)
            draw.line([25, 25, 25, 15], fill='white', width=2)
            draw.line([25, 25, 35, 25], fill='white', width=2)
            self.logo_images['header'] = ImageTk.PhotoImage(header_img)
            print("✅ Fallback header logo created")
            
            print("✅ Fallback logos created successfully")
            return True
        except Exception as e:
            print(f"❌ Error creating fallback logo: {e}")
            self.logo_images = {}
            return False

    def get_embedded_logo(self):
        """Get embedded logo for system tray"""
        try:
            return get_embedded_logo()
        except Exception as e:
            print(f"❌ Error getting embedded logo: {e}")
            return self.create_fallback_icon()
        
    def get_embedded_logo1(self):
        """Get embedded logo for system tray"""
        try:
            return get_embedded_logo1()
        except Exception as e:
            print(f"❌ Error getting embedded logo: {e}")
            return self.create_fallback_icon()

    def create_fallback_icon(self):
        """Create fallback icon for system tray"""
        try:
            tray_image = Image.new('RGB', (64, 64), color='#667eea')
            draw = ImageDraw.Draw(tray_image)
            draw.ellipse([12, 12, 52, 52], outline='white', width=3)
            draw.line([32, 32, 32, 20], fill='white', width=3)
            draw.line([32, 32, 44, 32], fill='white', width=3)
            return tray_image
        except Exception as e:
            print(f"❌ Error creating fallback icon: {e}")
            return Image.new('RGB', (32, 32), color='#667eea')

    def create_tray_icon(self):
        """Create system tray icon - works on any system"""
        try:
            # Get logo image (from embedded, file, or fallback)
            logo_image = self.get_embedded_logo1()
            
            # Resize for tray
            tray_size = (32, 32)
            tray_image = logo_image.resize(tray_size, Image.LANCZOS)
            
            # Create menu for tray icon
            menu = pystray.Menu(
                pystray.MenuItem("Show CTION", self.restore_from_tray),
            )
            
            self.tray_icon = pystray.Icon("chin_tam_timer", tray_image, "CTION", menu)
            print("✅ Tray icon created successfully")
            
        except Exception as e:
            print(f"❌ Error creating tray icon: {e}")
            # Ultimate fallback
            tray_image = self.create_fallback_icon().resize((32, 32), Image.LANCZOS)
            self.tray_icon = pystray.Icon("chin_tam_timer", tray_image, "CTION", 
                                        pystray.Menu(
                                            pystray.MenuItem("Show App", self.restore_from_tray),
                                        ))

    def minimize_to_tray(self, event=None):
        """Minimize the application to system tray"""
        if not self.is_minimized_to_tray:
            self.is_minimized_to_tray = True
            self.root.withdraw()  
            
            # Create tray icon if it doesn't exist
            if not self.tray_icon:
                self.create_tray_icon()
            
            # Start the tray icon in a separate thread
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
            
            print("📌 Application minimized to system tray")
    
    def on_window_minimize(self, event):
        """Handle window minimize event"""
        if self.root.state() == 'iconic':
            self.minimize_to_tray()
    
    def restore_from_tray(self, icon=None, item=None):
        """Restore the application from system tray"""
        if self.is_minimized_to_tray:
            self.is_minimized_to_tray = False
            self.root.deiconify()
            self.root.state('normal')
            self.root.lift()
            self.root.focus_force()
            
            if self.tray_icon:
                self.tray_icon.stop()
                self.tray_icon = None
            
            print("📌 Application restored from system tray")
    
    def cleanup_before_exit(self):
        """Clean up resources before exiting"""
        print("🛑 Cleaning up before exit...")
        
        if hasattr(self, 'idle_monitor'):
            self.idle_monitor.stop_monitoring()
        
        if hasattr(self, 'keyboard_monitor'):
            self.keyboard_monitor.stop_monitoring()
        
        if hasattr(self, 'screenshot_manager'):
            self.screenshot_manager.stop_screenshot_capture()
        
        if hasattr(self, 'web_sync'):
            self.web_sync.stop_sync()
        
    # Add all the missing methods that LoginUI expects
    def enable_close_button(self):  
        """Enable the close button functionality on login screen"""
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

    def disable_close_button(self):
        """Disable the close button functionality on dashboard"""
        self.root.protocol("WM_DELETE_WINDOW", self.do_nothing)

    def do_nothing(self):
        """Do nothing when close button is clicked on dashboard"""
        pass

    def get_current_year(self):
        """Get current year dynamically"""
        from datetime import datetime
        return datetime.now().year
    
    def set_window_icon(self):
        try:
            from embedded_logo import create_ico_file

            ico_path = create_ico_file()

            if ico_path and os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
                print("✅ Window icon set from embedded logo")

            else:
                print("❌ Could not create icon file, using default")

            
        except Exception as e:
            print(f"❌ Error setting window icon: {e}")

    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def make_api_request(self, method, endpoint, payload=None, headers=None):
        """API request method"""
        import requests
        url = f"{self.api_url}{endpoint}"
        
        if headers is None:
            headers = {}
        headers["Content-Type"] = "application/json"
        
        if self.AUTH_TOKEN:
            headers['Authorization'] = self.AUTH_TOKEN

        print(f"\n[API CALL] {method} -> {url}")
        if payload:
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

    def handle_token_expired(self):
        """Handle expired token"""
        from tkinter import messagebox
        messagebox.showwarning("Session Expired", "Your session has expired. Please login again.")
        self.return_to_login()

    def handle_successful_login(self, username):
        """Handle successful login and switch to dashboard"""
        # Disable close button on dashboard
        self.disable_close_button()
        
        # Import and setup dashboard UI
        from ui.dashboard_ui import DashboardUI
        self.dashboard_ui = DashboardUI(self.root, self)

        self.root.geometry("700x600")
        self.center_window()

        # start web sync
        self.web_sync.start_sync()
        print("🔗 Web sync started after login")

        self.root.after(2000, self.check_initial_work_status)  

    def check_initial_work_status(self):
        """Check if work is already running on web when app starts"""
        print("🔍 Checking initial work status from web...")
        if hasattr(self, 'web_sync'):
            self.web_sync.force_sync() 

    def start_web_sync(self):
        """start web syncronization"""
        if self.work_started:
            self.web_sync.start_sync()

    def start_work(self):
        """start work - call login time API"""
        pass

    def process_login_time_response(self, result):
        """Process LoginTime API response"""
        if result.get("success"):
            print("✅ LoginTime recorded successfully")
        else:
            error_msg = result.get("error", "Unknown error occurred")
            print(f"❌ LoginTime API Error: {error_msg}")
            messagebox.showerror("Start Work Failed", f"Failed to start work:\n\nError: {error_msg}")

    def stop_work(self):
        """stop work - call logouttime API and stop monitoring"""
        # Show work summary form
        if hasattr(self, 'dashboard_ui'):
            self.dashboard_ui.show_work_summary_form()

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
        """Process stop work response and reset work state"""
        if result.get("success"):
            pass
        else:
            error_msg = result.get("error", "Unknown error occurred")
            messagebox.showerror("stop work Error", f"Logout recorded but API call failed:\n\nError: {error_msg}")
        
        # Return to login screen regardless of API result
        self.reset_work_state()

    def reset_work_state(self):
        """reset all works"""
        self.work_started = False
        self.timer_running = False
        self.monitor_idle_flag = False

        #stop all monitoring
        self.idle_monitor.stop_monitoring()
        self.keyboard_monitor.stop_monitoring()
        self.screenshot_manager.stop_screenshot_capture()
        self.web_sync.stop_sync()

        #reset timer
        self.start_time = 0
        self.elapsed_time = 0
        self.paused_time = 0    

        #update ui to show work stopped
        if hasattr(self, 'dashboard_ui'):
            self.dashboard_ui.update_work_stopped_ui()

    def return_to_login(self):
        """Return to login screen"""

        #reset work stop
        self.reset_work_state()
        
        self.AUTH_TOKEN = None
        self.current_user = None
        self.user_id = None

        # Reset to login UI
        self.root.geometry("700x700")
        self.login_ui = LoginUI(self.root, self)
        self.center_window()

    def run(self):
        self.center_window()
        self.root.mainloop()

if __name__ == "__main__":
    app = ChinTamTimerApp()
    app.run()