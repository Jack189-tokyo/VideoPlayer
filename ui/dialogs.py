"""
对话框组件
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QComboBox, QSlider,
                             QSpinBox, QCheckBox, QGroupBox, QFileDialog,
                             QMessageBox, QProgressBar, QDialogButtonBox,
                             QFormLayout, QTabWidget, QTextEdit, QGridLayout,
                             QWidget, QListWidget, QListWidgetItem)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor


class SettingsDialog(QDialog):
    """设置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setModal(True)
        self.setFixedSize(500, 400)

        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        # 标签页
        self.tab_widget = QTabWidget()

        # 常规设置
        general_tab = QWidget()
        self.setup_general_tab(general_tab)
        self.tab_widget.addTab(general_tab, "常规")

        # 视频设置
        video_tab = QWidget()
        self.setup_video_tab(video_tab)
        self.tab_widget.addTab(video_tab, "视频")

        # 音频设置
        audio_tab = QWidget()
        self.setup_audio_tab(audio_tab)
        self.tab_widget.addTab(audio_tab, "音频")

        layout.addWidget(self.tab_widget)

        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

    def setup_general_tab(self, parent):
        """设置常规标签页"""
        layout = QFormLayout(parent)

        # 默认保存路径
        self.save_path_edit = QLineEdit()
        self.save_path_edit.setPlaceholderText("选择默认保存路径")
        layout.addRow("默认保存路径:", self.save_path_edit)

        self.save_path_btn = QPushButton("浏览...")
        self.save_path_btn.clicked.connect(self.select_save_path)
        layout.addRow("", self.save_path_btn)

        # 截图格式
        self.screenshot_combo = QComboBox()
        self.screenshot_combo.addItems(["PNG", "JPG", "BMP"])
        layout.addRow("截图格式:", self.screenshot_combo)

        # 自动保存播放列表
        self.auto_save_check = QCheckBox("退出时自动保存播放列表")
        layout.addRow("", self.auto_save_check)

    def setup_video_tab(self, parent):
        """设置视频标签页"""
        layout = QFormLayout(parent)

        # 默认视频质量
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(1, 51)
        self.quality_slider.setValue(23)
        layout.addRow("默认视频质量:", self.quality_slider)

        # 默认输出格式
        self.output_format_combo = QComboBox()
        self.output_format_combo.addItems(["mp4", "avi", "mov", "mkv"])
        layout.addRow("默认输出格式:", self.output_format_combo)

    def setup_audio_tab(self, parent):
        """设置音频标签页"""
        layout = QFormLayout(parent)

        # 默认音频质量
        self.audio_quality_combo = QComboBox()
        self.audio_quality_combo.addItems(["高", "中", "低"])
        layout.addRow("默认音频质量:", self.audio_quality_combo)

        # 默认音频格式
        self.audio_format_combo = QComboBox()
        self.audio_format_combo.addItems(["mp3", "wav", "aac"])
        layout.addRow("默认音频格式:", self.audio_format_combo)

    def select_save_path(self):
        """选择保存路径"""
        directory = QFileDialog.getExistingDirectory(self, "选择默认保存路径")
        if directory:
            self.save_path_edit.setText(directory)

    def get_settings(self):
        """获取设置"""
        return {
            "save_path": self.save_path_edit.text(),
            "screenshot_format": self.screenshot_combo.currentText().lower(),
            "auto_save_playlist": self.auto_save_check.isChecked(),
            "video_quality": self.quality_slider.value(),
            "output_format": self.output_format_combo.currentText(),
            "audio_quality": self.audio_quality_combo.currentText(),
            "audio_format": self.audio_format_combo.currentText()
        }


