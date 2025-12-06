import threading
import time
from modules.windows_idle_detector import WindowsIdleDetector

class IdleMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
        self.idle_detector = WindowsIdleDetector(threshold_seconds=120)
        self.monitoring = False
        self.on_break = False
        self.break_start_time = 0
        
    def start_monitoring(self):
        """Start idle monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
            print("🔄 Idle monitor started")
    
    def stop_monitoring(self):
        """Stop idle monitoring"""
        self.monitoring = False
        print("🛑 Idle monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        print("🔄 Idle monitor running...")
        while self.monitoring:
            if self.app.monitor_idle_flag and not self.on_break:
                try:
                    idle_time = self.idle_detector.get_idle_time()

                    if idle_time > 120 and not self.on_break:
                        self.on_break = True
                        self.break_start_time = time.time()
                        print(f"⏸️ Break started (idle for {idle_time:.1f}s)")
                        
                        # Stop idle monitoring during break
                        self.app.monitor_idle_flag = False

                        # Stop screenshot capture
                        self.app.screenshot_manager.stop_screenshot_capture()
                        print("Screenshot capture Stopped during IDLE break")
                        
                        # Pause timer
                        self.app.dashboard_ui.pause_timer()
                        self.app.dashboard_ui.start_break_button.config(state='disabled')
                        self.app.dashboard_ui.stop_break_button.config(state='normal')
                        self.app.dashboard_ui.stop_work_button.config(state='disabled')  


                        
                        if self.app.AUTH_TOKEN:
                            data = {
                                "BreakType": "Custom", 
                                "Reason": "System Inactivity", 
                                "user": self.app.current_user
                            }
                            result = self.app.make_api_request("POST", "/EmployeeBreak/Start", data)
                            if result.get("status_code") == 401:
                                self.app.root.after(0, self.app.handle_token_expired)

                except Exception as e:
                    print(f"Idle monitor error: {e}")
            
            elif self.on_break:
                try:
                    idle_time = self.idle_detector.get_idle_time()
                    
                    if idle_time < 1:  
                        self.on_break = False
                        elapsed_break = int(time.time() - self.break_start_time)
                        print(f"▶️ Break ended (duration: {elapsed_break}s)")
                        
                        # Restart idle monitoring
                        self.app.monitor_idle_flag = True

                        # Start screenshot
                        self.app.screenshot_manager.start_screenshot_capture()
                        print("Restart the Screenshot capture after IDLE break")
                        
                        # Resume timer
                        self.app.dashboard_ui.resume_timer()
                        self.app.dashboard_ui.start_break_button.config(state='normal')
                        self.app.dashboard_ui.stop_break_button.config(state='disabled')
                        self.app.dashboard_ui.stop_work_button.config(state='normal')
                        
                        if self.app.AUTH_TOKEN:
                            result = self.app.make_api_request("POST", "/EmployeeBreak/End")
                            if result.get("status_code") == 401:
                                self.app.root.after(0, self.app.handle_token_expired)

                except Exception as e:
                    print(f"Idle monitor error: {e}")
            
            time.sleep(5)