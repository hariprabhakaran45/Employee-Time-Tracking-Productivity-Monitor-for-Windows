import os
import sys
import threading
import time
import random
import pyautogui
from PIL import Image
from datetime import datetime

class ScreenshotManager:
    def __init__(self, app_instance):
        self.app = app_instance
        self.screenshot_thread = None
        self.screenshot_running = False
        self.screenshot_interval = self.generate_random_interval()
        self.screenshot_count = 0
        # self.screenshot_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Screenshots")

        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            base_path = os.path.dirname(sys.executable)
        else:
            # Running as script
            base_path = os.path.dirname(os.path.abspath(__file__))
            
        self.screenshot_folder = os.path.join(base_path, "Screenshots")
        print(f"📁 Screenshot folder path: {self.screenshot_folder}")
        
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
        return random.randint(300, 900)

    def start_screenshot_capture(self):
        """Start automatic screenshot capture"""
        if not self.screenshot_running:
            self.screenshot_running = True
            self.screenshot_thread = threading.Thread(target=self._screenshot_loop, daemon=True)
            self.screenshot_thread.start()
            print(f"Screenshot capture started with first interval: {self.screenshot_interval} seconds")
            print(f"✅ Screenshot thread alive: {self.screenshot_thread.is_alive()}")

    def stop_screenshot_capture(self):
        """Stop automatic screenshot capture"""
        if self.screenshot_running:
            self.screenshot_running = False
            if self.screenshot_thread and self.screenshot_thread.is_alive():
                self.screenshot_thread.join(timeout=2)
            print("Screenshot capture stopped")

    def _screenshot_loop(self):
        """Main loop for taking screenshots"""
        while self.screenshot_running:
            try:
                # Check if we should take screenshot
                if (self.app.timer_running and 
                    not self.app.on_break and 
                    not self.app.keyboard_monitor.keyboard_break_active):
                    
                    self.take_screenshot()
                    self.screenshot_interval = self.generate_random_interval()
                    print(f"📸 Next screenshot in {self.screenshot_interval} seconds ({self.screenshot_interval//60} minutes)")

                # Wait for the random interval
                wait_time = 0
                while wait_time < self.screenshot_interval and self.screenshot_running:
                    time.sleep(1)
                    wait_time += 1

            except Exception as e:
                print(f"Screenshot error: {e}")
                time.sleep(60)

    def take_screenshot(self):
        """Take a single screenshot and save to folder with compression"""
        try:
            screenshot = pyautogui.screenshot()
            
            # Generate filename with timestamp and user info
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            username_clean = "".join(c for c in self.app.current_user if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"screenshot_{username_clean}_{timestamp}_{self.screenshot_count + 1:04d}.jpeg"
            filepath = os.path.join(self.screenshot_folder, filename)
            
            # Compress image to target size
            self.compress_image(screenshot, filepath, target_size_kb=75)
            
            self.screenshot_count += 1
            
            # Get actual file size for logging
            file_size_kb = os.path.getsize(filepath) / 1024
            print(f"📸 Screenshot #{self.screenshot_count} saved: {filename} ({file_size_kb:.1f} KB)")
                
        except Exception as e:
            print(f"Screenshot capture error: {e}")

    def compress_image(self, image, filepath, target_size_kb=50, quality=70, step=10):
        """Compress JPEG image to target file size"""
        try:
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])
                image = background
            
            min_quality = 20
            max_quality = 80
            
            best_quality = quality
            best_size = float('inf')
            
            for current_quality in range(quality, min_quality - 1, -step):
                try:
                    temp_filepath = filepath + ".temp"
                    image.save(temp_filepath, "jpeg", optimize=True)
                    
                    current_size_kb = os.path.getsize(temp_filepath) / 1024
                    
                    if current_size_kb <= target_size_kb:
                        best_quality = current_quality
                        best_size = current_size_kb
                        if os.path.exists(filepath):
                            os.remove(filepath)
                        os.rename(temp_filepath, filepath)
                        break
                        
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
            image.save(filepath, "jpeg", optimize=True)

    def resize_and_compress(self, image, filepath, target_size_kb):
        """Resize image and compress to achieve target file size"""
        try:
            width, height = image.size
            scale_factor = 0.9
            current_scale = 1.0
            
            while current_scale > 0.5:
                current_scale *= scale_factor
                new_width = int(width * current_scale)
                new_height = int(height * current_scale)
                
                try:
                    resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                except AttributeError:
                    try:
                        resized_image = image.resize((new_width, new_height), Image.LANCZOS)
                    except AttributeError:
                        resized_image = image.resize((new_width, new_height), Image.ANTIALIAS)
                
                resized_image.save(filepath, "jpeg", optimize=True)
                current_size_kb = os.path.getsize(filepath) / 1024
                if current_size_kb <= target_size_kb * 1.2:
                    print(f"📏 Image resized to {new_width}x{new_height} to achieve target size")
                    break
                    
        except Exception as e:
            print(f"Resize and compress error: {e}")
            image.save(filepath, "jpeg", optimize=True)