class AboutDialog(QDialog):
    """关于对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("关于 - 轻量级视频播放与编辑器")
        self.setModal(True)
        self.setFixedSize(500, 400)

        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        # 标题
        title_label = QLabel("轻量级视频播放与编辑器")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # 版本
        version_label = QLabel("版本 1.0.0")
        version_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(version_label)

        # 分割线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)

        # 功能列表
        features_label = QLabel("功能特性：")
        features_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(features_label)

        features_list = [
            "🎬 视频播放（支持多种格式）",
            "📸 视频截图",
            "🎵 音频提取",
            "💧 添加水印",
            "✂️ 视频裁剪",
            "📝 添加字幕",
            "🔀 视频合并",
            "🔄 格式转换"
        ]

        for feature in features_list:
            layout.addWidget(QLabel(f"  • {feature}"))

        # 系统要求
        requirements_label = QLabel("\n系统要求：")
        requirements_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(requirements_label)

        requirements_list = [
            "Python 3.6+",
            "PyQt5 5.15+",
            "OpenCV 4.5+",
            "FFmpeg（用于视频处理）"
        ]

        for req in requirements_list:
            layout.addWidget(QLabel(f"  • {req}"))

        # 版权信息
        copyright_label = QLabel("\n© 2023 轻量级视频播放与编辑器")
        copyright_label.setAlignment(Qt.AlignCenter)
        copyright_label.setStyleSheet("color: gray;")
        layout.addWidget(copyright_label)

        # 按钮
        button_layout = QHBoxLayout()
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        close_button.setMinimumWidth(100)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        button_layout.addStretch()

        layout.addStretch()
        layout.addLayout(button_layout)

    def show_about(self):
        """显示关于对话框（兼容性方法）"""
        return self.exec_()


class WatermarkDialog(QDialog):
    """水印设置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("添加水印")
        self.setModal(True)
        self.setFixedSize(500, 400)

        self.settings = {}
        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        form_layout = QFormLayout()

        # 水印文字
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("请输入水印文字")
        form_layout.addRow("水印文字:", self.text_edit)

        # 水印位置
        self.position_combo = QComboBox()
        self.position_combo.addItems([
            "左上角", "右上角",
            "左下角", "右下角",
            "居中", "底部居中", "顶部居中"
        ])
        form_layout.addRow("位置:", self.position_combo)

        # 字体大小
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 100)
        self.font_size_spin.setValue(24)
        form_layout.addRow("字体大小:", self.font_size_spin)

        # 透明度
        self.opacity_spin = QSpinBox()
        self.opacity_spin.setRange(10, 100)
        self.opacity_spin.setValue(50)
        self.opacity_spin.setSuffix("%")
        form_layout.addRow("透明度:", self.opacity_spin)

        # 水印颜色
        self.color_combo = QComboBox()
        self.color_combo.addItems(["白色", "黑色", "红色", "蓝色", "绿色", "黄色"])
        form_layout.addRow("颜色:", self.color_combo)

        # 预览区域
        preview_group = QGroupBox("预览")
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel("预览文本")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumHeight(100)
        self.preview_label.setStyleSheet("""
            QLabel {
                background-color: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 20px;
            }
        """)
        preview_layout.addWidget(self.preview_label)

        # 预览按钮
        preview_button = QPushButton("更新预览")
        preview_button.clicked.connect(self.update_preview)
        preview_layout.addWidget(preview_button)

        preview_group.setLayout(preview_layout)

        layout.addLayout(form_layout)
        layout.addWidget(preview_group)

        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

        # 初始化预览
        QTimer.singleShot(0, self.update_preview)

        # 连接信号
        self.text_edit.textChanged.connect(self.update_preview)
        self.position_combo.currentIndexChanged.connect(self.update_preview)
        self.font_size_spin.valueChanged.connect(self.update_preview)
        self.opacity_spin.valueChanged.connect(self.update_preview)
        self.color_combo.currentIndexChanged.connect(self.update_preview)

    def update_preview(self):
        """更新预览"""
        text = self.text_edit.text() or "示例水印"
        position = self.position_combo.currentText()
        font_size = self.font_size_spin.value()
        opacity = self.opacity_spin.value()
        color = self.color_combo.currentText()

        # 位置标记
        position_marks = {
            "左上角": "↖", "右上角": "↗",
            "左下角": "↙", "右下角": "↘",
            "居中": "◎", "底部居中": "↓", "顶部居中": "↑"
        }

        position_mark = position_marks.get(position, "◎")
        preview_text = f"{text}\n({position_mark} {position}, {font_size}px, {opacity}%, {color})"

        self.preview_label.setText(preview_text)

        # 设置预览样式
        color_map = {
            "白色": "color: white; background-color: #333;",
            "黑色": "color: black;",
            "红色": "color: red;",
            "蓝色": "color: blue;",
            "绿色": "color: green;",
            "黄色": "color: yellow; background-color: #333;"
        }

        self.preview_label.setStyleSheet(f"""
            QLabel {{
                {color_map.get(color, '')}
                font-size: {font_size}px;
                background-color: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 20px;
            }}
        """)

    def get_settings(self):
        """获取水印设置"""
        return {
            "text": self.text_edit.text(),
            "position": self.position_combo.currentText(),
            "font_size": self.font_size_spin.value(),
            "opacity": self.opacity_spin.value() / 100.0,
            "color": self.color_combo.currentText()
        }


