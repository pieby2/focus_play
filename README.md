# FocusPlay 👁️⏯️

**A smart, lightweight application that pauses your media when you look away.**

![Status](https://img.shields.io/badge/Status-Active-green)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-Face_Detection-red)
![License](https://img.shields.io/badge/License-MIT-purple)

## ✨ New Modern Design
FocusPlay now features a **Modern Minimalist Black Theme** designed for immersion and reduced eye strain.
*   **Deep Black Interface**: Sleek `#050505` background.
*   **Unobtrusive Controls**: Minimized UI elements that stay out of your way.
*   **Status Indicators**: Simple visual cues for presence detection.

## 🚀 Features

*   **Presence Detection**: Uses lightweight Computer Vision to detect if you are watching the screen.
*   **Auto Pause/Resume**: Automatically hits `Spacebar` to pause when you leave and resumes when you return.
*   **Smart Debounce**: Intelligent buffer of **2.5 seconds** prevents annoying false triggers.
*   **Privacy First**: All processing runs **locally** on your machine. No video is recorded or sent to the cloud.

## 🛠️ Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/pieby2/attention-aware-media.git
    cd attention-aware-media
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## 🎮 Usage

1.  **Run the App**:
    ```bash
    python gui.py
    ```

2.  **Start Tracking**:
    *   Click **"START MONITORING"** in the app.
    *   The Status Dot will turn **Green** when you are detected.

3.  **Control Media**:
    *   Open YouTube, Netflix, or any media player (ensure it uses `Spacebar` to pause).
    *   **Focus** the media player window.
    *   **Look away** or leave your desk -> Media Pauses (after 2.5s).
    *   **Look back** -> Media Resumes.

## ⚙️ Configuration
*   **Sensitivity**: Optimized using `haarcascade_frontalface_alt2.xml`.
*   **Performance**: Scans every **1 second** to keep CPU usage negligible.
*   **Resolution**: Downscaled processing for maximum efficiency.

## 📝 Requirements
*   `opencv-python`
*   `customtkinter`
*   `pyautogui`
*   `Pillow`

---
*Built with ❤️ by [pieby2](https://github.com/pieby2)*
