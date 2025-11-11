import threading
import time
from pynput import keyboard

class KeyboardMonitor:
    def __init__(self, app_instance):
        self.app = app_instance
        self.currently_pressed = set()  
        self.active_tracking = {}  
        self.long_press_threshold = 60  
        self.stale_key_interval = 3  
        self.monitoring = False
        self.listener = None
        self.keyboard_break_active = False
        self.break_trigger_key = None
        self.last_cleanup_time = time.time()
        self.ignore_subsequent_keys = False  
        
        # Modifier keys mapping
        self.modifier_keys = {
            keyboard.Key.shift: 'Shift',
            keyboard.Key.shift_l: 'Shift',
            keyboard.Key.shift_r: 'Shift',
            keyboard.Key.ctrl: 'Ctrl',
            keyboard.Key.ctrl_l: 'Ctrl',
            keyboard.Key.ctrl_r: 'Ctrl',
            keyboard.Key.alt: 'Alt',
            keyboard.Key.alt_l: 'Alt',
            keyboard.Key.alt_r: 'Alt',
            keyboard.Key.cmd: 'Cmd',
            keyboard.Key.cmd_l: 'Cmd',
            keyboard.Key.cmd_r: 'Cmd'
        }
        
        # Start background cleanup thread
        self.cleanup_thread = threading.Thread(target=self._cleanup_stale_keys, daemon=True)
        self.cleanup_thread.start()
    
    def start_monitoring(self):
        """Start keyboard monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.listener = keyboard.Listener(on_press=self.on_key_press, on_release=self.on_key_release)
            self.listener.start()
            print("⌨️ Keyboard monitoring started (First Key Only Mode)")
    
    def stop_monitoring(self):
        """Stop keyboard monitoring"""
        if self.monitoring and self.listener:
            self.monitoring = False
            self.listener.stop()
            self._cleanup_all_threads()
            self.currently_pressed.clear()
            self.active_tracking.clear()
            self.keyboard_break_active = False
            self.break_trigger_key = None
            self.ignore_subsequent_keys = False
            print("⌨️ Keyboard monitoring stopped")
    
    def _cleanup_all_threads(self):
        """Clean up all active threads"""
        if self.active_tracking.get('long_press_thread'):
            self.active_tracking['long_press_thread'] = None
    
    def on_key_press(self, key):
        """Handle key press events - Only track first key in combination"""
        try:
            current_time = time.time()
            
            # Clean stale keys periodically
            if current_time - self.last_cleanup_time >= self.stale_key_interval:
                self._cleanup_stale_keys()
                self.last_cleanup_time = current_time
            
            
            self.currently_pressed.add(key)
            
            # If we're already tracking a key and break is not active, ignore subsequent keys
            if (self.active_tracking and 
                not self.active_tracking.get('long_press_triggered', False) and
                not self.keyboard_break_active):
                
                key_id = self._get_key_id(key)
                print(f"🚫 Ignoring subsequent key press: {key_id} (Already tracking first key)")
                return
            
            # If break is active, ignore all key presses
            if self.keyboard_break_active:
                key_id = self._get_key_id(key)
                
                return
            
            # Get key identifier
            key_id = self._get_key_id(key)
            
            # Skip problematic keys
            if self._is_problematic_key(key_id):
                print(f"🚫 Skipping problematic key: {key_id}")
                return
            
            # Start tracking this key (first key in combination)
            self.active_tracking = {
                'key_id': key_id,
                'key_obj': key,
                'press_time': current_time,
                'long_press_triggered': False,
                'is_modifier': key in self.modifier_keys,
                'long_press_thread': None
            }
            
            key_type = "Modifier" if key in self.modifier_keys else "Regular"
            print(f"🔑 Tracking FIRST key: {key_type} '{key_id}' at {current_time}")
            print(f"🔑 Currently pressed keys: {[self._get_key_id(k) for k in self.currently_pressed]}")
            
            # Start background thread to check for long press
            long_press_thread = threading.Thread(
                target=self._check_long_press, 
                args=(key_id, current_time), 
                daemon=True
            )
            self.active_tracking['long_press_thread'] = long_press_thread
            long_press_thread.start()
            print(f"⏰ Long press check started for: {key_id}")
            
        except Exception as e:
            print(f"Keyboard press monitoring error: {e}")
    
    def on_key_release(self, key):
        """Handle key release events"""
        try:
            key_id = self._get_key_id(key)
            
            # Remove key from currently pressed set
            if key in self.currently_pressed:
                self.currently_pressed.remove(key)
            
            print(f"🔑 Key released: {key_id}")
            print(f"🔑 Break active: {self.keyboard_break_active}")
            print(f"🔑 Trigger key: {self.break_trigger_key}")
            print(f"🔑 Remaining pressed keys: {[self._get_key_id(k) for k in self.currently_pressed]}")
            
            # If we're in a break AND this is the key that triggered the break
            if (self.keyboard_break_active and 
                self.break_trigger_key and 
                key_id == self.break_trigger_key):
                
                print(f"🎯 Break trigger key released: {key_id} - Ending break")
                self.end_keyboard_break()
                return
            
            # Also check if this key was the active tracking key
            if (self.active_tracking and 
                self.active_tracking.get('key_id') == key_id and
                self.active_tracking.get('long_press_triggered') and
                self.keyboard_break_active):
                
                print(f"🎯 Active tracking key released: {key_id} - Ending break")
                self.end_keyboard_break()
                return
            
           
            if (self.active_tracking and 
                self.active_tracking.get('key_id') == key_id and
                not self.keyboard_break_active):
                
                print(f"🔑 Active tracking key released: {key_id} - Clearing tracking")
                self._clear_active_tracking()
                
        except Exception as e:
            print(f"Keyboard release monitoring error: {e}")
    
    def _clear_active_tracking(self):
        """Clear the active tracking"""
        if self.active_tracking.get('long_press_thread'):
            self.active_tracking['long_press_thread'] = None
        self.active_tracking.clear()
        print("🧹 Active tracking cleared")
    
    def _get_key_id(self, key):
        """Get consistent key identifier"""
        try:
            # Handle modifier keys
            if key in self.modifier_keys:
                return self.modifier_keys[key]
            
            
            if hasattr(key, 'char') and key.char:
                return f"char_{key.char}"
            
           
            if hasattr(key, 'name') and key.name:
                return f"name_{key.name}"
            
            
            return f"key_{str(key).split('.')[-1]}"
            
        except Exception as e:
            return f"error_{hash(str(key)) % 10000}"
    
    def _is_problematic_key(self, key_id):
        """Check if key is problematic"""
        key_str = str(key_id).lower()
        
        # Virtual key codes
        if key_str.startswith('vkey_'):
            code = key_str[5:]
            if code in ['222', '65032', '0']:
                return True
        
        # Special/error keys
        if key_str.startswith('special_') or key_str.startswith('error_'):
            return True
            
        return False
    
    def _check_long_press(self, key_id, press_time):
        """Check if key is pressed long enough to trigger break"""
        try:
            print(f"⏰ Long press check: {key_id} for {self.long_press_threshold}s")
            
            
            time.sleep(self.long_press_threshold)
            
            print(f"⏰ Long press wakeup: {key_id}")
            
            # Double-check all conditions before starting break
            if not self._should_start_break(key_id, press_time):
                return
            
            # Mark this key as triggered long press
            self.active_tracking['long_press_triggered'] = True
            self.break_trigger_key = key_id
            print(f"✅ Long press confirmed: {key_id} - Starting break")
            self.start_keyboard_break(key_id)
                
        except Exception as e:
            print(f"Long press check error: {e}")
    
    def _should_start_break(self, key_id, press_time):
        """Check if all conditions are met to start break"""
        if not self.active_tracking or self.active_tracking.get('key_id') != key_id:
            print(f"❌ Break canceled: {key_id} not in active tracking")
            return False
        
        if self.active_tracking['press_time'] != press_time:
            print(f"❌ Break canceled: press time mismatch for {key_id}")
            return False
            
        if self.active_tracking['long_press_triggered']:
            print(f"❌ Break canceled: {key_id} already triggered")
            return False
            
        if not self.app.monitor_idle_flag:
            print(f"❌ Break canceled: idle monitoring disabled")
            return False
            
        if self.keyboard_break_active:
            print(f"❌ Break canceled: break already active")
            return False
            
        
        original_key = self.active_tracking.get('key_obj')
        if original_key not in self.currently_pressed:
            print(f"❌ Break canceled: key {key_id} no longer pressed")
            return False
            
        return True
    
    def _cleanup_stale_keys(self):
        """Remove stale tracking"""
        try:
            current_time = time.time()
            
            # If we have active tracking but the key is no longer pressed, clear it
            if (self.active_tracking and 
                not self.keyboard_break_active and
                self.active_tracking.get('key_obj') not in self.currently_pressed):
                
                key_id = self.active_tracking.get('key_id', 'unknown')
                print(f"🧹 Cleaning stale tracking for: {key_id}")
                self._clear_active_tracking()
                
        except Exception as e:
            print(f"Stale key cleanup error: {e}")
    
    def start_keyboard_break(self, key_id):
        """Start break due to long key press"""
        try:
            if self.keyboard_break_active:
                print(f"⚠️ Break already active, ignoring duplicate start for {key_id}")
                return
                
            self.keyboard_break_active = True
            self.break_trigger_key = key_id
            
            key_type = "Modifier" if self.active_tracking.get('is_modifier') else "Regular"
            
            print(f"⏸️ BREAK STARTED - {key_type} key: {key_id}")
            print(f"🎯 Break will end when '{key_id}' is released")
            
            
            self.app.root.after(0, self._stop_monitoring_during_break)
            
            # Call API in background
            threading.Thread(target=self._call_break_start_api, 
                           args=(key_id, key_type), daemon=True).start()
            
        except Exception as e:
            print(f"Start keyboard break error: {e}")
    
    def _stop_monitoring_during_break(self):
        """Stop monitoring in main thread"""
        try:
            self.app.monitor_idle_flag = False
            print("🛑 Idle monitor stopped")
            
            self.app.screenshot_manager.stop_screenshot_capture()
            print("📷 Screenshot capture stopped")
            
            self.app.dashboard_ui.pause_timer()
            print("⏱️ Timer paused")
        except Exception as e:
            print(f"Stop monitoring error: {e}")
    
    def _call_break_start_api(self, key_id, key_type):
        """Call break start API"""
        try:
            if self.app.AUTH_TOKEN:
                data = {
                    "BreakType": "Custom", 
                    "Reason": f"Long press detected on key '{key_id}' for {self.long_press_threshold} seconds",
                    "user": self.app.current_user
                }
                result = self.app.make_api_request("POST", "/EmployeeBreak/Start", data)
                if result and result.get("status_code") == 401:
                    self.app.root.after(0, self.app.handle_token_expired)
        except Exception as e:
            print(f"Break start API error: {e}")
    
    def end_keyboard_break(self):
        """End break due to key release"""
        if not self.keyboard_break_active:
            return
            
        print("▶️ Ending keyboard break...")
        self.keyboard_break_active = False
        
        # Clear trigger key and active tracking
        trigger_key = self.break_trigger_key
        self.break_trigger_key = None
        self._clear_active_tracking()
        self.currently_pressed.clear()  
        
        print("✅ Keyboard break ended")
        
        # Restart monitoring
        self.app.root.after(0, self._restart_monitoring_after_break)
        
        # Call API
        threading.Thread(target=self._call_break_end_api, daemon=True).start()
    
    def _restart_monitoring_after_break(self):
        """Restart monitoring after break"""
        try:
            self.app.monitor_idle_flag = True
            print("🔄 Idle monitor restarted")

            self.app.screenshot_manager.start_screenshot_capture()
            print('📷 Screenshot capture restarted')
            
            self.app.dashboard_ui.resume_timer()
            print("⏱️ Timer resumed")
        except Exception as e:
            print(f"Restart monitoring error: {e}")
    
    def _call_break_end_api(self):
        """Call break end API"""
        try:
            if self.app.AUTH_TOKEN:
                result = self.app.make_api_request("POST", "/EmployeeBreak/End")
                if result and result.get("status_code") == 401:
                    self.app.root.after(0, self.app.handle_token_expired)
        except Exception as e:
            print(f"Break end API error: {e}")

