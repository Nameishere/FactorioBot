import cv2
import numpy as np
import pyautogui
import time
from datetime import datetime
import threading
import mss


class FactorioRecorder:
    def __init__(self, fps=60, output_dir="./FactorioRecordings", codec='XVID'):
        """
        Initialize Factorio screen recorder.
        
        Args:
            fps: Frames per second (default: 60)
            output_dir: Directory to save recordings (default: current directory)
            codec: Video codec ('mp4v', 'XVID', 'H264') (default: 'mp4v')
        """
        self.fps = fps
        self.output_dir = output_dir
        self.codec = codec
        self.recording = False
        self.paused = False
        self.writer = None
        self.thread = None
        self.start_time = None
        
    def find_factorio_window(self):
        """Find Factorio window coordinates (returns full screen if not found)."""
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle('Factorio')
            if windows:
                window = windows[0]
                return {
                    'left': window.left,
                    'top': window.top,
                    'width': window.width,
                    'height': window.height
                }
        except ImportError:
            print("pygetwindow not available, recording full screen")
        except Exception as e:
            print(f"Could not find Factorio window: {e}, recording full screen")
        
        # Fallback to full screen
        screen_size = pyautogui.size()
        return {
            'left': 0,
            'top': 0,
            'width': screen_size.width,
            'height': screen_size.height
        }
    
    def start_recording(self, region=None, filename=None):
        """
        Start recording the Factorio window.
        
        Args:
            region: Optional dict with 'left', 'top', 'width', 'height' keys
            filename: Optional custom filename (default: factorio-TIMESTAMP.mp4)
        """
        if self.recording:
            print("Already recording!")
            return
        
        # Find Factorio window or use specified region
        if region is None:
            region = self.find_factorio_window()
        
        print(f"Recording region: {region['width']}x{region['height']} at ({region['left']}, {region['top']})")
        
        # Generate filename
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.output_dir}/factorio-{timestamp}.avi"
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*self.codec)
        self.writer = cv2.VideoWriter(
            filename,
            fourcc,
            self.fps,
            (region['width'], region['height'])
        )
        
        if not self.writer.isOpened():
            raise Exception("Failed to open video writer")
        
        self.recording = True
        self.paused = False
        self.start_time = time.time()
        
        # Start recording in separate thread
        self.thread = threading.Thread(
            target=self._record_loop,
            args=(region,),
            daemon=True
        )
        self.thread.start()
        
        print(f"🎮 Recording started: {filename}")
        print(f"Settings: {self.fps} fps, codec: {self.codec}")
        
    def _record_loop(self, region):
        """
        High-accuracy recording loop with real-time sync using mss.
        Ensures output video duration matches real recording time.
        """
        frame_delay = 1.0 / self.fps
        next_frame_time = time.perf_counter()
        frames = 0

        with mss.mss() as sct:
            monitor = {
                "left": region["left"],
                "top": region["top"],
                "width": region["width"],
                "height": region["height"]
            }

            while self.recording:
                now = time.perf_counter()

                if not self.paused and now >= next_frame_time:
                    # Capture screen
                    img = np.array(sct.grab(monitor))

                    # Convert BGRA -> BGR for OpenCV
                    frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

                    # Write frame to video
                    self.writer.write(frame)
                    frames += 1

                    # Schedule next frame time
                    next_frame_time += frame_delay

                    # If we're behind (due to capture lag), skip missed frames
                    while next_frame_time < time.perf_counter():
                        next_frame_time += frame_delay
                else:
                    # Small sleep to prevent CPU overload
                    time.sleep(0.001)
        self.actual_frames = frames


 
    def pause(self):
        """Pause the recording."""
        if self.recording and not self.paused:
            self.paused = True
            print("⏸️ Recording paused")
    
    def resume(self):
        """Resume the recording."""
        if self.recording and self.paused:
            self.paused = False
            print("▶️ Recording resumed")
    
    def stop(self):
        """Stop the recording and save the video."""
        if not self.recording:
            print("Not currently recording")
            return
        
        self.recording = False
        
        # Wait for thread to finish
        if self.thread:
            self.thread.join(timeout=2.0)
        
        # Release video writer
        if self.writer:
            self.writer.release()
        
        duration = time.time() - self.start_time
        print(f"⏹️ Recording stopped. Duration: {duration:.1f}s")
    
    def get_status(self):
        """Get current recording status."""
        if not self.recording:
            return {"recording": False}
        
        return {
            "recording": True,
            "paused": self.paused,
            "duration": time.time() - self.start_time if self.start_time else 0
        }


# Usage examples:

if __name__ == "__main__":
    # Basic usage
    recorder = FactorioRecorder(fps=30)
    
    # Start recording (auto-finds Factorio window)
    recorder.start_recording()
    
    # Record for some time...
    time.sleep(10)
    
    # Pause/resume
    # recorder.pause()
    # time.sleep(2)
    # recorder.resume()
    
    # Stop and save
    recorder.stop()
    
    # Custom region example:
    # recorder.start_recording(region={'left': 0, 'top': 0, 'width': 1920, 'height': 1080})
    
    # Check status:
    # status = recorder.get_status()
    # print(f"Recording: {status['recording']}, Duration: {status.get('duration', 0):.1f}s")