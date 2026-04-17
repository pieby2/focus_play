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

*   **Clean Minimal UI**: A lightweight dashboard with clear status chips for Presence, Media, and Gesture state.
*   **About Panel**: Built-in **ABOUT** popup with quick feature and usage guidance.
*   **Presence Detection**: Uses lightweight Computer Vision to detect if you are watching the screen.
*   **Auto Pause/Resume**: Automatically hits `Spacebar` to pause when you leave and resumes when you return.
*   **Nod to Scroll**: Nod your head **up then down** to scroll to the next Reel/Short.
*   **Smart Debounce**: Intelligent buffer of **2.5 seconds** prevents annoying false triggers.
*   **Privacy First**: All processing runs **locally** on your machine. No video is recorded or sent to the cloud.

## ⬇️ Download From GitHub

1.  Open the repository **Releases** page.
2.  Download `FocusPlay-Windows.zip` from the latest release.
3.  Extract the zip and run `FocusPlay.exe`.

### Automated Release Build
This repository includes a GitHub Actions workflow at `.github/workflows/build-release.yml`.

*   Create and push a tag like `v1.0.0`.
*   GitHub will build the app and attach `FocusPlay-Windows.zip` to the release.

## 📱 APK Status
The current app uses `customtkinter` + desktop automation (`pyautogui`), which is desktop-focused.
Direct Android APK builds are not supported with this stack without a platform migration (for example, Kivy/Flutter + Android-native input handling).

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
    *   While present, do a quick **up-then-down nod** to scroll to the next Reel/Short.

## ⚙️ Configuration
*   **Sensitivity**: Optimized using `haarcascade_frontalface_alt2.xml`.
*   **Performance**: Scans every **0.25 seconds** for responsive nod detection.
*   **Resolution**: Downscaled processing for maximum efficiency.

## 📝 Requirements
*   `opencv-python`
*   `customtkinter`
*   `pyautogui`
*   `Pillow`

---
*Built with ❤️ by [pieby2](https://github.com/pieby2)*
