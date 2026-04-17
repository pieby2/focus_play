import cv2
import time

def main():
    # Load the cascade
    # switching to alt2 for better detection stability
    cascade_path = 'haarcascade_frontalface_alt2.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    # Fallback to default if alt2 is missing (though we just copied it)
    if face_cascade.empty():
        print(f"Warning: Could not load {cascade_path}, trying default...")
        face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        if face_cascade.empty():
            print("Error: Could not load any cascade classifier.")
            return

    # Initialize webcam
    cap = cv2.VideoCapture(0)
    
    # Low resolution to save memory & CPU
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    # Limit buffer size to minimize lag and memory
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Press 'q' to quit.")

    # Optimization: periodic scans instead of every frame
    last_scan_time = 0
    # Faster scans are needed to capture quick nod gestures.
    scan_interval = 0.25  # seconds
    
    # State tracking
    is_user_present = False
    last_faces = []

    # Nod gesture (up then down) to trigger scroll down.
    baseline_face_y = None
    nod_state = "idle"
    nod_start_time = 0.0
    nod_cooldown_until = 0.0
    NOD_UP_DELTA = 12
    NOD_DOWN_DELTA = 16
    NOD_TIMEOUT = 1.0
    NOD_COOLDOWN = 1.2
    SCROLL_AMOUNT = 900
    
    # Media Control State
    last_seen_time = time.time()
    ABSENT_THRESHOLD = 1.5  # seconds wait before pausing
    media_state = 'playing' # assume media is playing initially or we want it to play
    import pyautogui

    print("Media Control Active: Open YouTube and focus the window.")
    print(f"Pausing after {ABSENT_THRESHOLD}s of absence.")

    while True:
        # Read frame
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        current_time = time.time()
        
        # Only run detection if interval has passed
        if current_time - last_scan_time > scan_interval:
            last_scan_time = current_time
            
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces
            # optimized parameters: scaleFactor=1.05 (more thorough), minNeighbors=3 (more sensitive)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
            
            last_faces = faces
            
            if len(faces) > 0:
                last_seen_time = current_time

                # Track largest face only for stable gesture movement.
                fx, fy, fw, fh = max(faces, key=lambda face: face[2] * face[3])
                face_center_y = fy + (fh / 2.0)

                if baseline_face_y is None:
                    baseline_face_y = face_center_y

                if nod_state == "idle":
                    baseline_face_y = (baseline_face_y * 0.9) + (face_center_y * 0.1)
                    if current_time >= nod_cooldown_until and face_center_y < baseline_face_y - NOD_UP_DELTA:
                        nod_state = "up_detected"
                        nod_start_time = current_time
                elif nod_state == "up_detected":
                    if current_time - nod_start_time > NOD_TIMEOUT:
                        nod_state = "idle"
                    elif face_center_y > baseline_face_y + NOD_DOWN_DELTA:
                        try:
                            pyautogui.scroll(-SCROLL_AMOUNT)
                            print("Nod detected -> Scrolling down")
                        except Exception as e:
                            print(f"Failed to scroll: {e}")
                        nod_state = "idle"
                        nod_cooldown_until = current_time + NOD_COOLDOWN
                        baseline_face_y = face_center_y

                if not is_user_present:
                    print("User Present")
                    is_user_present = True
                
                # RESUME if paused
                if media_state == 'paused':
                    print("User returned -> RESUMING")
                    pyautogui.press('k')
                    media_state = 'playing'
            elif is_user_present:
                print("User Absent (Scanning...)")
                is_user_present = False

        # Independent check for absence threshold (regardless of scan interval, though linked)
        # It will check every frame or loop iteration to ensure responsiveness once scan updates
        if media_state == 'playing' and (time.time() - last_seen_time > ABSENT_THRESHOLD):
             print(f"User absent for > {ABSENT_THRESHOLD}s -> PAUSING")
             pyautogui.press('k')
             media_state = 'paused'

        # Visual feedback (draw last detected faces)
        # It draw the rectangle from the last scan so it doesn't flicker
        if len(last_faces) > 0:
             for (x, y, w, h) in last_faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Display output
        cv2.imshow('FocusPlay', frame)

        # Exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
