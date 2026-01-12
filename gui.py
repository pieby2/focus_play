
import customtkinter as ctk
import cv2
from PIL import Image
import threading
import time
import pyautogui
import sys
import os

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller bundle."""
    if hasattr(sys, '_MEIPASS'):
        # Running as bundled executable
        return os.path.join(sys._MEIPASS, relative_path)
    # Running in development
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

# Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class AttentionApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("FocusPlay")
        self.geometry("850x650")
        self.configure(fg_color="#050505") # Deep black background

        # Layout Grid
        self.grid_columnconfigure(0, weight=1) 
        self.grid_rowconfigure(0, weight=1)  # Video area
        self.grid_rowconfigure(1, weight=0)  # Control bar

        # Threading & State
        self.stop_event = threading.Event()
        self.thread = None
        self.lock = threading.Lock()
        
        # Shared Data
        self.current_image = None
        self.status_data = {
            "text": "STOPPED",
            "color": "#555555",
            "progress": 0.0,
            "media": "IDLE",
            "media_color": "#555555"
        }

        # UI Components
        self.setup_ui()
        
        # Auto-start
        self.after(500, self.start_camera_thread)
        self.after(100, self.update_ui_loop)

    def setup_ui(self):
        # 1. Video Display Area (Center)
        self.video_frame = ctk.CTkFrame(self, fg_color="#000000", corner_radius=15, border_width=1, border_color="#1A1A1A")
        self.video_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=(20, 0))
        
        self.video_label = ctk.CTkLabel(self.video_frame, text="Initializing Camera...", font=("Roboto Medium", 14), text_color="#333333")
        self.video_label.pack(expand=True, fill="both", padx=2, pady=2)

        # 2. Control Bar (Bottom)
        self.control_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.control_bar.grid(row=1, column=0, sticky="ew", padx=30, pady=20)
        self.control_bar.grid_columnconfigure(0, weight=1)
        self.control_bar.grid_columnconfigure(4, weight=1)

        # Status Badge
        self.status_frame = ctk.CTkFrame(self.control_bar, fg_color="#111111", corner_radius=20, border_width=1, border_color="#222222")
        self.status_frame.pack(side="left", padx=10)
        
        self.status_dot = ctk.CTkLabel(self.status_frame, text="●", font=("Arial", 18), text_color="#555555")
        self.status_dot.pack(side="left", padx=(15, 5), pady=8)
        
        self.status_label = ctk.CTkLabel(self.status_frame, text="STOPPED", font=("Roboto Medium", 12), text_color="#888888")
        self.status_label.pack(side="left", padx=(0, 15), pady=8)

        # Media Badge
        self.media_indicator = ctk.CTkLabel(self.control_bar, text="MEDIA: IDLE", font=("Roboto", 11, "bold"), text_color="#333333")
        self.media_indicator.pack(side="left", padx=20)

        # Spacer
        # self.spacer = ctk.CTkLabel(self.control_bar, text="", width=50).pack(side="left")

        # Action Buttons
        self.btn_toggle = ctk.CTkButton(
            self.control_bar, 
            text="START MONITORING", 
            font=("Roboto", 11, "bold"),
            fg_color="#FFFFFF", 
            text_color="black",
            hover_color="#DDDDDD",
            height=36,
            corner_radius=18,
            command=self.toggle_camera
        )
        self.btn_toggle.pack(side="right", padx=10)

        self.btn_quit = ctk.CTkButton(
            self.control_bar, 
            text="EXIT", 
            font=("Roboto", 11, "bold"),
            fg_color="transparent", 
            border_width=1, 
            border_color="#333333",
            text_color="#666666",
            hover_color="#111111",
            height=36,
            width=80,
            corner_radius=18,
            command=self.on_close
        )
        self.btn_quit.pack(side="right", padx=0)

        # Progress Line (Minimal)
        self.detection_line = ctk.CTkProgressBar(self.video_frame, height=2, progress_color="#FFFFFF", fg_color="#111111", width=0)
        self.detection_line.place(relx=0, rely=1, relwidth=1, anchor="sw")
        self.detection_line.set(0)

    def start_camera_thread(self):
        if self.thread and self.thread.is_alive():
            return
            
        self.stop_event.clear()
        self.thread = threading.Thread(target=self.camera_task, daemon=True)
        self.thread.start()
        self.btn_toggle.configure(text="Stop Camera")

    def stop_camera_thread(self):
        self.stop_event.set()
        self.btn_toggle.configure(text="Stopping...")
        # We don't join() here to avoid freezing UI waiting for thread. 
        # UI loop will detect stop.

    def toggle_camera(self):
        if self.thread and self.thread.is_alive():
            self.stop_camera_thread()
        else:
            self.start_camera_thread()

    def camera_task(self):
        """
        Runs completely in background. 
        Mimics main.py logic.
        """
        print("[Thread] Starting Camera...")
        # Use DirectShow (CAP_DSHOW) to avoid hanging on Windows
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        # Optimizations
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        if not cap.isOpened():
            print("[Thread] Failed to open camera")
            with self.lock:
                self.status_data["text"] = "Camera Error"
                self.status_data["color"] = "red"
            return

        # Load Cascade
        face_cascade = cv2.CascadeClassifier(resource_path('haarcascade_frontalface_alt2.xml'))
        if face_cascade.empty():
            face_cascade = cv2.CascadeClassifier(resource_path('haarcascade_frontalface_default.xml'))

        # Logic Variables
        last_scan_time = 0
        scan_interval = 1.0
        is_user_present = False
        last_faces = []
        
        last_seen_time = time.time()
        ABSENT_THRESHOLD = 2.5
        media_state = 'playing'

        # Main Loop inside Thread
        while not self.stop_event.is_set():
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue

            # Mirror
            frame = cv2.flip(frame, 1)

            # --- Detection Logic ---
            current_time = time.time()
            if current_time - last_scan_time > scan_interval:
                last_scan_time = current_time
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                last_faces = face_cascade.detectMultiScale(
                    gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30)
                )
                
                if len(last_faces) > 0:
                    last_seen_time = current_time
                    if not is_user_present:
                        is_user_present = True
                        with self.lock:
                            self.status_data.update({"text": "User Present", "color": "green", "progress": 1.0})
                    
                    if media_state == 'paused':
                        try:
                            pyautogui.press('space')
                            media_state = 'playing'
                            with self.lock:
                                self.status_data.update({"media": "PLAYING", "media_color": "green"})
                        except: pass
                else:
                    if is_user_present:
                        is_user_present = False
                        with self.lock:
                            self.status_data.update({"text": "Checking...", "color": "orange", "progress": 0.5})

            # Media Check
            if media_state == 'playing' and (time.time() - last_seen_time > ABSENT_THRESHOLD):
                print(f"[DEBUG] Absent for {time.time() - last_seen_time:.1f}s. Triggering PAUSE.")
                try:
                    pyautogui.press('space')
                    print("[DEBUG] 'space' key pressed.")
                    media_state = 'paused'
                    with self.lock:
                        self.status_data.update({
                            "media": "PAUSED", "media_color": "red",
                            "text": "User Absent", "color": "red", "progress": 0.0
                        })
                except Exception as e:
                    print(f"[ERROR] Failed to press key: {e}")

            # --- Visualization ---
            for (x, y, w, h) in last_faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            # Convert to CTkImage HERE (in thread) to save UI time?
            # Actually, creating CTkImage requires a tk master, safer to send PIL image.
            resized = cv2.resize(frame, (640, 480))
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb)
            
            with self.lock:
                self.current_image = pil_image

            # Throttle slightly
            time.sleep(0.01)

        # Cleanup
        print("[Thread] Releasing Camera...")
        cap.release()
        with self.lock:
            self.status_data["text"] = "STOPPED"
            self.status_data["color"] = "gray"

    def update_ui_loop(self):
        # 1. Update Image
        with self.lock:
            if self.current_image:
                # CTkImage creation must stay on main thread usually
                ctk_img = ctk.CTkImage(light_image=self.current_image, dark_image=self.current_image, size=(640, 480))
                self.video_label.configure(image=ctk_img, text="")
                self.video_label.image = ctk_img # Keep ref
                self.current_image = None # Consumed

            # 2. Update Text & Status
            d = self.status_data
            
            # Update Status Dot Color
            dot_color = "#555555"
            if "green" in d['color']: dot_color = "#00E676" # Bright Green
            elif "red" in d['color']: dot_color = "#FF1744" # Bright Red
            elif "orange" in d['color']: dot_color = "#FF9100" # Orange
            
            self.status_dot.configure(text_color=dot_color)
            self.status_label.configure(text=d['text'])
            
            # Update Progress Line
            self.detection_line.set(d['progress'])
            
            # Update Media Badge
            self.media_indicator.configure(text=f"MEDIA: {d['media']}")
            # Optional: dynamic media color text
            media_color = "#333333"
            if "green" in d['media_color']: media_color = "#00E676"
            elif "red" in d['media_color']: media_color = "#FF1744"
            self.media_indicator.configure(text_color=media_color)

        # 3. Check Thread State
        if self.thread and not self.thread.is_alive():
            self.btn_toggle.configure(text="START MONITORING", fg_color="#FFFFFF")
        else:
             # Check if running to update button text
             if self.stop_event.is_set():
                 self.btn_toggle.configure(text="STOPPING...", fg_color="#555555")
             elif self.thread and self.thread.is_alive():
                 self.btn_toggle.configure(text="STOP MONITORING", fg_color="#FF1744")
        
        self.after(30, self.update_ui_loop)

    def on_close(self):
        self.stop_camera_thread()
        self.destroy()

if __name__ == "__main__":
    app = AttentionApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
