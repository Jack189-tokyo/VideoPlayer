"""
播放列表控件
"""
import os
from PyQt5.QtWidgets import (QListWidget, QListWidgetItem, QMenu, QAction,
                             QFileDialog, QMessageBox, QInputDialog)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon

from core.utils import is_video_file, is_audio_file

class PlaylistWidget(QListWidget):
    """播放列表控件"""

    itemDoubleClicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setup_context_menu()

    def setup_context_menu(self):
        """设置右键菜单"""
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, position):
        """显示右键菜单"""
        menu = QMenu()

        add_action = QAction("添加文件", self)
        add_action.triggered.connect(self.add_files)
        menu.addAction(add_action)

        add_folder_action = QAction("添加文件夹", self)
        add_folder_action.triggered.connect(self.add_folder)
        menu.addAction(add_folder_action)

        menu.addSeparator()

        if self.currentItem():
            remove_action = QAction("移除选中", self)
            remove_action.triggered.connect(self.remove_selected)
            menu.addAction(remove_action)

            clear_action = QAction("清空列表", self)
            clear_action.triggered.connect(self.clear_playlist)
            menu.addAction(clear_action)

        menu.exec_(self.viewport().mapToGlobal(position))

    def add_files(self):
        """添加文件到播放列表"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择媒体文件",
            "",
            "媒体文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.mp3 *.wav *.aac);;"
            "所有文件 (*.*)"
        )

        for file in files:
            self.add_item(file)

    def add_folder(self):
        """添加文件夹到播放列表"""
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            for root, dirs, files in os.walk(folder):
                for file in files:
                    if is_video_file(file) or is_audio_file(file):
                        file_path = os.path.join(root, file)
                        self.add_item(file_path)

    def add_item(self, file_path):
        """添加单个项目"""
        if os.path.exists(file_path):
            # 创建列表项
            item = QListWidgetItem()

            # 设置显示文本
            file_name = os.path.basename(file_path)
            item.setText(file_name)

            # 设置工具提示
            item.setToolTip(file_path)

            # 设置数据
            item.setData(Qt.UserRole, file_path)

            # 根据文件类型设置图标
            if is_video_file(file_path):
                item.setIcon(QIcon("🎬"))
            elif is_audio_file(file_path):
                item.setIcon(QIcon("🎵"))

            self.addItem(item)

    def remove_selected(self):
        """移除选中的项目"""
        for item in self.selectedItems():
            self.takeItem(self.row(item))

    def clear_playlist(self):
        """清空播放列表"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空播放列表吗？",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.clear()

    def mouseDoubleClickEvent(self, event):
        """鼠标双击事件"""
        item = self.currentItem()
        if item:
            file_path = item.data(Qt.UserRole)
            self.itemDoubleClicked.emit(file_path)
        super().mouseDoubleClickEvent(event)

    def get_all_files(self):
        """获取所有文件路径"""
        files = []
        for i in range(self.count()):
            item = self.item(i)
            files.append(item.data(Qt.UserRole))
        return files