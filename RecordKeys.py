import keyboard
import psutil
import time
from datetime import datetime
import json
import os
import win32gui
import win32process
from RecordScreen import FactorioRecorder  # Import the recorder

class FactorioKeyLogger:
    def __init__(self, output_file="factorio_keypresses.json", enable_recording=True, fps=60):
        self.output_file = output_file
        self.keypresses = []
        self.session_start = None
        self.is_logging = False
        self.factorio_pid = None
        
        # Screen recording integration
        self.enable_recording = enable_recording
        self.recorder = FactorioRecorder(fps=fps) if enable_recording else None
        self.is_recording = False
        self.was_focused = False

    def get_factorio_pid(self):
        """Return the PID of Factorio if running, else None"""
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] and 'factorio' in proc.info['name'].lower():
                    return proc.info['pid']
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return None

    def is_factorio_focused(self):
        """Check if Factorio is the currently active window"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pid == self.factorio_pid:
                return True
        except Exception:
            pass
        return False

    def handle_focus_change(self):
        """Handle recording start/stop based on Factorio focus"""
        if not self.enable_recording:
            return
        
        is_focused = self.is_factorio_focused()
        
        # Start recording when Factorio gains focus
        if is_focused and not self.was_focused:
            if not self.is_recording:
                print("\n🎮 Factorio gained focus - Starting recording...")
                try:
                    self.recorder.start_recording()
                    self.is_recording = True
                except Exception as e:
                    print(f"Failed to start recording: {e}")
        
        # Pause recording when Factorio loses focus
        elif not is_focused and self.was_focused:
            if self.is_recording:
                print("\n⏸️ Factorio lost focus - Pausing recording...")
                self.recorder.pause()
        
        # Resume recording when Factorio regains focus
        elif is_focused and self.was_focused:
            if self.is_recording and self.recorder.paused:
                print("\n▶️ Factorio regained focus - Resuming recording...")
                self.recorder.resume()
        
        self.was_focused = is_focused

    def on_key_event(self, event):
        """Record key events only when Factorio is focused"""
        if self.is_logging and event.event_type == 'down' and self.is_factorio_focused():
            timestamp = datetime.now().isoformat()
            elapsed = time.time() - self.session_start
            key_data = {
                'timestamp': timestamp,
                'elapsed_seconds': round(elapsed, 3),
                'key': event.name,
                'scan_code': event.scan_code
            }
            self.keypresses.append(key_data)
            print(f"[{elapsed:.1f}s] Key pressed: {event.name}")

    def save_session(self):
        """Save session data to JSON"""
        if not self.keypresses:
            print("No keypresses recorded.")
            return

        session_data = {
            'session_start': self.session_start_time,
            'session_end': datetime.now().isoformat(),
            'total_keypresses': len(self.keypresses),
            'keypresses': self.keypresses
        }

        # Load existing data
        all_sessions = []
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r') as f:
                    all_sessions = json.load(f)
            except json.JSONDecodeError:
                all_sessions = []

        all_sessions.append(session_data)

        with open(self.output_file, 'w') as f:
            json.dump(all_sessions, f, indent=2)

        print(f"\nSession saved! {len(self.keypresses)} keypresses recorded.")
        print(f"Data saved to: {self.output_file}")

    def start_logging(self):
        """Start logging keypresses and recording when Factorio is focused"""
        print("Factorio Keypress Logger & Screen Recorder")
        print("=" * 40)
        if self.enable_recording:
            print("📹 Screen recording: ENABLED")
            print("   - Recording starts when Factorio is focused")
            print("   - Recording pauses when you switch away")
        else:
            print("📹 Screen recording: DISABLED")
        print("\nWaiting for Factorio to start...")
        print("Press Ctrl+C to stop logging and save\n")

        # Wait for Factorio to start
        while True:
            pid = self.get_factorio_pid()
            if pid:
                self.factorio_pid = pid
                break
            time.sleep(2)

        print("✓ Factorio detected! Logging when it has focus...")
        self.session_start = time.time()
        self.session_start_time = datetime.now().isoformat()
        self.keypresses = []
        self.is_logging = True

        keyboard.hook(self.on_key_event)

        try:
            while True:
                # Check if Factorio is still running
                if not self.get_factorio_pid():
                    print("\nFactorio closed. Saving log...")
                    break
                
                # Handle recording based on focus
                self.handle_focus_change()
                
                time.sleep(0.5)  # Check focus twice per second

            # Cleanup
            self.is_logging = False
            keyboard.unhook_all()
            
            if self.is_recording:
                print("\n🎬 Stopping recording...")
                self.recorder.stop()
                self.is_recording = False
            
            self.save_session()

        except KeyboardInterrupt:
            print("\n\nStopping logger...")
            self.is_logging = False
            keyboard.unhook_all()
            
            if self.is_recording:
                print("\n🎬 Stopping recording...")
                self.recorder.stop()
                self.is_recording = False
            
            self.save_session()

def analyze_session(filename="factorio_keypresses.json"):
    """Analyze keypress sessions"""
    if not os.path.exists(filename):
        print(f"No log file found: {filename}")
        return

    with open(filename, 'r') as f:
        sessions = json.load(f)

    print("\n" + "=" * 40)
    print("FACTORIO KEYPRESS ANALYSIS")
    print("=" * 40)

    for i, session in enumerate(sessions, 1):
        print(f"\nSession {i}:")
        print(f"  Start: {session['session_start']}")
        print(f"  Total keypresses: {session['total_keypresses']}")
        key_counts = {}
        for kp in session['keypresses']:
            key = kp['key']
            key_counts[key] = key_counts.get(key, 0) + 1
        print("\n  Top 10 most pressed keys:")
        sorted_keys = sorted(key_counts.items(), key=lambda x: x[1], reverse=True)
        for key, count in sorted_keys[:10]:
            print(f"    {key}: {count}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "analyze":
        analyze_session()
    elif len(sys.argv) > 1 and sys.argv[1] == "no-record":
        # Run without screen recording
        logger = FactorioKeyLogger(enable_recording=False)
        logger.start_logging()
    else:
        # Run with screen recording (default)
        # Optional: specify FPS as second argument
        fps = int(sys.argv[2]) if len(sys.argv) > 2 else 60
        logger = FactorioKeyLogger(enable_recording=True, fps=fps)
        logger.start_logging()