class ProgressDialog(QDialog):
    """进度对话框"""
    # 定义信号
    canceled = pyqtSignal()
    progress_updated = pyqtSignal(int, str)

    def __init__(self, parent=None, title="处理中", message="正在处理，请稍候..."):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(400, 150)

        self.cancelled = False
        self.init_ui(message)

    def init_ui(self, message):
        """初始化UI"""
        layout = QVBoxLayout(self)

        # 消息标签
        self.message_label = QLabel(message)
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # 百分比标签
        self.percent_label = QLabel("0%")
        self.percent_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.percent_label)

        # 详细信息
        self.detail_label = QLabel("")
        self.detail_label.setAlignment(Qt.AlignCenter)
        self.detail_label.setStyleSheet("color: gray; font-size: 12px;")
        layout.addWidget(self.detail_label)

        # 按钮
        button_layout = QHBoxLayout()

        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.cancel)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()

        layout.addLayout(button_layout)

    def set_progress(self, value, message=None, detail=None):
        """设置进度"""
        value = max(0, min(value, 100))
        self.progress_bar.setValue(value)
        self.percent_label.setText(f"{value}%")

        if message:
            self.message_label.setText(message)

        if detail:
            self.detail_label.setText(detail)

        # 发出信号
        self.progress_updated.emit(value, message or "")

        # 处理事件
        from PyQt5.QtWidgets import QApplication
        QApplication.processEvents()

    def set_message(self, message):
        """设置消息"""
        self.message_label.setText(message)

    def set_detail(self, detail):
        """设置详细信息"""
        self.detail_label.setText(detail)

    def cancel(self):
        """取消操作"""
        self.cancelled = True
        self.canceled.emit()
        self.close()

    def is_cancelled(self):
        """检查是否取消"""
        return self.cancelled

    def closeEvent(self, event):
        """关闭事件"""
        if not self.cancelled:
            reply = QMessageBox.question(
                self, "确认",
                "确定要取消操作吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.cancel()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


# 创建对话框的工厂函数
def create_dialog(dialog_type, parent=None, **kwargs):
    """创建对话框的工厂函数"""
    dialogs = {
        "settings": SettingsDialog,
        "about": AboutDialog,
        "watermark": WatermarkDialog,
        "progress": ProgressDialog
    }

    dialog_class = dialogs.get(dialog_type.lower())
    if dialog_class:
        return dialog_class(parent, **kwargs)

    return None


# 导出所有对话框类
__all__ = [
    'SettingsDialog',
    'AboutDialog',
    'WatermarkDialog',
    'ProgressDialog',
    'create_dialog'
]