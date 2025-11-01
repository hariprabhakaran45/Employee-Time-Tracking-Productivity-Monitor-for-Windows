import tkinter as tk
import threading
import os
import sys
from tkinter import messagebox

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import from modules
from modules.idle_monitor import IdleMonitor
from modules.keyboard_monitor import KeyboardMonitor
from modules.screenshot_manager import ScreenshotManager
from modules.web_sync import WebSyncManager
from ui.login_ui import LoginUI

class ChinTamTimerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ChinTam - Employee Timer System")
        
        # Set fixed window size
        self.root.geometry("700x700")
        self.root.resizable(False, False)
        self.root.configure(bg='#f0f2f5')
        
        # API configuration
        self.api_url = "https://api.ction.in/api/v1"
        self.api_timeout = 120

        # Store logo images
        self.logo_images = {}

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
        
        # Initialize UI
        self.login_ui = LoginUI(self.root, self)
        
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
        
        # # Call LoginTime API immediately after successful login
        # self.call_login_time()
        
        # Start idle monitoring immediately after login
        # self.monitor_idle_flag = True
        # self.idle_monitor.start_monitoring()
        # print("✅ Idle monitor started after login")
        
        # # Start keyboard monitoring
        # self.keyboard_monitor.start_monitoring()

        # # Start screenshot manager
        # self.screenshot_manager.start_screenshot_capture()
        # print("Screenshot Capture start after login")

        # start web sync
        # self.root.after(2000, self.start_web_sync)

        # Import and setup dashboard UI
        from ui.dashboard_ui import DashboardUI
        self.dashboard_ui = DashboardUI(self.root, self)

        self.root.geometry("700x700")
        self.center_window()

        # start web sync
        self.web_sync.start_sync()
        print("🔗 Web sync started after login")

        self.root.after(2000, self.check_initial_work_status)  # Check after 2 seconds

    def check_initial_work_status(self):
        """Check if work is already running on web when app starts"""
        print("🔍 Checking initial work status from web...")
        if hasattr(self, 'web_sync'):
            self.web_sync.force_sync()  # Force immediate synchronization

    def start_web_sync(self):

        """start web syncronization"""
        if self.work_started:
            self.web_sync.start_sync()


    def start_work(self):
        """start work - call login time API"""
        pass

    # def call_login_time(self):
    #     """Call LoginTime API after successful login"""
    #     def thread_call():
    #         print("🔐 Calling LoginTime API")
    #         data = {
    #             "user": self.current_user
    #         }
    #         result = self.make_api_request("POST", "/Attendance/LoginTime", data)
    #         self.root.after(0, lambda: self.process_login_time_response(result))
        
    #     threading.Thread(target=thread_call, daemon=True).start()

    def process_login_time_response(self, result):
        """Process LoginTime API response"""
        if result.get("success"):
            print("✅ LoginTime recorded successfully")
            # #start monitoring
            # self.work_started = True
            # self.monitor_idle_flag = True

            # #start idle monitor
            # self.idle_monitor.start_monitoring()
            # print("✅ idle Mnitor started after work start")

            # #start keyboard monitor
            # self.keyboard_monitor.start_monitoring()
            # print("✅ keyboard monitor start after work start")

            # #start screenshot
            # self.screenshot_manager.start_screenshot_capture()
            # print("✅ screenshot manager start after work")

            # if hasattr(self, 'dashboard_ui') and self.dashboard_ui:
            #     self.dashboard_ui.update_work_started_ui()
            # else:
            #     print("⚠️ Dashboard UI not available, starting timer directly")
            #     # Start timer directly if dashboard_ui is not available
            #     self.start_time = time.time()
            #     self.timer_running = True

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
            messagebox.showinfo("Success", "Work stopped successful! Work summary recorded.")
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

        # self.timer_running = False
        # self.monitor_idle_flag = False
        
        # # Stop monitoring
        # self.keyboard_monitor.stop_monitoring()
        # self.screenshot_manager.stop_screenshot_capture()
        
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