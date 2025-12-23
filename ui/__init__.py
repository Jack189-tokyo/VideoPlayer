# ui/__init__.py
"""
ui包初始化文件
"""
from .main_window import MainWindow
from .player_widget import PlayerWidget
from .playlist_widget import PlaylistWidget
from .dialogs import SettingsDialog, AboutDialog, WatermarkDialog, ProgressDialog

__all__ = [
    'MainWindow',
    'PlayerWidget',
    'PlaylistWidget',
    'SettingsDialog',
    'AboutDialog',
    'WatermarkDialog',
    'ProgressDialog'
]