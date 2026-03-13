# FrameForge

**FrameForge** is a modern and premium desktop application built with Python (PySide6) and OpenCV that allows you to efficiently extract image sequences from video files.

![FrameForge](frameforge.ico)

![Application Screenshot](app_screenshot.png)

## ✨ Features

- **Drag & Drop Interface:** Easily load videos by dropping them into the application.
- **Broad Format Support:** Compatible with MP4, AVI, MOV, MKV, WMV, FLV, M4V, and TS.
- **Custom Extraction Settings:**
  - Export frames to **PNG**, **JPG**, **BMP**, or **WEBP** formats.
  - Choose to extract every *N* frames.
  - Adjustable quality slider for JPG and WEBP exports.
  - Customizable filename prefixes for organized sequences.
- **Video Statistics:** Instantly view FPS, total frame count, duration, and resolution upon loading a video.
- **Real-Time Progress:** Track extraction progress with a smooth progress bar, completion percentage, and frame processing counts.
- **Multithreaded Processing:** Ensures the UI remains responsive while extraction runs in the background.

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher.

### Setup Steps
1. Clone the repository or download the source code.
2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv .venv
   
   # Windows:
   .venv\Scripts\activate
   
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   pip install PySide6 opencv-python
   ```

## 💻 Usage

To launch the application, run:
```bash
python frameforge.py
```

1. Click the designated drop zone or drag and drop a video file onto the window.
2. Tweak your desired extraction settings (Format, Frame Interval, Quality, Output Prefix).
3. Select an output folder (defaults to a new folder next to the source video).
4. Click **⚡ Extract Frames** to start processing.
5. Once completed, you can easily open the destination folder directly from the app.

## 📦 Building an Executable

You can package FrameForge into a standalone executable using [PyInstaller](https://pyinstaller.org/):

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build using the provided spec file:
   ```bash
   pyinstaller FrameForge.spec
   ```
The generated executable will be located in the `dist/` directory.

## 📄 License
This project is licensed under the MIT License.
