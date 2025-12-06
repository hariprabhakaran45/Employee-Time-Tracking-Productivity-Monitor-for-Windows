import threading
import time
import requests
from datetime import datetime
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class WebSyncManager:
    def __init__(self, app_instance):
        self.app = app_instance
        self.sync_thread = None
        self.sync_running = False
        self.sync_interval = 1  
        self.last_break_status = None
        self.last_work_status = None
        self.last_sync_time = None

    def start_sync(self):
        """Start syncing with web dashboard"""
        if not self.sync_running:
            self.sync_running = True
            self.sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
            self.sync_thread.start()
            print("🔗 Web sync started - Monitoring web dashboard every 10 seconds")
            self.force_sync()

    def stop_sync(self):
        """Stop syncing with web dashboard"""
        self.sync_running = False
        print("🔗 Web sync stopped")

    def _sync_loop(self):
        """Main sync loop"""
        while self.sync_running:
            try:
                self.last_sync_time = datetime.now()
                # print(f"🔄 SYNC CHECK at {self.last_sync_time.strftime('%H:%M:%S')}")
                
                self.check_break_status()  # Check breaks FIRST
                self.check_work_status()
                
                for i in range(self.sync_interval):
                    if not self.sync_running:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                print(f"❌ Web sync error: {e}")
                time.sleep(10)

    def check_break_status(self):
        """Check if break status changed on web"""
        if not self.app.AUTH_TOKEN:
            print("❌ No auth token for break check")
            return

        try:
            # print("🎯 CHECKING BREAK STATUS...")
            result = self.app.make_api_request("GET", "/EmployeeBreak/TodayStatus")
            
            if result.get("success"):
                response_data = result.get("data", {})
                breaks_data = response_data.get("attendanceData", [])
                
                # print(f"📊 Found {len(breaks_data)} break records")
                
                # Check if there's any active break (BreakEnd is null means break is active)
                current_break_active = False
                active_break = None
                
                for break_record in breaks_data:
                    # print(f"  - Break ID: {break_record.get('Id')}, Start: {break_record.get('BreakStart')}, End: {break_record.get('BreakEnd')}")
                    if break_record.get("BreakEnd") is None:
                        current_break_active = True
                        active_break = break_record
                        print(f"🎯 ACTIVE BREAK FOUND: {active_break}")
                        break
                
                # print(f"🔍 WEB BREAK: {current_break_active}, LOCAL BREAK: {self.app.on_break}, LAST BREAK: {self.last_break_status}")
                
                # If break status changed
                if self.last_break_status != current_break_active:
                    print(f"🔄 BREAK STATUS CHANGED: {self.last_break_status} → {current_break_active}")
                    self.last_break_status = current_break_active
                    
                    if current_break_active and not self.app.on_break:
                        print("🚨 WEB BREAK DETECTED - STARTING BREAK IN APP")
                        self._handle_web_break_start(active_break or {})
                    elif not current_break_active and self.app.on_break:
                        print("🚨 WEB BREAK ENDED - STOPPING BREAK IN APP")
                        self._handle_web_break_end()
                else:
                    print("✅ Break status unchanged")
            else:
                print(f"❌ Break API failed: {result.get('error', 'Unknown error')}")
                        
        except Exception as e:
            print(f"❌ Break status check error: {e}")

    def check_work_status(self):
        """Check if work status changed on web"""
        if not self.app.AUTH_TOKEN:
            return

        try:
            result = self.app.make_api_request("GET", "/Attendance/TodayAttendanceStatus")
            
            if result.get("success"):
                response_data = result.get("data", {})
                attendance_data = response_data.get("attendanceData", [])
                
                # Check if there's active work (LogoutTime is null means work is active)
                current_work_active = False
                current_attendance = None
                
                for attendance in attendance_data:
                    if attendance.get("LogoutTime") is None:
                        current_work_active = True
                        current_attendance = attendance
                        break
                
                # If work status changed
                if self.last_work_status != current_work_active:
                    self.last_work_status = current_work_active
                    
                    if current_work_active and not self.app.work_started:
                        print("🔗 Web work start detected - starting work in app")
                        self._handle_web_work_start(current_attendance or {})
                    elif not current_work_active and self.app.work_started:
                        print("🔗 Web work stop detected - stopping work in app")
                        self._handle_web_work_stop({})
                        
        except Exception as e:
            print(f"❌ Work status check error: {e}")

    def _handle_web_break_start(self, break_data):
        """Handle break started from web"""
        print("🎯 EXECUTING WEB BREAK START...")
        
        # Stop idle monitoring during break
        self.app.monitor_idle_flag = False
        self.app.on_break = True

        # Stop screenshot during break
        self.app.screenshot_manager.stop_screenshot_capture()
        print("✅ Screenshot stopped for web break")
        
        # Pause timer via UI
        if hasattr(self.app, 'dashboard_ui'):
            self.app.dashboard_ui.pause_timer()
            print("✅ Timer paused for web break")
            
            # Update UI to show break active
            self.app.dashboard_ui.start_break_button.config(state='disabled')
            self.app.dashboard_ui.stop_break_button.config(state='normal')
            self.app.dashboard_ui.stop_work_button.config(state='disabled')
            print("✅ UI updated for web break")

        # Show BIG notification
        # try:
        #     import tkinter.messagebox as messagebox
        #     messagebox.showinfo("BREAK STARTED" , "Break Started"
        #                       )
        # except Exception as e:
        #     print(f"❌ Notification error: {e}")

        print("✅ BREAK START SYNCHRONIZED FROM WEB DASHBOARD")

    def _handle_web_break_end(self):
        """Handle break ended from web"""
        print("🎯 EXECUTING WEB BREAK END...")
        
        # Restart idle monitoring after break
        self.app.monitor_idle_flag = True
        self.app.on_break = False

        # Restart screenshot after break
        self.app.screenshot_manager.start_screenshot_capture()
        print("✅ Screenshot restarted after web break")
        
        # Resume timer via UI
        if hasattr(self.app, 'dashboard_ui'):
            self.app.dashboard_ui.resume_timer()
            print("✅ Timer resumed after web break")
            
            # Update UI to show break inactive
            self.app.dashboard_ui.start_break_button.config(state='normal')
            self.app.dashboard_ui.stop_break_button.config(state='disabled')
            self.app.dashboard_ui.stop_work_button.config(state='normal')
            print("✅ UI updated after web break")

        # Show BIG notification
        # try:
        #     import tkinter.messagebox as messagebox
        #     messagebox.showinfo("BREAK ENDED" , "Break ended"
        #                       )
        # except Exception as e:
        #     print(f"❌ Notification error: {e}")

        print("✅ BREAK END SYNCHRONIZED FROM WEB DASHBOARD")

    def _handle_web_work_start(self, work_data):
        """Handle work started from web"""
        if self.app.work_started:
            return
            
        print("🚀 Starting work from web synchronization...")
        
        # Start all monitoring modules
        self.app.work_started = True
        self.app.monitor_idle_flag = True
        self.app.timer_running = True
        self.app.start_time = time.time()

        # Start idle monitoring
        self.app.idle_monitor.start_monitoring()
        print("✅ Idle monitor started from web sync")

        # Start keyboard monitoring
        self.app.keyboard_monitor.start_monitoring()
        print("✅ Keyboard monitor started from web sync")

        # Start screenshot capture
        self.app.screenshot_manager.start_screenshot_capture()
        print("✅ Screenshot capture started from web sync")

        # Update UI to show work started
        if hasattr(self.app, 'dashboard_ui'):
            self.app.dashboard_ui.update_work_started_ui()

        print("✅ Work start synchronized from web dashboard")

    def _handle_web_work_stop(self, work_data):
        """Handle work stopped from web"""
        print("🛑 Stopping work from web synchronization...")
        
        # Stop all monitoring
        self.app.monitor_idle_flag = False
        self.app.work_started = False
        self.app.timer_running = False

        # Stop keyboard monitoring
        self.app.keyboard_monitor.stop_monitoring()
        print("✅ Keyboard monitoring stopped")

        # Stop screenshot
        self.app.screenshot_manager.stop_screenshot_capture()
        print("✅ Screenshot stopped")

        # Stop web sync
        self.stop_sync()

        # Update UI to show work stopped
        if hasattr(self.app, 'dashboard_ui'):
            self.app.dashboard_ui.update_work_stopped_ui()

        print("✅ Work stop synchronized from web dashboard")

    def force_sync(self):
        """Force immediate synchronization"""
        print("🔄 FORCING IMMEDIATE WEB SYNC...")
        self.check_break_status()
        self.check_work_status()

   

                
          
        