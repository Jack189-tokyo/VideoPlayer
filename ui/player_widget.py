"""
视频播放器控件
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QSlider, QStyle, QSizePolicy, QFrame,
                             QComboBox, QToolButton)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor
from PyQt5.QtMultimedia import QMediaPlayer
from PyQt5.QtMultimediaWidgets import QVideoWidget

class PlayerWidget(QWidget):

    # 定义信号
    playClicked = pyqtSignal()
    pauseClicked = pyqtSignal()
    stopClicked = pyqtSignal()
    volumeChanged = pyqtSignal(int)
    speedChanged = pyqtSignal(float)
    screenshotRequested = pyqtSignal()
    fullscreenRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.media_player = None
        self.is_seeking = False
        self.current_volume = 50
        self.current_speed = 1.0
        self.video_loaded = False

        self.init_ui()
        self.init_connections()

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 视频显示区域
        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumSize(640, 360)

        # 视频占位符
        self.placeholder = QLabel("🎬 视频播放器")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet("""
            QLabel {
                font-size: 24px;
                color: #888;
                background-color: #1a1a1a;
                border: 2px dashed #444;
                border-radius: 5px;
            }
        """)
        self.placeholder.setMinimumSize(640, 360)

        layout.addWidget(self.placeholder)
        layout.addWidget(self.video_widget)
        self.video_widget.hide()

        # 控制面板
        control_panel = QWidget()
        control_panel.setMinimumHeight(80)
        control_panel.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                border-top: 1px solid #444;
            }
        """)

        control_layout = QVBoxLayout(control_panel)
        control_layout.setContentsMargins(10, 5, 10, 5)

        # 进度条区域
        progress_layout = QHBoxLayout()

        self.time_label = QLabel("00:00")
        self.time_label.setFixedWidth(50)
        self.time_label.setStyleSheet("color: #ccc;")
        progress_layout.addWidget(self.time_label)

        self.progress_slider = QSlider(Qt.Horizontal)
        self.progress_slider.setRange(0, 100)
        self.progress_slider.setValue(0)
        self.progress_slider.setEnabled(False)
        progress_layout.addWidget(self.progress_slider, 1)

        self.duration_label = QLabel("00:00")
        self.duration_label.setFixedWidth(50)
        self.duration_label.setStyleSheet("color: #ccc;")
        progress_layout.addWidget(self.duration_label)

        control_layout.addLayout(progress_layout)

        # 按钮控制区域
        button_layout = QHBoxLayout()

        # 播放控制按钮
        self.play_btn = QPushButton("播放")
        self.play_btn.setFixedSize(80, 30)
        self.play_btn.setEnabled(False)
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d7;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:disabled {
                background-color: #555;
                color: #999;
            }
            QPushButton:hover:!disabled {
                background-color: #106ebe;
            }
        """)
        button_layout.addWidget(self.play_btn)

        self.stop_btn = QPushButton("停止")
        self.stop_btn.setFixedSize(80, 30)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)

        # 音量控制
        button_layout.addSpacing(20)

        volume_icon = QLabel("🔊")
        button_layout.addWidget(volume_icon)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(self.current_volume)
        self.volume_slider.setFixedWidth(100)
        button_layout.addWidget(self.volume_slider)

        # 倍速控制
        button_layout.addSpacing(20)

        speed_label = QLabel("倍速:")
        speed_label.setStyleSheet("color: #ccc;")
        button_layout.addWidget(speed_label)

        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x"])
        self.speed_combo.setCurrentText("1.0x")
        self.speed_combo.setFixedWidth(80)
        self.speed_combo.setEnabled(False)
        button_layout.addWidget(self.speed_combo)

        button_layout.addStretch(1)

        # 功能按钮
        self.screenshot_btn = QPushButton("截图")
        self.screenshot_btn.setFixedSize(80, 30)
        self.screenshot_btn.setEnabled(False)
        button_layout.addWidget(self.screenshot_btn)

        self.fullscreen_btn = QPushButton("全屏")
        self.fullscreen_btn.setFixedSize(80, 30)
        button_layout.addWidget(self.fullscreen_btn)

        control_layout.addLayout(button_layout)
        layout.addWidget(control_panel)

    def init_connections(self):
        """初始化信号连接"""
        self.play_btn.clicked.connect(self.toggle_play_pause)
        self.stop_btn.clicked.connect(self.stop_clicked)
        self.screenshot_btn.clicked.connect(self.screenshotRequested)
        self.fullscreen_btn.clicked.connect(self.fullscreenRequested)
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        self.progress_slider.sliderMoved.connect(self.on_progress_moved)
        self.progress_slider.sliderPressed.connect(self.on_progress_pressed)
        self.progress_slider.sliderReleased.connect(self.on_progress_released)
        self.speed_combo.currentTextChanged.connect(self.on_speed_changed)

    def set_media_player(self, media_player):
        """设置媒体播放器"""
        self.media_player = media_player

        if media_player:
            # 连接信号
            media_player.stateChanged.connect(self.on_player_state_changed)
            media_player.positionChanged.connect(self.on_player_position_changed)
            media_player.durationChanged.connect(self.on_player_duration_changed)
            media_player.volumeChanged.connect(self.on_player_volume_changed)

            # 设置视频输出
            media_player.setVideoOutput(self.video_widget)

    def set_video_loaded(self, loaded):
        """设置视频加载状态"""
        self.video_loaded = loaded

        if loaded:
            self.play_btn.setEnabled(True)
            self.stop_btn.setEnabled(True)
            self.screenshot_btn.setEnabled(True)
            self.speed_combo.setEnabled(True)

            # 显示视频控件
            self.video_widget.show()
            self.placeholder.hide()
        else:
            self.play_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
            self.screenshot_btn.setEnabled(False)
            self.speed_combo.setEnabled(False)

            # 显示占位符
            self.video_widget.hide()
            self.placeholder.show()

    def toggle_play_pause(self):
        """切换播放/暂停"""
        if not self.media_player:
            return

        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.pause()
            self.play_btn.setText("播放")
            self.pauseClicked.emit()
        else:
            self.media_player.play()
            self.play_btn.setText("暂停")
            self.playClicked.emit()

    def stop_clicked(self):
        """停止播放"""
        if self.media_player:
            self.media_player.stop()
            self.play_btn.setText("播放")
            self.stopClicked.emit()

    def on_volume_changed(self, value):
        """音量变化"""
        self.current_volume = value
        if self.media_player:
            self.media_player.setVolume(value)
        self.volumeChanged.emit(value)

    def on_progress_moved(self, position):
        """进度条拖动"""
        if not self.media_player or not self.video_loaded:
            return

        # 更新时间显示
        duration = self.media_player.duration()
        if duration > 0:
            new_position = int(position * duration / 100)
            self.time_label.setText(self.format_time(new_position))

    def on_progress_pressed(self):
        """进度条按下"""
        self.is_seeking = True

    def on_progress_released(self):
        """进度条释放"""
        if not self.media_player or not self.video_loaded:
            return

        duration = self.media_player.duration()
        if duration > 0:
            new_position = int(self.progress_slider.value() * duration / 100)
            self.media_player.setPosition(new_position)

        self.is_seeking = False

    def on_speed_changed(self, speed_text):
        """倍速变化"""
        try:
            speed = float(speed_text.replace('x', ''))
            self.current_speed = speed
            self.speedChanged.emit(speed)
        except:
            pass

    def on_player_state_changed(self, state):
        """播放器状态变化"""
        if state == QMediaPlayer.PlayingState:
            self.play_btn.setText("暂停")
        elif state in [QMediaPlayer.PausedState, QMediaPlayer.StoppedState]:
            self.play_btn.setText("播放")

    def on_player_position_changed(self, position):
        """播放器位置变化"""
        if not self.is_seeking and self.media_player and self.video_loaded:
            duration = self.media_player.duration()
            if duration > 0:
                # 更新进度条
                progress = int(position * 100 / duration)
                self.progress_slider.setValue(progress)

                # 更新时间显示
                self.time_label.setText(self.format_time(position))

    def on_player_duration_changed(self, duration):
        """播放器时长变化"""
        if duration > 0:
            self.progress_slider.setEnabled(True)
            self.duration_label.setText(self.format_time(duration))
        else:
            self.progress_slider.setEnabled(False)
            self.duration_label.setText("00:00")

    def on_player_volume_changed(self, volume):
        """播放器音量变化"""
        if volume != self.current_volume:
            self.volume_slider.setValue(volume)

    def format_time(self, milliseconds):
        """格式化时间显示"""
        seconds = int(milliseconds / 1000)
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"