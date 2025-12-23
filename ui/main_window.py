"""
主窗口界面
"""
import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QSlider, QFileDialog,
                             QMessageBox, QMenuBar, QMenu, QStatusBar,
                             QToolBar, QAction, QDockWidget, QListWidget,
                             QListWidgetItem, QTabWidget, QSplitter, QGroupBox,
                             QLineEdit, QComboBox, QProgressBar, QTextEdit,
                             QGridLayout, QFrame, QCheckBox, QSpinBox)
from PyQt5.QtCore import Qt, QTimer, QUrl, QSize, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap, QFont, QKeySequence
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent, QMediaPlaylist
from PyQt5.QtMultimediaWidgets import QVideoWidget

from core.player import VideoPlayer
from core.editor import VideoEditor
from core.converter import VideoConverter
from core.utils import *
from ui.player_widget import PlayerWidget
from ui.playlist_widget import PlaylistWidget
from ui.dialogs import SettingsDialog, AboutDialog, ProgressDialog, WatermarkDialog

class MainWindow(QMainWindow):
    """主窗口类"""

    def __init__(self):
        super().__init__()
        self.current_file = None
        self.playlist = []
        self.current_index = -1
        self.is_fullscreen = False

        # 初始化核心组件
        self.editor = VideoEditor()
        self.converter = VideoConverter()

        self.init_ui()
        self.init_menus()
        self.init_toolbar()
        self.init_statusbar()

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("轻量级视频播放与编辑器")
        self.setGeometry(100, 100, 1200, 800)

        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)

        # 创建标签页
        self.tab_widget = QTabWidget()

        # 播放器标签页
        self.player_tab = QWidget()
        self.setup_player_tab()
        self.tab_widget.addTab(self.player_tab, "🎬 播放器")

        # 编辑标签页
        self.edit_tab = QWidget()
        self.setup_edit_tab()
        self.tab_widget.addTab(self.edit_tab, "✂️ 编辑")

        # 转换标签页
        self.convert_tab = QWidget()
        self.setup_convert_tab()
        self.tab_widget.addTab(self.convert_tab, "🔄 转换")

        main_layout.addWidget(self.tab_widget)

        # 添加播放列表停靠窗口
        self.setup_playlist_dock()

    def setup_player_tab(self):
        """设置播放器标签页"""
        layout = QVBoxLayout(self.player_tab)

        # 创建播放器控件
        self.player_widget = PlayerWidget()
        layout.addWidget(self.player_widget)

        # 初始化Qt媒体播放器
        self.media_player = QMediaPlayer()
        self.player_widget.set_media_player(self.media_player)

        # 连接播放器信号
        self.player_widget.playClicked.connect(self.toggle_play_pause)
        self.player_widget.stopClicked.connect(self.stop_playback)
        self.player_widget.volumeChanged.connect(self.set_volume)
        self.player_widget.screenshotRequested.connect(self.capture_screenshot)
        self.player_widget.fullscreenRequested.connect(self.toggle_fullscreen)

    def setup_edit_tab(self):
        """设置编辑标签页"""
        layout = QVBoxLayout(self.edit_tab)

        # 编辑功能区域
        edit_group = QGroupBox("视频编辑功能")
        edit_layout = QGridLayout(edit_group)

        row = 0

        # 截图功能
        self.screenshot_btn = QPushButton("📸 截图")
        self.screenshot_btn.clicked.connect(self.capture_screenshot)
        self.screenshot_btn.setToolTip("保存当前视频画面为图片")
        edit_layout.addWidget(self.screenshot_btn, row, 0)

        # 提取音频
        self.extract_audio_btn = QPushButton("🎵 提取音频")
        self.extract_audio_btn.clicked.connect(self.extract_audio)
        self.extract_audio_btn.setToolTip("从视频中提取音频")
        edit_layout.addWidget(self.extract_audio_btn, row, 1)

        row += 1

        # 添加水印
        self.watermark_btn = QPushButton("💧 添加水印")
        self.watermark_btn.clicked.connect(self.add_watermark)
        self.watermark_btn.setToolTip("为视频添加文字水印")
        edit_layout.addWidget(self.watermark_btn, row, 0)

        # 裁剪视频
        self.trim_btn = QPushButton("✂️ 裁剪视频")
        self.trim_btn.clicked.connect(self.trim_video)
        self.trim_btn.setToolTip("裁剪视频片段")
        edit_layout.addWidget(self.trim_btn, row, 1)

        row += 1

        # 添加字幕
        self.subtitle_btn = QPushButton("📝 添加字幕")
        self.subtitle_btn.clicked.connect(self.add_subtitle)
        self.subtitle_btn.setToolTip("为视频添加字幕")
        edit_layout.addWidget(self.subtitle_btn, row, 0)

        # 合并视频
        self.merge_btn = QPushButton("🔀 合并视频")
        self.merge_btn.clicked.connect(self.merge_videos)
        self.merge_btn.setToolTip("合并多个视频文件")
        edit_layout.addWidget(self.merge_btn, row, 1)

        layout.addWidget(edit_group)

        # 添加说明文字
        info_label = QLabel(
            "提示：编辑功能需要FFmpeg支持。编辑操作可能会创建新文件，原文件不会被修改。"
        )
        info_label.setStyleSheet("color: #666; font-size: 12px; padding: 10px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        layout.addStretch(1)

    def setup_convert_tab(self):
        """设置转换标签页"""
        layout = QVBoxLayout(self.convert_tab)

        # 格式转换区域
        convert_group = QGroupBox("格式转换")
        convert_layout = QGridLayout(convert_group)

        row = 0

        # 输入文件选择
        convert_layout.addWidget(QLabel("输入文件:"), row, 0)
        self.input_file_edit = QLineEdit()
        self.input_file_edit.setPlaceholderText("选择要转换的视频文件")
        convert_layout.addWidget(self.input_file_edit, row, 1)

        self.input_file_btn = QPushButton("浏览...")
        self.input_file_btn.clicked.connect(self.select_input_file)
        convert_layout.addWidget(self.input_file_btn, row, 2)

        row += 1

        # 输出格式选择
        convert_layout.addWidget(QLabel("输出格式:"), row, 0)
        self.format_combo = QComboBox()
        self.format_combo.addItems(["mp4", "avi", "mov", "mkv", "flv", "wmv", "mp3", "wav"])
        convert_layout.addWidget(self.format_combo, row, 1)

        row += 1

        # 输出路径选择
        convert_layout.addWidget(QLabel("输出路径:"), row, 0)
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setPlaceholderText("自动生成或选择输出路径")
        convert_layout.addWidget(self.output_path_edit, row, 1)

        self.output_path_btn = QPushButton("浏览...")
        self.output_path_btn.clicked.connect(self.select_output_path)
        convert_layout.addWidget(self.output_path_btn, row, 2)

        row += 1

        # 质量设置
        convert_layout.addWidget(QLabel("视频质量:"), row, 0)
        quality_layout = QHBoxLayout()

        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(1, 51)
        self.quality_slider.setValue(23)
        self.quality_slider.setToolTip("值越小质量越好，文件越大")
        quality_layout.addWidget(self.quality_slider)

        self.quality_label = QLabel("23 (默认)")
        quality_layout.addWidget(self.quality_label)

        convert_layout.addLayout(quality_layout, row, 1)

        # 连接滑块信号
        self.quality_slider.valueChanged.connect(
            lambda v: self.quality_label.setText(str(v))
        )

        row += 1

        # 转换按钮
        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.clicked.connect(self.convert_video)
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        convert_layout.addWidget(self.convert_btn, row, 1)

        row += 1

        # 进度显示
        self.convert_progress = QProgressBar()
        self.convert_progress.setVisible(False)
        convert_layout.addWidget(self.convert_progress, row, 0, 1, 3)

        layout.addWidget(convert_group)

        # 添加说明
        info_text = QTextEdit()
        info_text.setReadOnly(True)
        info_text.setHtml("""
        <h3>转换说明：</h3>
        <ul>
        <li><b>视频格式：</b>mp4, avi, mov, mkv, flv, wmv</li>
        <li><b>音频格式：</b>mp3, wav, aac, flac, ogg</li>
        <li><b>质量设置：</b>1-51，数值越小质量越好（推荐23）</li>
        <li>转换过程可能需要一些时间，请耐心等待</li>
        </ul>
        """)
        info_text.setMaximumHeight(150)
        layout.addWidget(info_text)

        layout.addStretch(1)

    def setup_playlist_dock(self):
        """设置播放列表停靠窗口"""
        playlist_dock = QDockWidget("播放列表", self)
        playlist_dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)

        self.playlist_widget = PlaylistWidget()
        self.playlist_widget.itemDoubleClicked.connect(self.play_from_playlist)
        playlist_dock.setWidget(self.playlist_widget)

        self.addDockWidget(Qt.RightDockWidgetArea, playlist_dock)

    def init_menus(self):
        """初始化菜单栏"""
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")

        open_action = QAction("打开文件", self)
        open_action.triggered.connect(self.open_file)
        open_action.setShortcut(QKeySequence.Open)
        file_menu.addAction(open_action)

        open_folder_action = QAction("打开文件夹", self)
        open_folder_action.triggered.connect(self.open_folder)
        file_menu.addAction(open_folder_action)

        file_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        exit_action.setShortcut(QKeySequence.Quit)
        file_menu.addAction(exit_action)

        # 编辑菜单
        edit_menu = menubar.addMenu("编辑")

        screenshot_action = QAction("截图", self)
        screenshot_action.triggered.connect(self.capture_screenshot)
        screenshot_action.setShortcut("Ctrl+S")
        edit_menu.addAction(screenshot_action)

        edit_menu.addSeparator()

        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.show_settings)
        edit_menu.addAction(settings_action)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")

        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def init_toolbar(self):
        """初始化工具栏"""
        toolbar = QToolBar("主工具栏")
        self.addToolBar(toolbar)

        # 打开文件按钮
        open_action = QAction("📁 打开", self)
        open_action.triggered.connect(self.open_file)
        open_action.setToolTip("打开视频文件")
        toolbar.addAction(open_action)

        toolbar.addSeparator()

        # 播放按钮
        self.play_action = QAction("▶️ 播放", self)
        self.play_action.triggered.connect(self.toggle_play_pause)
        self.play_action.setToolTip("播放/暂停")
        toolbar.addAction(self.play_action)

        # 停止按钮
        stop_action = QAction("⏹️ 停止", self)
        stop_action.triggered.connect(self.stop_playback)
        stop_action.setToolTip("停止播放")
        toolbar.addAction(stop_action)

        toolbar.addSeparator()

        # 截图按钮
        screenshot_action = QAction("📷 截图", self)
        screenshot_action.triggered.connect(self.capture_screenshot)
        screenshot_action.setToolTip("截图当前画面")
        toolbar.addAction(screenshot_action)

    def init_statusbar(self):
        """初始化状态栏"""
        self.statusBar().showMessage("就绪")

    # 以下是功能方法

    def open_file(self):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.mpg *.mpeg);;"
            "音频文件 (*.mp3 *.wav *.aac *.flac *.ogg);;"
            "所有文件 (*.*)"
        )

        if file_path:
            self.load_video(file_path)

    def open_folder(self):
        """打开文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            # 扫描文件夹中的视频文件
            video_files = []
            for root, dirs, files in os.walk(folder):
                for file in files:
                    if is_video_file(file) or is_audio_file(file):
                        video_files.append(os.path.join(root, file))

            if video_files:
                for file in video_files:
                    self.add_to_playlist(file)

                if video_files:
                    self.load_video(video_files[0])

                self.statusBar().showMessage(f"已添加 {len(video_files)} 个文件到播放列表")
            else:
                QMessageBox.information(self, "提示", "文件夹中没有找到支持的媒体文件")

    def load_video(self, file_path):
        """加载视频"""
        try:
            self.current_file = file_path
            media_content = QMediaContent(QUrl.fromLocalFile(file_path))
            self.media_player.setMedia(media_content)

            # 更新播放器控件
            self.player_widget.set_video_loaded(True)

            # 更新播放列表
            if file_path not in self.playlist:
                self.add_to_playlist(file_path)

            # 获取视频信息
            duration_ms = self.media_player.duration()
            if duration_ms > 0:
                duration_sec = duration_ms / 1000
                self.statusBar().showMessage(
                    f"正在播放: {os.path.basename(file_path)} "
                    f"({format_duration(duration_sec)})"
                )
            else:
                self.statusBar().showMessage(f"正在播放: {os.path.basename(file_path)}")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法加载视频: {str(e)}")

    def add_to_playlist(self, file_path):
        """添加到播放列表"""
        if file_path not in self.playlist:
            self.playlist.append(file_path)
            self.playlist_widget.addItem(file_path)

    def play_from_playlist(self, file_path):
        """从播放列表播放"""
        self.load_video(file_path)
        self.toggle_play_pause()

    def toggle_play_pause(self):
        """切换播放/暂停"""
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.pause()
            self.play_action.setText("▶️ 播放")
        else:
            self.media_player.play()
            self.play_action.setText("⏸️ 暂停")

    def stop_playback(self):
        """停止播放"""
        self.media_player.stop()
        self.play_action.setText("▶️ 播放")

    def set_volume(self, volume):
        """设置音量"""
        self.media_player.setVolume(volume)

    def capture_screenshot(self):
        """截图功能"""
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先打开视频文件")
            return

        # 选择保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存截图",
            f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
            "图片文件 (*.jpg *.jpeg *.png *.bmp)"
        )

        if file_path:
            # 获取当前播放位置
            current_time = self.media_player.position() / 1000

            # 使用VideoEditor截图
            try:
                output_path = self.editor.capture_screenshot(
                    self.current_file,
                    file_path,
                    current_time
                )

                if output_path:
                    QMessageBox.information(self, "成功", f"截图已保存到: {output_path}")
                else:
                    QMessageBox.critical(self, "错误", "截图失败")

            except Exception as e:
                QMessageBox.critical(self, "错误", f"截图失败: {str(e)}")

    def extract_audio(self):
        """提取音频"""
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先打开视频文件")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存音频",
            f"{os.path.splitext(os.path.basename(self.current_file))[0]}.mp3",
            "音频文件 (*.mp3 *.wav *.aac *.flac)"
        )

        if file_path:
            try:
                output_path = self.editor.extract_audio(self.current_file, file_path)

                if output_path:
                    QMessageBox.information(self, "成功", f"音频已提取到: {output_path}")
                else:
                    QMessageBox.critical(self, "错误", "提取音频失败")

            except Exception as e:
                QMessageBox.critical(self, "错误", f"提取音频失败: {str(e)}")

    def add_watermark(self):
        """添加水印"""
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先打开视频文件")
            return

        # 打开水印设置对话框
        dialog = WatermarkDialog(self)
        if dialog.exec_():
            settings = dialog.get_settings()

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存带水印的视频",
                f"{os.path.splitext(os.path.basename(self.current_file))[0]}_watermarked.mp4",
                "视频文件 (*.mp4)"
            )

            if file_path:
                try:
                    output_path = self.editor.add_watermark(
                        self.current_file,
                        settings["text"],
                        file_path,
                        settings["position"].lower().replace("角", "-").replace("中", "center"),
                        settings["opacity"],
                        settings["font_size"]
                    )

                    if output_path:
                        QMessageBox.information(self, "成功", f"水印已添加到: {output_path}")
                    else:
                        QMessageBox.critical(self, "错误", "添加水印失败")

                except Exception as e:
                    QMessageBox.critical(self, "错误", f"添加水印失败: {str(e)}")

    def trim_video(self):
        """裁剪视频"""
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先打开视频文件")
            return

        # 这里可以添加一个更复杂的裁剪对话框
        # 暂时使用简单的输入
        from PyQt5.QtWidgets import QInputDialog

        duration = self.media_player.duration() / 1000
        start_time, ok1 = QInputDialog.getDouble(
            self, "开始时间", f"输入开始时间(秒, 0-{duration:.1f}):", 0, 0, duration, 1
        )

        if ok1:
            end_time, ok2 = QInputDialog.getDouble(
                self, "结束时间", f"输入结束时间(秒, {start_time:.1f}-{duration:.1f}):",
                duration, start_time, duration, 1
            )

            if ok2:
                file_path, _ = QFileDialog.getSaveFileName(
                    self,
                    "保存裁剪后的视频",
                    f"{os.path.splitext(os.path.basename(self.current_file))[0]}_trimmed.mp4",
                    "视频文件 (*.mp4)"
                )

                if file_path:
                    try:
                        output_path = self.editor.trim_video(
                            self.current_file,
                            start_time,
                            end_time,
                            file_path
                        )

                        if output_path:
                            QMessageBox.information(self, "成功", f"视频已裁剪到: {output_path}")
                        else:
                            QMessageBox.critical(self, "错误", "裁剪视频失败")

                    except Exception as e:
                        QMessageBox.critical(self, "错误", f"裁剪视频失败: {str(e)}")

    def add_subtitle(self):
        """添加字幕"""
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先打开视频文件")
            return

        subtitle_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择字幕文件",
            "",
            "字幕文件 (*.srt *.ass *.ssa)"
        )

        if subtitle_path:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存带字幕的视频",
                f"{os.path.splitext(os.path.basename(self.current_file))[0]}_subtitled.mp4",
                "视频文件 (*.mp4)"
            )

            if file_path:
                try:
                    output_path = self.editor.add_subtitle(
                        self.current_file,
                        subtitle_path,
                        file_path
                    )

                    if output_path:
                        QMessageBox.information(self, "成功", f"字幕已添加到: {output_path}")
                    else:
                        QMessageBox.critical(self, "错误", "添加字幕失败")

                except Exception as e:
                    QMessageBox.critical(self, "错误", f"添加字幕失败: {str(e)}")

    def merge_videos(self):
        """合并视频"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择要合并的视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv)"
        )

        if len(files) < 2:
            QMessageBox.warning(self, "警告", "请选择至少2个视频文件进行合并")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存合并后的视频",
            "merged_video.mp4",
            "视频文件 (*.mp4)"
        )

        if file_path:
            try:
                output_path = self.editor.merge_videos(files, file_path)

                if output_path:
                    QMessageBox.information(self, "成功", f"视频已合并到: {output_path}")
                else:
                    QMessageBox.critical(self, "错误", "合并视频失败")

            except Exception as e:
                QMessageBox.critical(self, "错误", f"合并视频失败: {str(e)}")

    def select_input_file(self):
        """选择输入文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择要转换的文件",
            "",
            "媒体文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.mp3 *.wav)"
        )

        if file_path:
            self.input_file_edit.setText(file_path)

    def select_output_path(self):
        """选择输出路径"""
        file_filter = "视频文件 (*.mp4)" if self.format_combo.currentText() in ["mp4", "avi", "mov", "mkv", "flv", "wmv"] else "音频文件 (*.mp3)"

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "选择保存路径",
            "",
            file_filter
        )

        if file_path:
            self.output_path_edit.setText(file_path)

    def convert_video(self):
        """转换视频格式"""
        input_file = self.input_file_edit.text()
        if not input_file or not os.path.exists(input_file):
            QMessageBox.warning(self, "警告", "请选择有效的输入文件")
            return

        output_format = self.format_combo.currentText()
        output_path = self.output_path_edit.text()

        if not output_path:
            # 自动生成输出路径
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            output_dir = os.path.dirname(input_file)
            output_path = os.path.join(output_dir, f"{base_name}_converted.{output_format}")
            self.output_path_edit.setText(output_path)

        # 显示进度条
        self.convert_progress.setVisible(True)
        self.convert_progress.setValue(0)

        try:
            # 使用线程进行转换以避免界面冻结
            from threading import Thread

            def convert_thread():
                try:
                    if output_format in ["mp3", "wav", "aac", "flac"]:
                        # 音频转换
                        self.converter.convert_audio(
                            input_file,
                            output_path,
                            output_format
                        )
                    else:
                        # 视频转换
                        self.converter.convert_video(
                            input_file,
                            output_path,
                            output_format,
                            self.quality_slider.value()
                        )

                    # 在主线程中更新UI
                    self.convert_progress.setValue(100)
                    QMessageBox.information(self, "成功", f"转换完成: {output_path}")

                except Exception as e:
                    # 在主线程中显示错误
                    QMessageBox.critical(self, "错误", f"转换失败: {str(e)}")
                finally:
                    self.convert_progress.setValue(0)
                    self.convert_progress.setVisible(False)

            # 启动转换线程
            thread = Thread(target=convert_thread, daemon=True)
            thread.start()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动转换失败: {str(e)}")
            self.convert_progress.setVisible(False)

    def toggle_fullscreen(self):
        """切换全屏"""
        if self.is_fullscreen:
            self.showNormal()
            self.is_fullscreen = False
        else:
            self.showFullScreen()
            self.is_fullscreen = True

    def show_settings(self):
        """显示设置对话框"""
        dialog = SettingsDialog(self)
        dialog.exec_()

    def show_about(self):
        """显示关于对话框"""
        dialog = AboutDialog(self)
        dialog.exec_()

    def closeEvent(self, event):
        """关闭事件"""
        # 停止播放
        self.media_player.stop()
        event.accept()