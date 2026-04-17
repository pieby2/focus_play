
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
        self.geometry("960x700")
        self.minsize(860, 620)
        self.configure(fg_color="#0B0E12")

        # Layout Grid
        self.grid_columnconfigure(0, weight=1) 
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Video area
        self.grid_rowconfigure(2, weight=0)  # Control bar

        # Threading & State
        self.stop_event = threading.Event()
        self.thread = None
        self.lock = threading.Lock()
        
        # Shared Data
        self.current_image = None
        self.status_data = {
            "text": "STOPPED",
            "color": "gray",
            "progress": 0.0,
            "media": "IDLE",
            "media_color": "gray",
            "gesture": "READY",
            "gesture_color": "gray"
        }
        self.about_window = None

        # UI Components
        self.setup_ui()
        
        # Auto-start
        self.after(500, self.start_camera_thread)
        self.after(100, self.update_ui_loop)

    def setup_ui(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 8))

        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="FocusPlay",
            font=("Segoe UI Semibold", 26),
            text_color="#F5F7FA"
        )
        self.title_label.pack(side="left")

        self.subtitle_label = ctk.CTkLabel(
            self.header_frame,
            text="Presence-aware playback and nod scrolling",
            font=("Segoe UI", 12),
            text_color="#8A93A2"
        )
        self.subtitle_label.pack(side="left", padx=(12, 0), pady=(8, 0))

        self.btn_about = ctk.CTkButton(
            self.header_frame,
            text="ABOUT",
            font=("Segoe UI Semibold", 10),
            fg_color="#141A22",
            border_width=1,
            border_color="#273244",
            text_color="#C9D3E1",
            hover_color="#1A2432",
            height=30,
            width=90,
            corner_radius=14,
            command=self.show_about
        )
        self.btn_about.pack(side="right", padx=(8, 0), pady=(4, 0))

        self.hint_badge = ctk.CTkLabel(
            self.header_frame,
            text="NOD UP + DOWN = NEXT SHORT",
            font=("Segoe UI Semibold", 10),
            text_color="#B6C2D1",
            fg_color="#141A22",
            corner_radius=14,
            padx=12,
            pady=6
        )
        self.hint_badge.pack(side="right", pady=(4, 0))

        # Video Display
        self.video_frame = ctk.CTkFrame(
            self,
            fg_color="#05080D",
            corner_radius=18,
            border_width=1,
            border_color="#1A2230"
        )
        self.video_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=8)

        self.video_label = ctk.CTkLabel(
            self.video_frame,
            text="Initializing camera...",
            font=("Segoe UI", 14),
            text_color="#6F7A8A"
        )
        self.video_label.pack(expand=True, fill="both", padx=2, pady=2)

        # Control Bar
        self.control_bar = ctk.CTkFrame(
            self,
            fg_color="#0E141D",
            corner_radius=18,
            border_width=1,
            border_color="#1C2533"
        )
        self.control_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=(8, 18))

        self.status_frame = ctk.CTkFrame(
            self.control_bar,
            fg_color="#111A24",
            corner_radius=15,
            border_width=1,
            border_color="#1E2A3B"
        )
        self.status_frame.pack(side="left", padx=(14, 10), pady=12)

        self.status_dot = ctk.CTkLabel(self.status_frame, text="●", font=("Segoe UI", 17), text_color="#5F6670")
        self.status_dot.pack(side="left", padx=(12, 5), pady=6)

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="STOPPED",
            font=("Segoe UI Semibold", 11),
            text_color="#AAB4C3"
        )
        self.status_label.pack(side="left", padx=(0, 12), pady=6)

        self.media_indicator = ctk.CTkLabel(
            self.control_bar,
            text="MEDIA: IDLE",
            font=("Segoe UI Semibold", 11),
            text_color="#7B8798"
        )
        self.media_indicator.pack(side="left", padx=10)

        self.gesture_indicator = ctk.CTkLabel(
            self.control_bar,
            text="GESTURE: READY",
            font=("Segoe UI Semibold", 11),
            text_color="#7B8798"
        )
        self.gesture_indicator.pack(side="left", padx=10)

        self.btn_quit = ctk.CTkButton(
            self.control_bar,
            text="EXIT",
            font=("Segoe UI Semibold", 11),
            fg_color="transparent",
            border_width=1,
            border_color="#303A48",
            text_color="#9AA6B6",
            hover_color="#18202B",
            height=36,
            width=84,
            corner_radius=18,
            command=self.on_close
        )
        self.btn_quit.pack(side="right", padx=(0, 14), pady=12)

        self.btn_toggle = ctk.CTkButton(
            self.control_bar,
            text="START MONITORING",
            font=("Segoe UI Semibold", 11),
            fg_color="#DDE4EE",
            text_color="#11151A",
            hover_color="#C7D0DD",
            height=36,
            width=180,
            corner_radius=18,
            command=self.toggle_camera
        )
        self.btn_toggle.pack(side="right", padx=10, pady=12)

        # Progress line
        self.detection_line = ctk.CTkProgressBar(
            self.video_frame,
            height=3,
            progress_color="#66D7FF",
            fg_color="#141C28",
            width=0
        )
        self.detection_line.place(relx=0, rely=1, relwidth=1, anchor="sw")
        self.detection_line.set(0)

    def start_camera_thread(self):
        if self.thread and self.thread.is_alive():
            return
            
        self.stop_event.clear()
        self.thread = threading.Thread(target=self.camera_task, daemon=True)
        self.thread.start()
        self.btn_toggle.configure(text="STOP MONITORING")

    def stop_camera_thread(self):
        self.stop_event.set()
        self.btn_toggle.configure(text="STOPPING...")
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
                self.status_data.update({
                    "text": "CAMERA ERROR",
                    "color": "red",
                    "gesture": "UNAVAILABLE",
                    "gesture_color": "red"
                })
            return

        # Load Cascade
        face_cascade = cv2.CascadeClassifier(resource_path('haarcascade_frontalface_alt2.xml'))
        if face_cascade.empty():
            face_cascade = cv2.CascadeClassifier(resource_path('haarcascade_frontalface_default.xml'))

        # Logic Variables
        last_scan_time = 0
        # Faster scans are needed to reliably catch short head gestures.
        scan_interval = 0.25
        is_user_present = False
        last_faces = []

        # Nod gesture (up then down) to trigger scroll.
        baseline_face_y = None
        nod_state = "idle"
        nod_start_time = 0.0
        nod_cooldown_until = 0.0
        NOD_UP_DELTA = 12
        NOD_DOWN_DELTA = 16
        NOD_TIMEOUT = 1.0
        NOD_COOLDOWN = 1.2
        SCROLL_AMOUNT = 900
        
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

                    # Use the largest detected face for gesture tracking stability.
                    fx, fy, fw, fh = max(last_faces, key=lambda face: face[2] * face[3])
                    face_center_y = fy + (fh / 2.0)

                    if baseline_face_y is None:
                        baseline_face_y = face_center_y

                    if nod_state == "idle":
                        baseline_face_y = (baseline_face_y * 0.9) + (face_center_y * 0.1)
                        if current_time >= nod_cooldown_until and face_center_y < baseline_face_y - NOD_UP_DELTA:
                            nod_state = "up_detected"
                            nod_start_time = current_time
                            with self.lock:
                                self.status_data.update({"gesture": "NOD START", "gesture_color": "orange"})
                    elif nod_state == "up_detected":
                        if current_time - nod_start_time > NOD_TIMEOUT:
                            nod_state = "idle"
                            with self.lock:
                                self.status_data.update({"gesture": "READY", "gesture_color": "gray"})
                        elif face_center_y > baseline_face_y + NOD_DOWN_DELTA:
                            try:
                                pyautogui.scroll(-SCROLL_AMOUNT)
                                print("[GESTURE] Nod detected -> scroll down")
                                with self.lock:
                                    self.status_data.update({"gesture": "SCROLLED", "gesture_color": "green"})
                            except Exception as e:
                                print(f"[ERROR] Failed to scroll: {e}")
                                with self.lock:
                                    self.status_data.update({"gesture": "FAILED", "gesture_color": "red"})
                            nod_state = "idle"
                            nod_cooldown_until = current_time + NOD_COOLDOWN
                            baseline_face_y = face_center_y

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
                        except Exception as e:
                            print(f"[ERROR] Failed to resume media: {e}")
                elif is_user_present:
                    is_user_present = False
                    with self.lock:
                        self.status_data.update({
                            "text": "CHECKING...",
                            "color": "orange",
                            "progress": 0.5,
                            "gesture": "TRACK LOST",
                            "gesture_color": "orange"
                        })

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
            self.status_data.update({
                "text": "STOPPED",
                "color": "gray",
                "media": "IDLE",
                "media_color": "gray",
                "gesture": "READY",
                "gesture_color": "gray",
                "progress": 0.0
            })

    def update_ui_loop(self):
        def map_status_color(value, default_color):
            value = value.lower()
            for keyword, color in (("green", "#2EE59D"), ("red", "#FF5A6A"), ("orange", "#FFB347")):
                if keyword in value:
                    return color
            return default_color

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
            
            # Update status badge
            dot_color = map_status_color(d['color'], "#5F6670")
            self.status_dot.configure(text_color=dot_color)
            self.status_label.configure(text=d['text'])
            
            # Update Progress Line
            self.detection_line.set(d['progress'])
            
            # Update Media Badge
            self.media_indicator.configure(text=f"MEDIA: {d['media']}")
            media_color = map_status_color(d['media_color'], "#7B8798")
            self.media_indicator.configure(text_color=media_color)

            # Update Gesture Badge
            self.gesture_indicator.configure(text=f"GESTURE: {d['gesture']}")
            gesture_color = map_status_color(d['gesture_color'], "#7B8798")
            self.gesture_indicator.configure(text_color=gesture_color)

        # 3. Check Thread State
        if self.thread and not self.thread.is_alive():
            self.btn_toggle.configure(
                text="START MONITORING",
                fg_color="#DDE4EE",
                text_color="#11151A",
                hover_color="#C7D0DD"
            )
        else:
             # Check if running to update button text
             if self.stop_event.is_set():
                 self.btn_toggle.configure(
                    text="STOPPING...",
                    fg_color="#556074",
                    text_color="#F5F7FA",
                    hover_color="#556074"
                 )
             elif self.thread and self.thread.is_alive():
                 self.btn_toggle.configure(
                    text="STOP MONITORING",
                    fg_color="#FF5A6A",
                    text_color="#F5F7FA",
                    hover_color="#E74A5B"
                 )
        
        self.after(30, self.update_ui_loop)

    def show_about(self):
        if self.about_window and self.about_window.winfo_exists():
            self.about_window.focus()
            self.about_window.lift()
            return

        self.about_window = ctk.CTkToplevel(self)
        self.about_window.title("About FocusPlay")
        self.about_window.geometry("500x360")
        self.about_window.resizable(False, False)
        self.about_window.configure(fg_color="#0E141D")
        self.about_window.transient(self)
        self.about_window.protocol("WM_DELETE_WINDOW", self.close_about_window)
        self.about_window.grab_set()

        card = ctk.CTkFrame(
            self.about_window,
            fg_color="#111A24",
            corner_radius=16,
            border_width=1,
            border_color="#1E2A3B"
        )
        card.pack(fill="both", expand=True, padx=18, pady=18)

        title = ctk.CTkLabel(
            card,
            text="FocusPlay",
            font=("Segoe UI Semibold", 24),
            text_color="#F5F7FA"
        )
        title.pack(anchor="w", padx=18, pady=(16, 4))

        subtitle = ctk.CTkLabel(
            card,
            text="Smart playback control using face presence and head gestures",
            font=("Segoe UI", 12),
            text_color="#9AA6B6"
        )
        subtitle.pack(anchor="w", padx=18, pady=(0, 12))

        details = (
            "Features\n"
            "- Auto pause/resume when you leave or return\n"
            "- Nod up then down to scroll Shorts/Reels\n"
            "- Fully local processing (no cloud upload)\n\n"
            "Tip\n"
            "Focus your browser/player window so key and scroll actions apply there."
        )

        body = ctk.CTkLabel(
            card,
            text=details,
            font=("Segoe UI", 12),
            text_color="#CFD7E3",
            justify="left",
            anchor="w",
            wraplength=440
        )
        body.pack(anchor="w", padx=18, pady=(0, 16))

        close_btn = ctk.CTkButton(
            card,
            text="CLOSE",
            font=("Segoe UI Semibold", 11),
            fg_color="#DDE4EE",
            text_color="#11151A",
            hover_color="#C7D0DD",
            height=34,
            width=100,
            corner_radius=16,
            command=self.close_about_window
        )
        close_btn.pack(anchor="e", padx=18, pady=(0, 14))

    def close_about_window(self):
        if self.about_window and self.about_window.winfo_exists():
            self.about_window.destroy()
        self.about_window = None

    def on_close(self):
        self.close_about_window()
        self.stop_camera_thread()
        self.destroy()

if __name__ == "__main__":
    app = AttentionApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
