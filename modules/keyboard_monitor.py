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
            print("⌨️ Keyboard monitoring started (Smart Filtering Mode)")
    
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
            print("⌨️ Keyboard monitoring stopped")
    
    def _cleanup_all_threads(self):
        """Clean up all active threads"""
        if self.active_tracking.get('long_press_thread'):
            self.active_tracking['long_press_thread'] = None
    
    def on_key_press(self, key):
        """Handle key press events with comprehensive filtering"""
        try:
            current_time = time.time()
            
            # Clean stale keys periodically
            if current_time - self.last_cleanup_time >= self.stale_key_interval:
                self._cleanup_stale_keys()
                self.last_cleanup_time = current_time
            
            # Add key to currently pressed set
            self.currently_pressed.add(key)
            
            # Get key identifier
            key_id = self._get_key_id(key)
            
            print(f"🎹 RAW PRESS: {key} -> {key_id}")
            
            # COMPREHENSIVE FILTERING - Skip if any condition matches
            if self._should_skip_key(key, key_id):
                return
            
        
            if (self.active_tracking and 
                not self.active_tracking.get('long_press_triggered', False) and
                not self.keyboard_break_active):
                
                print(f"🚫 Ignoring subsequent key: {key_id} (Already tracking {self.active_tracking.get('key_id')})")
                return
            
            # If break is active, ignore all key presses
            if self.keyboard_break_active:
                print(f"⏸️ Break active, ignoring: {key_id}")
                return
            
            # Start tracking this key (first VALID key in combination)
            self.active_tracking = {
                'key_id': key_id,
                'key_obj': key,
                'press_time': current_time,
                'long_press_triggered': False,
                'is_modifier': key in self.modifier_keys,
                'long_press_thread': None
            }
            
            key_type = "Modifier" if key in self.modifier_keys else "Regular"
            print(f"🔑 Tracking key: {key_type} '{key_id}'")
            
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
    
    def _should_skip_key(self, key, key_id):
        """Comprehensive key filtering - returns True if key should be skipped"""
        key_str = str(key_id)
        
        # 1. Skip ALL control characters (ASCII 0-31, 127)
        if self._is_control_character(key, key_id):
            print(f"🚫 Skipping control character: {key_id}")
            return True
        
        # 2. Skip modifier-generated characters (when modifiers are pressed)
        if self._is_modifier_generated(key, key_id):
            print(f"🚫 Skipping modifier-generated: {key_id}")
            return True
        
        # 3. Skip virtual key codes and special system keys
        if self._is_system_key(key, key_id):
            print(f"🚫 Skipping system key: {key_id}")
            return True
        
        # 4. Skip non-printable and special Unicode characters
        if self._is_special_unicode(key_id):
            print(f"🚫 Skipping special Unicode: {key_id}")
            return True
        
        # 5. Skip keys that are part of complex combinations
        if self._is_complex_combination(key_id):
            print(f"🚫 Skipping complex combination: {key_id}")
            return True
        
        return False
    
    def _is_control_character(self, key, key_id):
        """Check if key is a control character"""
        if hasattr(key, 'char') and key.char:
            char_code = ord(key.char)
            # ASCII control characters (0-31, 127) and C1 controls (128-159)
            if char_code <= 31 or char_code == 127 or (128 <= char_code <= 159):
                return True
        
        # Also check key_id string for control patterns
        key_str = str(key_id)
        if 'control_' in key_str or 'char_\\u00' in key_str:
            return True
            
        return False
    
    def _is_modifier_generated(self, key, key_id):
        """Check if key is generated by modifier combinations"""
        # If modifiers are currently pressed and this is a character key
        if (hasattr(key, 'char') and key.char and
            any(mod in self.currently_pressed for mod in self.modifier_keys)):
            return True
        
        # Specific patterns for modifier combinations
        key_str = str(key_id)
        modifier_patterns = ['char_‼', 'char_↑', 'char_↓', 'char_→', 'char_←', 'char_↨', 'char_☺']
        if any(pattern in key_str for pattern in modifier_patterns):
            return True
            
        return False
    
    def _is_system_key(self, key, key_id):
        """Check if key is a system/virtual key"""
        key_str = str(key_id)
        
        # Virtual key codes
        if key_str.startswith('vkey_'):
            return True
        
        # Special system keys
        system_patterns = ['key_<222>', 'key_<65032>', 'key_<0>', 'key_none', 'key_unknown']
        if any(pattern in key_str for pattern in system_patterns):
            return True
        
        # IME and language keys
        ime_patterns = ['ime', 'kana', 'hanja', 'kanji', 'lang']
        if any(pattern in key_str for pattern in ime_patterns):
            return True
            
        return False
    
    def _is_special_unicode(self, key_id):
        """Check for special Unicode characters"""
        key_str = str(key_id)
        
        if not key_str.startswith('char_'):
            return False
            
        # Extract the character part
        if len(key_str) > 5:
            char_part = key_str[5:]
            if char_part:
                # Skip if it's a single special character (not alphanumeric)
                if len(char_part) == 1 and not char_part.isalnum() and not char_part.isspace():
                    special_chars = '!@#$%^&*()_+-=[]{}|;:,.<>?/`~"\'\\'
                    if char_part in special_chars:
                        return False  # Allow common punctuation
                    return True  # Block other special characters
                
                # Skip if it contains Unicode symbols
                if any(ord(c) > 127 for c in char_part):
                    common_allowed = ['€', '£', '¥', '©', '®', '™']  
                    if char_part not in common_allowed:
                        return True
        
        return False
    
    def _is_complex_combination(self, key_id):
        """Check for complex key combinations"""
        key_str = str(key_id)
        
        # Skip keys that look like they're part of complex combinations
        complex_patterns = ['Ctrl+', 'Shift+', 'Alt+', 'Cmd+', '++', '+-']
        if any(pattern in key_str for pattern in complex_patterns):
            return True
            
        return False
    
    def on_key_release(self, key):
        """Handle key release events"""
        try:
            key_id = self._get_key_id(key)
            
            print(f"🎹 RAW RELEASE: {key} -> {key_id}")
            
            # Remove key from currently pressed set
            if key in self.currently_pressed:
                self.currently_pressed.remove(key)
                print(f"📤 Removed from pressed: {key_id}")
            else:
                print(f"❓ Release but not in pressed: {key_id}")
            
            print(f"📋 Remaining pressed: {[self._get_key_id(k) for k in self.currently_pressed]}")
            
            # break AND this is the key that triggered the break
            if (self.keyboard_break_active and 
                self.break_trigger_key and 
                key_id == self.break_trigger_key):
                
                print(f"🎯 Break trigger released: {key_id} - Ending break")
                self.end_keyboard_break()
                return
            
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
        """Simple and consistent key identification"""
        try:
            # Handle modifier keys
            if key in self.modifier_keys:
                return self.modifier_keys[key]
            
            # Handle character keys
            if hasattr(key, 'char') and key.char:
                # For control characters, create a consistent ID
                char_code = ord(key.char)
                if char_code <= 31 or char_code == 127:
                    return f"control_{char_code:02x}"
                return f"char_{key.char}"
            
            # Handle special keys
            if hasattr(key, 'name') and key.name:
                return f"name_{key.name}"
            
            # Fallback - simple string representation
            key_str = str(key)
            if key_str.startswith('Key.'):
                return f"key_{key_str[4:]}"
            return f"key_{key_str}"
            
        except Exception as e:
            return f"error_{hash(str(key)) % 10000}"
    
    def _check_long_press(self, key_id, press_time):
        """Check if key is pressed long enough to trigger break"""
        try:
            print(f"⏰ Long press check: {key_id} for {self.long_press_threshold}s")
            
            # Wait for the long press threshold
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
            
        # Check if the key is still physically pressed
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
            self.app.dashboard_ui.start_break_button.config(state='disabled')
            self.app.dashboard_ui.stop_break_button.config(state='normal')
            self.app.dashboard_ui.stop_work_button.config(state='disabled')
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
            self.app.dashboard_ui.start_break_button.config(state='normal')
            self.app.dashboard_ui.stop_break_button.config(state='disabled')
            self.app.dashboard_ui.stop_work_button.config(state='normal')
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

