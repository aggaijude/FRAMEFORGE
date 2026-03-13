"""
FrameForge - Video to Image Converter
Premium Desktop App | PySide6 + OpenCV
Install: pip install PySide6 opencv-python
Run:     python frameforge.py
"""

import sys
import os
import cv2
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QComboBox, QSpinBox,
    QProgressBar, QFrame, QSlider, QCheckBox, QLineEdit,
    QGroupBox, QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt, QThread, Signal, QPropertyAnimation, QEasingCurve, QRect, QTimer
from PySide6.QtGui import QFont, QFontDatabase, QPalette, QColor, QPixmap, QImage, QPainter, QLinearGradient


# ─────────────────────────────────────────────
#  WORKER THREAD — runs extraction off UI thread
# ─────────────────────────────────────────────
class ExtractWorker(QThread):
    progress      = Signal(int)          # 0-100
    frame_done    = Signal(int, int)     # current, total
    finished      = Signal(str)          # output folder
    error         = Signal(str)

    def __init__(self, video_path, output_dir, fmt, every_n, prefix, quality):
        super().__init__()
        self.video_path = video_path
        self.output_dir = output_dir
        self.fmt        = fmt            # "PNG" | "JPG" | "BMP" | "WEBP"
        self.every_n    = every_n        # extract every N frames
        self.prefix     = prefix         # filename prefix
        self.quality    = quality        # JPEG quality 1-100
        self._stop      = False

    def stop(self):
        self._stop = True

    def run(self):
        try:
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                self.error.emit("Cannot open video file. Make sure it's a valid video.")
                return

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            os.makedirs(self.output_dir, exist_ok=True)

            ext    = self.fmt.lower()
            saved  = 0
            frame_idx = 0

            encode_params = []
            if self.fmt == "JPG":
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, self.quality]
            elif self.fmt == "PNG":
                encode_params = [cv2.IMWRITE_PNG_COMPRESSION, 1]  # fast compression
            elif self.fmt == "WEBP":
                encode_params = [cv2.IMWRITE_WEBP_QUALITY, self.quality]

            while True:
                if self._stop:
                    break
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_idx % self.every_n == 0:
                    # Zero-padded sequential filename: frame_00001.png
                    digits = max(5, len(str(total_frames)))
                    fname  = f"{self.prefix}{str(saved + 1).zfill(digits)}.{ext}"
                    fpath  = os.path.join(self.output_dir, fname)
                    cv2.imwrite(fpath, frame, encode_params)
                    saved += 1

                frame_idx += 1
                pct = int((frame_idx / max(total_frames, 1)) * 100)
                self.progress.emit(pct)
                self.frame_done.emit(frame_idx, total_frames)

            cap.release()
            self.finished.emit(self.output_dir)

        except Exception as e:
            self.error.emit(str(e))


