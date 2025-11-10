import threading
from pynput import keyboard
import time

class KeyboardMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
        self.key_threshold = 60  # Minimum 60 seconds to trigger break
        self.key_pressed = set()
        self.key_start_time = {}
        self.monitoring = False
        self.listener = None
        self.keyboard_break_active = False
        self.break_start_time = None
        self.break_trigger_key = None
        self.break_end_on_release = True
        self.initial_press_time = None
        self.last_activity_time = time.time()

    def start_monitoring(self):
        """Start keyboard monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.listener = keyboard.Listener(on_press=self.on_key_press, on_release=self.on_key_release)
            self.listener.start()
            # Start activity monitor to clean up stale keys
            threading.Thread(target=self._activity_monitor, daemon=True).start()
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
            print("⌨️ Keyboard monitoring stopped")

    def on_key_press(self, key):
        """Handle key press events"""
        try:
            self.last_activity_time = time.time()
            key_char = self._get_key_representation(key)
            
            if key_char not in self.key_pressed:
                self.key_pressed.add(key_char)
                press_time = time.time()
                self.key_start_time[key_char] = press_time
                
                if not self.initial_press_time:
                    self.initial_press_time = press_time
                    print(f"🔑 Key pressed: {key_char} at {press_time:.1f}s")
                else:
                    print(f"🔑 Key pressed: {key_char}")

                # Start monitoring thread for key hold
                threading.Thread(target=self._monitor_key_hold, daemon=True, args=(key_char,)).start()
                
        except Exception as e:
            print(f"Keyboard monitoring error: {e}")

    def on_key_release(self, key):
        """Handle key release events"""
        try:
            self.last_activity_time = time.time()
            key_char = self._get_key_representation(key)
            
            if key_char in self.key_pressed:
                self.key_pressed.remove(key_char)
                if key_char in self.key_start_time:
                    del self.key_start_time[key_char]
                print(f"🔑 Key released: {key_char}")

                # If break is active and trigger key is released, end the break
                if (self.keyboard_break_active and 
                    self.break_trigger_key and 
                    key_char == self.break_trigger_key):
                    
                    current_time = time.time()
                    total_break_duration = current_time - self.initial_press_time
                    
                    print(f"🔑 Break trigger key released: {key_char}")
                    print(f"📊 Total break duration (press to release): {total_break_duration:.1f}s")
                    self.end_keyboard_break(total_break_duration)

                # Reset initial press time if all keys are released
                if not self.key_pressed:
                    self.initial_press_time = None
                    print("🔑 All keys released - reset initial press time")

        except Exception as e:
            print(f"Keyboard release monitoring error: {e}")

    def _get_key_representation(self, key):
        """Get consistent string representation of key"""
        try:
            # For character keys, use the actual character
            if hasattr(key, 'char') and key.char is not None:
                return f"'{key.char}'"
            
            # For special keys
            special_keys = {
                keyboard.Key.shift: "shift",
                keyboard.Key.shift_r: "shift_r", 
                keyboard.Key.ctrl: "ctrl",
                keyboard.Key.ctrl_r: "ctrl_r",
                keyboard.Key.alt: "alt",
                keyboard.Key.alt_r: "alt_r",
                keyboard.Key.cmd: "cmd",
                keyboard.Key.cmd_r: "cmd_r",
                keyboard.Key.space: "space",
                keyboard.Key.enter: "enter",
                keyboard.Key.backspace: "backspace",
                keyboard.Key.tab: "tab",
                keyboard.Key.esc: "esc",
                keyboard.Key.up: "up",
                keyboard.Key.down: "down", 
                keyboard.Key.left: "left",
                keyboard.Key.right: "right",
            }
            
            if key in special_keys:
                return special_keys[key]
            
            # For unknown keys, use name
            return str(key).replace("Key.", "")
            
        except Exception as e:
            print(f"Key representation error: {e}")
            return "unknown"

    def _activity_monitor(self):
        """Monitor for stale keys and clean them up"""
        while self.monitoring:
            try:
                current_time = time.time()
                
                # If no keys are physically pressed but we have tracked keys, clean them up
                if (self.key_pressed and 
                    not self.keyboard_break_active and 
                    current_time - self.last_activity_time > 2.0):  
                    
                    print(f"🔄 Cleaning up stale keys: {self.key_pressed}")
                    self.key_pressed.clear()
                    self.key_start_time.clear()
                    self.initial_press_time = None
                
                # If we have a break active but no trigger key is physically pressed, end break
                if (self.keyboard_break_active and 
                    self.break_trigger_key and 
                    self.break_trigger_key not in self.key_pressed and
                    current_time - self.break_start_time > 5.0):  

                    print(f"🔄 Break trigger key {self.break_trigger_key} not physically pressed, ending break")
                    total_break_duration = current_time - self.initial_press_time
                    self.end_keyboard_break(total_break_duration)
                
                time.sleep(1)  # Check every second
                
            except Exception as e:
                print(f"Activity monitor error: {e}")
                time.sleep(5)

    def _monitor_key_hold(self, key_char):
        """Monitor key hold duration and start break after 60 seconds"""
        start_time = self.key_start_time.get(key_char)
        if not start_time:
            return  
        
        while (key_char in self.key_pressed and 
               self.monitoring and 
               not self.keyboard_break_active):
            
            elapsed_time = time.time() - start_time

           
            if (elapsed_time >= self.key_threshold and 
                self.app.monitor_idle_flag and 
                key_char in self.key_pressed and
                self.initial_press_time is not None):
                
                # Final verification before starting break
                if key_char in self.key_pressed:
                    print(f"🔑 Key {key_char} held for {elapsed_time:.1f}s - starting break")
                    total_break_duration = time.time() - self.initial_press_time
                    self.start_keyboard_break(key_char, elapsed_time, total_break_duration)
                    break
            
            time.sleep(0.1)

    def start_keyboard_break(self, key_char, hold_duration, total_break_duration):
        """Start break due to key held for 60+ seconds"""
        if self.keyboard_break_active:
            return  
        
        self.keyboard_break_active = True
        self.break_start_time = time.time()
        self.break_trigger_key = key_char
        
        print(f"⏸️ Keyboard break started - Key {key_char} held for {hold_duration:.1f} seconds")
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
                "Reason": f"Key {key_char} held for {hold_duration:.1f} seconds",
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

        # Clear all tracking
        self.break_start_time = None
        self.break_trigger_key = None
        self.initial_press_time = None
        self.key_pressed.clear()
        self.key_start_time.clear()

