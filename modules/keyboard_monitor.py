import threading
from pynput import keyboard
import time

class KeyboardMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
       
        self.key_threshold = 10  # Minimum 10 seconds to trigger break
        self.key_pressed = set()
        self.key_start_time = {}
        self.monitoring = False
        self.listener = None
        self.keyboard_break_active = False
        self.break_start_time = None
        self.break_trigger_key = None
        self.break_end_on_release = True
        self.initial_press_time = None
        self.break_end_timer = None
        

        
    def start_monitoring(self):
        """Start keyboard monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.listener = keyboard.Listener(on_press=self.on_key_press, on_release = self.on_key_release)
            self.listener.start()
            print("⌨️ Keyboard monitoring started")
    
    def stop_monitoring(self):
        """Stop keyboard monitoring"""
        if self.monitoring and self.listener:
            self.monitoring = False
            self.listener.stop()
            self.keyboard_break_active = False
            self.key_pressed.clear()
            self.key_start_time.clear()
            self.break_start_time = None
            self.break_trigger_key = None
            self.initial_press_time = None

            if self.break_end_timer:
                self.break_end_timer.cancel()
            self.break_end_timer = None

            print("⌨️ Keyboard monitoring stopped")
    
    def on_key_press(self, key):
        """Handle key press events"""
        try:
            if key not in self.key_pressed:
                self.key_pressed.add(key)
                press_time = time.time()
                self.key_start_time[key] = press_time
                
                if not self.initial_press_time:
                    self.initial_press_time = press_time
                    print(f"🔑 Key pressed: {key} at {press_time:.1f}s")

                else:
                    print(f"🔑 Key pressed: {key}")

                # Start monitoring thread for key hold
                threading.Thread(target=self._monitor_key_hold, daemon=True, args=(key,)).start()
                
        except Exception as e:
            print(f"Keyboard monitoring error: {e}")

    def on_key_release(self, key):
        try:
            if key in self.key_pressed:
                if key in self.key_pressed:
                    self.key_pressed.remove(key)
                if key in self.key_start_time:
                    del self.key_start_time[key]
                print(f"🔑 Key released: {key}")

                # If break is active and trigger key is released, end the break
                if (self.keyboard_break_active and key == self.break_trigger_key):
                    current_time = time.time()
                    total_break_duration = current_time - self.initial_press_time
                    
                    print(f"🔑 Break trigger key released: {key}")
                    print(f"📊 Total break duration (press to release): {total_break_duration:.1f}s")
                    self.end_keyboard_break(total_break_duration)

        except Exception as e:
            print(f"Keyboard release monitoring error: {e}")

    def _monitor_key_hold(self, key):
        """Monitor key hold duration and start break after 10 seconds"""
        start_time = self.key_start_time.get(key)
        if not start_time:
            return  
        
        while (key in self.key_pressed and self.monitoring and not self.keyboard_break_active):
            elapsed_time = time.time() - start_time

            # Start break only after 10 seconds of continuous key press
            if (elapsed_time >= self.key_threshold and self.app.monitor_idle_flag and key in self.key_pressed):
                print(f"🔑 Key '{key}' held for {elapsed_time:.1f}s - starting break")
                # Calculate total break duration (from initial press to now)
                total_break_duration = time.time() - self.initial_press_time
                self.start_keyboard_break(key, elapsed_time, total_break_duration)
                break
            time.sleep(0.1)

    def start_keyboard_break(self, key, hold_duration, total_break_duration):
        """Start break due to key held for 10+ seconds"""
        if self.keyboard_break_active:
            return  
        
        self.keyboard_break_active = True
        self.break_start_time = time.time()
        self.break_trigger_key = key
        
        print(f"⏸️ Keyboard break started - Key '{key}' held for {hold_duration:.1f} seconds")
        print(f"📊 Total duration since key press: {total_break_duration:.1f}s")
        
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
                "Reason": f"Key '{key}' held for {hold_duration:.1f} seconds" ,
                "user": self.app.current_user
            }
            result = self.app.make_api_request("POST", "/EmployeeBreak/Start", data)
            if result.get("status_code") == 401:
                self.app.root.after(0, self.app.handle_token_expired)
    
    def end_keyboard_break(self, total_break_duration):
        """End break when trigger key is released"""
        if not self.keyboard_break_active:
            return
        
        self.keyboard_break_active = False
        ended_key = self.break_trigger_key
       
        print(f"▶️ Keyboard break ended")
        print(f"🔑 Break ended by: {ended_key}")
        print(f"📊 Final break duration: {total_break_duration:.1f}s")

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

        self.break_start_time = None
        self.break_trigger_key = None
        self.initial_press_time = None