import threading
from pynput import keyboard

class KeyboardMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
        self.last_key = None
        self.key_count = 0
        self.key_threshold = 5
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
            if hasattr(key, 'char') and key.char:
                current_key = key.char
            else:
                current_key = str(key).split('.')[-1]
            
            # Check if same key is pressed consecutively
            if current_key == self.last_key:
                self.key_count += 1
                print(f"🔑 Same key pressed, count: {self.key_count} \n")
            else:
                self.last_key = current_key
                self.key_count = 1
                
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
        self.app.dashboard_ui.pause_timer()
        
        # Call BreakStart API
        if self.app.AUTH_TOKEN:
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

        # Restart screenshot
        self.app.screenshot_manager.start_screenshot_capture()
        print('ReStart the screenshot Capture after keyboard Break')
        
        # Resume timer
        self.app.dashboard_ui.resume_timer()
        
        # Call BreakEnd API
        if self.app.AUTH_TOKEN:
            result = self.app.make_api_request("POST", "/EmployeeBreak/End")
            if result.get("status_code") == 401:
                self.app.root.after(0, self.app.handle_token_expired)