# ─────────────────────────────────────────────
#  STYLED WIDGETS
# ─────────────────────────────────────────────
STYLE = """
QMainWindow, QWidget#root {
    background-color: #0a0a0a;
}
QWidget {
    background-color: #0a0a0a;
    color: #f0f0f0;
    font-family: 'Segoe UI', sans-serif;
}
/* ── Cards ── */
QFrame#card {
    background-color: #111111;
    border: 1px solid #222222;
    border-radius: 12px;
}
/* ── Drop Zone ── */
QFrame#dropzone {
    background-color: #0e0e0e;
    border: 2px dashed #333333;
    border-radius: 16px;
}
QFrame#dropzone:hover {
    border-color: #ffffff;
}
/* ── Primary Button ── */
QPushButton#primary {
    background-color: #ffffff;
    color: #000000;
    border: none;
    border-radius: 8px;
    padding: 12px 28px;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.5px;
}
QPushButton#primary:hover {
    background-color: #e0e0e0;
}
QPushButton#primary:pressed {
    background-color: #c0c0c0;
}
QPushButton#primary:disabled {
    background-color: #2a2a2a;
    color: #555555;
}
/* ── Ghost Button ── */
QPushButton#ghost {
    background-color: transparent;
    color: #888888;
    border: 1px solid #2a2a2a;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 13px;
}
QPushButton#ghost:hover {
    border-color: #666666;
    color: #ffffff;
}
/* ── Danger Button ── */
QPushButton#danger {
    background-color: transparent;
    color: #ff4444;
    border: 1px solid #3a1a1a;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 13px;
}
QPushButton#danger:hover {
    background-color: #3a1a1a;
    border-color: #ff4444;
}
/* ── Combo / Spin ── */
QComboBox, QSpinBox, QLineEdit {
    background-color: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 6px;
    padding: 8px 12px;
    color: #f0f0f0;
    font-size: 13px;
}
QComboBox:focus, QSpinBox:focus, QLineEdit:focus {
    border-color: #ffffff;
}
QComboBox::drop-down {
    border: none;
    padding-right: 10px;
}
QComboBox QAbstractItemView {
    background-color: #161616;
    border: 1px solid #2a2a2a;
    selection-background-color: #2a2a2a;
    color: #f0f0f0;
}
/* ── Progress Bar ── */
QProgressBar {
    background-color: #161616;
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #ffffff, stop:1 #aaaaaa);
    border-radius: 4px;
}
/* ── Labels ── */
QLabel#title {
    font-size: 28px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -1px;
}
QLabel#subtitle {
    font-size: 12px;
    color: #444444;
    letter-spacing: 3px;
}
QLabel#section {
    font-size: 11px;
    font-weight: 600;
    color: #555555;
    letter-spacing: 2px;
}
QLabel#stat-num {
    font-size: 24px;
    font-weight: 700;
    color: #ffffff;
}
QLabel#stat-label {
    font-size: 10px;
    color: #444444;
    letter-spacing: 1px;
}
QLabel#status-ok {
    color: #44ff88;
    font-size: 12px;
}
QLabel#status-err {
    color: #ff4444;
    font-size: 12px;
}
/* ── Scrollbar ── */
QScrollBar:vertical {
    background: #0a0a0a;
    width: 6px;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #2a2a2a;
    border-radius: 3px;
}
"""


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class FrameForge(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FrameForge")
        self.setMinimumSize(760, 680)
        self.resize(860, 740)
        self.setStyleSheet(STYLE)

        self.video_path   = ""
        self.output_dir   = ""
        self.worker       = None
        self.video_info   = {}

        self._build_ui()

    # ── UI CONSTRUCTION ─────────────────────
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Header
        layout.addWidget(self._header())
        # Divider
        layout.addWidget(self._divider())
        # Drop zone
        layout.addWidget(self._drop_zone())
        # Stats row
        self.stats_frame = self._stats_row()
        self.stats_frame.setVisible(False)
        layout.addWidget(self.stats_frame)
        # Settings
        layout.addWidget(self._settings_card())
        # Progress
        layout.addWidget(self._progress_card())
        # Action buttons
        layout.addLayout(self._action_row())

    def _header(self):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0,0,0,0)

        left = QVBoxLayout()
        title = QLabel("FrameForge")
        title.setObjectName("title")
        sub = QLabel("VIDEO TO IMAGE SEQUENCE CONVERTER")
        sub.setObjectName("subtitle")
        left.addWidget(title)
        left.addWidget(sub)

        h.addLayout(left)
        h.addStretch()

        badge = QLabel("v1.0")
        badge.setStyleSheet("background:#1a1a1a; color:#444; border-radius:4px; padding:4px 10px; font-size:11px;")
        h.addWidget(badge)
        return w

    def _divider(self):
        d = QFrame()
        d.setFrameShape(QFrame.HLine)
        d.setStyleSheet("background:#1a1a1a; border:none; height:1px; max-height:1px;")
        return d

    def _drop_zone(self):
        self.drop_frame = QFrame()
        self.drop_frame.setObjectName("dropzone")
        self.drop_frame.setMinimumHeight(110)
        self.drop_frame.setMaximumHeight(130)
        self.drop_frame.setCursor(Qt.PointingHandCursor)

        v = QVBoxLayout(self.drop_frame)
        v.setAlignment(Qt.AlignCenter)

        self.drop_icon = QLabel("▶")
        self.drop_icon.setStyleSheet("font-size:28px; color:#2a2a2a;")
        self.drop_icon.setAlignment(Qt.AlignCenter)

        self.drop_label = QLabel("Click to select video  ·  or drag & drop")
        self.drop_label.setStyleSheet("font-size:13px; color:#444444;")
        self.drop_label.setAlignment(Qt.AlignCenter)

        self.drop_sub = QLabel("MP4  ·  AVI  ·  MOV  ·  MKV  ·  WMV  ·  FLV")
        self.drop_sub.setStyleSheet("font-size:10px; color:#2a2a2a; letter-spacing:2px;")
        self.drop_sub.setAlignment(Qt.AlignCenter)

        v.addWidget(self.drop_icon)
        v.addWidget(self.drop_label)
        v.addWidget(self.drop_sub)

        # Make clickable
        self.drop_frame.mousePressEvent = lambda e: self._browse_video()
        self.setAcceptDrops(True)
        return self.drop_frame

    def _stats_row(self):
        frame = QFrame()
        frame.setObjectName("card")
        h = QHBoxLayout(frame)
        h.setContentsMargins(24, 16, 24, 16)
        h.setSpacing(0)

        self.stat_fps    = self._stat_widget("FPS",    "--")
        self.stat_frames = self._stat_widget("FRAMES", "--")
        self.stat_dur    = self._stat_widget("DURATION","--")
        self.stat_res    = self._stat_widget("RESOLUTION","--")

        for s in [self.stat_fps, self.stat_frames, self.stat_dur, self.stat_res]:
            h.addWidget(s)
            h.addWidget(self._vert_divider())
        h.takeAt(h.count()-1)  # remove last divider

        return frame

    def _stat_widget(self, label, value):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 0, 16, 0)
        v.setAlignment(Qt.AlignCenter)
        num = QLabel(value)
        num.setObjectName("stat-num")
        num.setAlignment(Qt.AlignCenter)
        lbl = QLabel(label)
        lbl.setObjectName("stat-label")
        lbl.setAlignment(Qt.AlignCenter)
        v.addWidget(num)
        v.addWidget(lbl)
        w._num = num  # reference for updates
        return w

    def _vert_divider(self):
        d = QFrame()
        d.setFrameShape(QFrame.VLine)
        d.setStyleSheet("background:#1e1e1e; border:none; width:1px;")
        d.setMaximumWidth(1)
        return d

    def _settings_card(self):
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        sec = QLabel("EXTRACTION SETTINGS")
        sec.setObjectName("section")
        layout.addWidget(sec)

        row1 = QHBoxLayout()
        row1.setSpacing(16)

        # Format
        fmt_group = self._setting_group("Output Format")
        self.fmt_combo = QComboBox()
        self.fmt_combo.addItems(["PNG", "JPG", "BMP", "WEBP"])
        fmt_group.layout().addWidget(self.fmt_combo)
        row1.addWidget(fmt_group)

        # Every N frames
        every_group = self._setting_group("Extract Every N Frames")
        self.every_spin = QSpinBox()
        self.every_spin.setRange(1, 120)
        self.every_spin.setValue(1)
        self.every_spin.setSuffix("  frame(s)")
        every_group.layout().addWidget(self.every_spin)
        row1.addWidget(every_group)

        # Quality
        qual_group = self._setting_group("JPG/WEBP Quality")
        self.qual_spin = QSpinBox()
        self.qual_spin.setRange(1, 100)
        self.qual_spin.setValue(95)
        self.qual_spin.setSuffix("  %")
        qual_group.layout().addWidget(self.qual_spin)
        row1.addWidget(qual_group)

        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(16)

        # Filename prefix
        prefix_group = self._setting_group("Filename Prefix")
        self.prefix_edit = QLineEdit("frame_")
        prefix_group.layout().addWidget(self.prefix_edit)
        row2.addWidget(prefix_group)

        # Output folder
        out_group = self._setting_group("Output Folder")
        out_row = QHBoxLayout()
        out_row.setSpacing(8)
        self.out_edit = QLineEdit()
        self.out_edit.setPlaceholderText("Same folder as video (default)")
        self.out_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse")
        browse_btn.setObjectName("ghost")
        browse_btn.setFixedWidth(80)
        browse_btn.clicked.connect(self._browse_output)
        out_row.addWidget(self.out_edit)
        out_row.addWidget(browse_btn)
        out_group.layout().addLayout(out_row)
        row2.addWidget(out_group, 2)

        layout.addLayout(row2)

        # Format quality note
        self.fmt_combo.currentTextChanged.connect(self._on_fmt_change)
        return card

    def _setting_group(self, label):
        g = QWidget()
        v = QVBoxLayout(g)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
        lbl = QLabel(label)
        lbl.setObjectName("section")
        v.addWidget(lbl)
        return g

    def _progress_card(self):
        card = QFrame()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(24, 20, 24, 20)
        v.setSpacing(10)

        top = QHBoxLayout()
        self.progress_label = QLabel("Ready to extract")
        self.progress_label.setStyleSheet("font-size:13px; color:#666;")
        self.pct_label = QLabel("0%")
        self.pct_label.setStyleSheet("font-size:13px; color:#444; font-weight:600;")
        top.addWidget(self.progress_label)
        top.addStretch()
        top.addWidget(self.pct_label)
        v.addLayout(top)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(6)
        v.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setObjectName("status-ok")
        v.addWidget(self.status_label)

        return card

    def _action_row(self):
        row = QHBoxLayout()
        row.setSpacing(12)

        self.start_btn = QPushButton("⚡  Extract Frames")
        self.start_btn.setObjectName("primary")
        self.start_btn.setEnabled(False)
        self.start_btn.clicked.connect(self._start_extraction)

        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("danger")
        self.stop_btn.setVisible(False)
        self.stop_btn.clicked.connect(self._stop_extraction)

        self.open_btn = QPushButton("Open Output Folder")
        self.open_btn.setObjectName("ghost")
        self.open_btn.setVisible(False)
        self.open_btn.clicked.connect(self._open_output)

        row.addWidget(self.start_btn)
        row.addWidget(self.stop_btn)
        row.addStretch()
        row.addWidget(self.open_btn)
        return row

    # ── DRAG & DROP ─────────────────────────
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self.drop_frame.setStyleSheet(
                "background:#0e0e0e; border:2px dashed #ffffff; border-radius:16px;")

    def dragLeaveEvent(self, e):
        self.drop_frame.setStyleSheet("")
        self.drop_frame.setObjectName("dropzone")
        self.drop_frame.setStyleSheet(STYLE.split("QFrame#dropzone {")[1].split("}")[0])

    def dropEvent(self, e):
        self.drop_frame.setObjectName("dropzone")
        urls = e.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if self._is_video(path):
                self._load_video(path)
            else:
                self._set_status("Not a supported video file.", error=True)

    # ── FILE HELPERS ────────────────────────
    def _is_video(self, path):
        return path.lower().endswith((".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv", ".m4v", ".ts"))

    def _browse_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Video File", "",
            "Video Files (*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.m4v *.ts);;All Files (*)"
        )
        if path:
            self._load_video(path)

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.output_dir = folder
            self.out_edit.setText(folder)

    def _load_video(self, path):
        self.video_path = path
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            self._set_status("Cannot read video file.", error=True)
            return

        fps    = cap.get(cv2.CAP_PROP_FPS)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        w      = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h      = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        dur    = frames / fps if fps > 0 else 0
        cap.release()

        self.video_info = {"fps": fps, "frames": frames, "w": w, "h": h, "dur": dur}

        # Update drop zone
        name = os.path.basename(path)
        self.drop_label.setText(f"✓  {name}")
        self.drop_label.setStyleSheet("font-size:13px; color:#ffffff; font-weight:600;")
        self.drop_icon.setText("🎬")

        # Update stats
        self.stat_fps._num.setText(f"{fps:.1f}")
        self.stat_frames._num.setText(f"{frames:,}")
        mins = int(dur // 60); secs = int(dur % 60)
        self.stat_dur._num.setText(f"{mins}:{secs:02d}")
        self.stat_res._num.setText(f"{w}×{h}")
        self.stats_frame.setVisible(True)

        # Default output dir
        if not self.output_dir:
            base = os.path.splitext(path)[0] + "_frames"
            self.out_edit.setText(base)

        self.start_btn.setEnabled(True)
        self._set_status(f"Loaded: {name}", error=False)

    def _on_fmt_change(self, fmt):
        self.qual_spin.setEnabled(fmt in ("JPG", "WEBP"))

    # ── EXTRACTION ──────────────────────────
    def _start_extraction(self):
        if not self.video_path:
            return

        out_dir = self.out_edit.text().strip() or (os.path.splitext(self.video_path)[0] + "_frames")
        prefix  = self.prefix_edit.text().strip() or "frame_"
        fmt     = self.fmt_combo.currentText()
        every_n = self.every_spin.value()
        quality = self.qual_spin.value()

        self.output_dir = out_dir
        self.start_btn.setEnabled(False)
        self.stop_btn.setVisible(True)
        self.open_btn.setVisible(False)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Extracting frames…")
        self._set_status("", error=False)

        self.worker = ExtractWorker(self.video_path, out_dir, fmt, every_n, prefix, quality)
        self.worker.progress.connect(self._on_progress)
        self.worker.frame_done.connect(self._on_frame_done)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.start()

    def _stop_extraction(self):
        if self.worker:
            self.worker.stop()
            self.stop_btn.setVisible(False)
            self.start_btn.setEnabled(True)
            self.progress_label.setText("Stopped.")
            self._set_status("Extraction stopped by user.", error=False)

    def _open_output(self):
        import subprocess
        if os.path.isdir(self.output_dir):
            subprocess.Popen(f'explorer "{self.output_dir}"', shell=True)

    def _on_progress(self, pct):
        self.progress_bar.setValue(pct)
        self.pct_label.setText(f"{pct}%")

    def _on_frame_done(self, current, total):
        self.progress_label.setText(f"Processing frame {current:,} of {total:,}")

    def _on_finished(self, folder):
        self.progress_bar.setValue(100)
        self.pct_label.setText("100%")
        self.progress_label.setText("Extraction complete!")
        self.stop_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self.open_btn.setVisible(True)
        self._set_status(f"✓ Saved to: {folder}", error=False)

    def _on_error(self, msg):
        self.stop_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self._set_status(f"Error: {msg}", error=True)

    def _set_status(self, msg, error=False):
        self.status_label.setText(msg)
        self.status_label.setObjectName("status-err" if error else "status-ok")
        self.status_label.setStyleSheet("color: #ff4444;" if error else "color: #44ff88;")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("FrameForge")

    window = FrameForge()
    window.show()
    sys.exit(app.exec())