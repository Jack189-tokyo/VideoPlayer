import sys
import numpy as np
import threading
import time
import random
import math
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QSlider, QListWidget, QComboBox
)
from PyQt5.QtGui import QImage, QPixmap, QPainter, QColor
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from ffpyplayer.player import MediaPlayer


class FullVideoPlayer(QWidget):
    frame_ready = pyqtSignal(np.ndarray)
    position_changed = pyqtSignal(float)

    def __init__(self):

        # 格式选择下拉菜单
        self.format_combo = QComboBox()
        self.format_combo.addItems(
            ["视频转码 (MP4)", "音频提取 (MP3)", "音频转换 (MP3)", "音频转换 (AAC)", "音频转换 (WAV)"])
        self.format_combo.setStyleSheet("background-color: #222; color: white; border: 1px solid #555;")


        violet_slider_style = """
        QSlider::groove:horizontal {
            border: 1px solid #999999;
            height: 8px;
            background: #dda0dd;   /* 紫罗兰色槽 */
            margin: 2px 0;
        }
        QSlider::handle:horizontal {
            background: #ba55d3;   /* 深紫罗兰色滑块 */
            border: 1px solid #5c5c5c;
            width: 18px;
            margin: -4px 0;
            border-radius: 9px;
        }
        QSlider::sub-page:horizontal {
            background: #ee82ee;   /* 浅紫罗兰色已播放部分 */
            border: 1px solid #777;
            height: 8px;
        }
        """

        # 音量控制
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)   # 音量范围 0 - 100
        self.volume_slider.setValue(50)       # 默认 50%
        self.volume_slider.valueChanged.connect(self.change_volume)
        self.volume_slider.setStyleSheet(violet_slider_style)


        # 播放列表（默认隐藏）
        self.playlist = QListWidget()
        self.playlist.setFixedWidth(200)
        self.playlist.setStyleSheet("background-color: #111; color: white;")
        self.playlist.itemDoubleClicked.connect(self.play_selected)
        self.playlist.setVisible(False)

        # 悬浮流星按钮
        self.meteor_btn = QPushButton("☄")
        self.meteor_btn.setStyleSheet("""
            QPushButton {
                background-color: #222;
                color: white;
                border-radius: 20px;
                font-size: 18px;
                padding: 10px;
            }
        """)
        self.meteor_btn.setFixedSize(40, 40)
        self.meteor_btn.clicked.connect(self.toggle_sidebar)

        # 收起按钮（放在侧边栏里）
        self.collapse_btn = QPushButton("收起")
        self.collapse_btn.setStyleSheet("background-color: #333; color: white;")
        self.collapse_btn.clicked.connect(self.toggle_sidebar)

        super().__init__()
        self.setWindowTitle("星空视频播放器 Demo")
        self.setGeometry(100, 100, 1000, 700)


        # 设置黑色背景
        self.setStyleSheet("background-color: black;")

        # 视频显示区
        self.label = QLabel("视频画面显示区")
        from PyQt5.QtWidgets import QSizePolicy
        self.label.setMinimumSize(800, 450)
        self.label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.label.setStyleSheet("background-color: black; color: white;")

        # 播放器
        self.player = None
        self.play_thread = None
        self.playing = False
        self.speed = 1.0

        # 播放列表
        self.playlist = QListWidget()
        self.playlist.setFixedWidth(200)
        self.playlist.setStyleSheet("background-color: #111; color: white;")
        self.playlist.itemDoubleClicked.connect(self.play_selected)

        # 控制按钮
        self.open_btn = QPushButton("打开视频")
        self.play_btn = QPushButton("播放")
        self.pause_btn = QPushButton("暂停/恢复")
        self.screenshot_btn = QPushButton("截图")
        self.convert_btn = QPushButton("格式转换")  # 新增按钮
        self.extract_audio_btn = QPushButton("提取音频")
        self.extract_audio_btn.setStyleSheet("background-color: #222; color: white; border: 1px solid #555;")
        self.extract_audio_btn.clicked.connect(self.handle_extract_audio)
        self.convert_audio_btn = QPushButton("音频转换")
        self.convert_audio_btn.setStyleSheet("background-color: #222; color: white; border: 1px solid #555;")
        self.convert_audio_btn.clicked.connect(self.handle_audio_conversion)

        # 执行按钮
        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.setStyleSheet("background-color: #444; color: white; border: 1px solid #555;")
        self.convert_btn.clicked.connect(self.handle_conversion)


        for btn in [self.open_btn, self.play_btn, self.pause_btn, self.screenshot_btn, self.convert_btn]:
            btn.setStyleSheet("background-color: #222; color: white; border: 1px solid #555;")

        self.open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.play_video)
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.screenshot_btn.clicked.connect(self.take_screenshot)
        self.convert_btn.clicked.connect(self.handle_conversion)  # 绑定转换函数

        # 倍速控制
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(5, 20)
        self.speed_slider.setValue(10)
        self.speed_slider.valueChanged.connect(self.change_speed)
        self.speed_slider.setStyleSheet(violet_slider_style)

        # 播放进度条
        self.progress_slider = QSlider(Qt.Horizontal)
        self.progress_slider.setRange(0, 1000)
        self.progress_slider.sliderReleased.connect(self.seek_video)
        self.progress_slider.setStyleSheet(violet_slider_style)

        # 布局
        # 控制区按钮布局
        control_layout = QHBoxLayout()
        control_layout.addWidget(self.open_btn)
        control_layout.addWidget(self.play_btn)
        control_layout.addWidget(self.pause_btn)
        control_layout.addWidget(self.screenshot_btn)
        control_layout.addWidget(self.convert_btn)
        control_layout.addWidget(self.extract_audio_btn)
        control_layout.addWidget(self.convert_audio_btn)
        control_layout.addWidget(self.format_combo)
        control_layout.addWidget(self.convert_btn)


        # 右侧侧边栏布局（包含播放列表和收起按钮）
        right_layout = QVBoxLayout()
        right_layout.addWidget(self.playlist)
        right_layout.addWidget(self.collapse_btn)  # 收起按钮，点击后隐藏侧边栏

        # 主视频区 + 右侧侧边栏
        layout = QHBoxLayout()
        layout.addWidget(self.label)
        layout.addLayout(right_layout)

        # 主界面整体布局
        main_layout = QVBoxLayout()
        main_layout.addLayout(layout)
        main_layout.addLayout(control_layout)
        main_layout.addWidget(QLabel("倍速控制 (0.5x - 2.0x)", self, styleSheet="color:white;"))
        main_layout.addWidget(self.speed_slider)
        main_layout.addWidget(QLabel("播放进度", self, styleSheet="color:white;"))
        main_layout.addWidget(self.progress_slider)
        main_layout.addWidget(QLabel("音量控制", self, styleSheet="color:white;"))
        main_layout.addWidget(self.volume_slider)

        # 悬浮流星按钮（默认显示在右下角）
        main_layout.addWidget(self.meteor_btn, alignment=Qt.AlignRight)

        self.setLayout(main_layout)

        # 信号连接
        self.frame_ready.connect(self.update_frame)
        self.position_changed.connect(self.update_progress)

        # 星空效果：每颗星星有独立频率和相位
        self.stars = [
            (random.randint(0, 1000), random.randint(0, 700), random.randint(1, 3),
             random.uniform(0.5, 2.0), random.uniform(0, math.pi * 2),
             random.randint(100, 200), random.randint(50, 120))  # x, y, r, freq, phase, max_brightness, min_brightness
            for _ in range(120)
        ]

        self.phase = 0

        # 定时器刷新星空
        self.star_timer = QTimer()
        self.star_timer.timeout.connect(self.update)
        self.star_timer.start(50)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        for x, y, r, freq, phase, max_b, min_b in self.stars:
            # 呼吸亮度：在 min_b 和 max_b 之间波动
            brightness = int((math.sin(self.phase * freq + phase) + 1) / 2 * (max_b - min_b) + min_b)
            painter.setBrush(QColor(brightness, brightness, brightness))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(x, y, r, r)
        self.phase += 0.1

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mov)")
        if file_path:
            self.playlist.addItem(file_path)

    def play_selected(self, item):
        self.start_player(item.text())

    def play_video(self):
        if self.playlist.count() > 0:
            self.start_player(self.playlist.item(0).text())

    def start_player(self, file_path):
        if self.player:
            self.playing = False
            if self.play_thread and self.play_thread.is_alive():
                self.play_thread.join(timeout=1.0)
            self.player.close_player()
            self.player = None

        # Audio as the sync reference
        self.player = MediaPlayer(file_path, ff_opts={'paused': False, 'sync': 'audio'})
        self.playing = True
        self.play_thread = threading.Thread(target=self._play_loop, daemon=True)
        self.play_thread.start()

    def toggle_pause(self):
        if not self.player:
            return
        if self.playing:
            self.player.set_pause(True)
            self.playing = False
        else:
            self.player.set_pause(False)
            self.playing = True
            if not self.play_thread or not self.play_thread.is_alive():
                self.play_thread = threading.Thread(target=self._play_loop)
                self.play_thread.daemon = True
                self.play_thread.start()

    def _play_loop(self):
        while self.playing and self.player:
            frame, val = self.player.get_frame()

            # EOF handling
            if val == 'eof':
                break

            if frame is not None:
                img, t = frame
                w, h = img.get_size()
                data = img.to_bytearray()[0]
                arr = np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)
                self.frame_ready.emit(arr)

            # Update progress when pts is provided
            if isinstance(val, dict) and 'pts' in val:
                self.position_changed.emit(val['pts'])

            # Crucial: pace rendering using ffpyplayer's suggested delay
            if isinstance(val, float):
                # val is the sleep time to keep A/V sync; ensure non-negative
                time.sleep(max(0.0, val))
            else:
                # Small fallback delay to avoid a tight loop
                time.sleep(0.005)

    def update_frame(self, arr):
        h, w, _ = arr.shape
        bytes_per_line = w * 3
        qimg = QImage(arr.copy(), w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)

        # 获取当前 label 尺寸
        label_size = self.label.size()
        if label_size.width() > 800 or label_size.height() > 450:
            # 放大窗口时，自适应缩放
            scaled = pixmap.scaled(label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        else:
            # 初始窗口时，保持原始大小
            scaled = pixmap.scaled(800, 450, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        self.label.setPixmap(scaled)

    def update_progress(self, pts):
        self.progress_slider.setValue(int(pts * 10))

    def seek_video(self):
        if self.player:
            pos = self.progress_slider.value() / 10.0
            self.player.seek(pos, relative=False)

    def change_speed(self):
        # 只改变视频刷新速度，不影响音频
        self.speed = self.speed_slider.value() / 10.0
        print("当前视频倍速:", self.speed)

    def take_screenshot(self):
        pixmap = self.label.pixmap()
        if pixmap:
            pixmap.save("screenshot.png")
            print("截图已保存为 screenshot.png")

    def toggle_sidebar(self):
        if self.playlist.isVisible():
            # 收起侧边栏
            self.playlist.setVisible(False)
            self.collapse_btn.setVisible(False)
            self.meteor_btn.setVisible(True)
        else:
            # 展开侧边栏
            self.playlist.setVisible(True)
            self.collapse_btn.setVisible(True)
            self.meteor_btn.setVisible(False)
    def handle_conversion(self):
        if self.playlist.count() == 0:
            print("没有视频可转换")
            return
        input_path = self.playlist.item(0).text()
        # 输出文件名加上 _converted 后缀
        output_path = input_path.rsplit('.', 1)[0] + "_converted.mp4"
        self.convert_video(input_path, output_path)

    def convert_video(self, input_path, output_path):
        """
        使用 FFmpeg 快速转封装，不重新编码
        """
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-c", "copy",  # 不重新编码，直接拷贝视频和音频流
            "-y",  # 覆盖输出文件
            output_path
        ]
        try:
            subprocess.run(cmd)
            print(f"视频已快速转封装完成: {output_path}")
        except Exception as e:
            print("视频转封装失败:", e)

    def change_volume(self):
        if self.player:
            volume = self.volume_slider.value() / 100.0   # 转换为 0.0 - 1.0
            self.player.set_volume(volume)
            print(f"当前音量: {self.volume_slider.value()}%")

    def handle_extract_audio(self):
        if self.playlist.count() == 0:
            print("没有视频可提取音频")
            return
        input_path = self.playlist.item(0).text()
        # 输出文件名加上 _audio.mp3 后缀
        output_path = input_path.rsplit('.', 1)[0] + "_audio.mp3"
        self.extract_audio(input_path, output_path)

    def extract_audio(self, input_path, output_path, codec="mp3"):
        """
        使用 FFmpeg 提取音频
        """
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-vn",  # 不要视频流
            "-acodec", codec,  # 音频编码器
            output_path
        ]
        try:
            subprocess.run(cmd, check=True)
            print(f"音频已提取完成: {output_path}")
        except subprocess.CalledProcessError as e:
            print("音频提取失败:", e)

    def handle_audio_conversion(self):
        if self.playlist.count() == 0:
            print("没有视频可转换音频")
            return
        input_path = self.playlist.item(0).text()
        # 输出文件名加上 _converted_audio.mp3 后缀
        output_path = input_path.rsplit('.', 1)[0] + "_converted_audio.mp3"
        self.convert_audio(input_path, output_path)

    def convert_audio(self, input_path, output_path, codec="mp3"):
        """
        使用 FFmpeg 转换音频格式
        """
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-vn",  # 不要视频流
            "-acodec", codec,  # 音频编码器
            "-y",  # 覆盖输出文件
            output_path
        ]
        try:
            subprocess.run(cmd)
            print(f"音频已转换完成: {output_path}")
        except Exception as e:
            print("音频转换失败:", e)

    def handle_conversion(self):
        if self.playlist.count() == 0:
            print("没有文件可转换")
            return

        input_path = self.playlist.item(0).text()
        choice = self.format_combo.currentText()

        if choice == "视频转码 (MP4)":
            output_path = input_path.rsplit('.', 1)[0] + "_converted.mp4"
            self.convert_video(input_path, output_path)

        elif choice == "音频提取 (MP3)":
            output_path = input_path.rsplit('.', 1)[0] + "_audio.mp3"
            self.extract_audio(input_path, output_path, codec="mp3")

        elif choice == "音频转换 (MP3)":
            output_path = input_path.rsplit('.', 1)[0] + "_converted_audio.mp3"
            self.convert_audio(input_path, output_path, codec="mp3")

        elif choice == "音频转换 (AAC)":
            output_path = input_path.rsplit('.', 1)[0] + "_converted_audio.aac"
            self.convert_audio(input_path, output_path, codec="aac")

        elif choice == "音频转换 (WAV)":
            output_path = input_path.rsplit('.', 1)[0] + "_converted_audio.wav"
            self.convert_audio(input_path, output_path, codec="pcm_s16le")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = FullVideoPlayer()
    player.show()
    sys.exit(app.exec_())
