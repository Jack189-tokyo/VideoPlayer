"""
视频播放器核心模块 (FFmpeg 版本)
"""
import threading
import time
import numpy as np
from PyQt5.QtCore import QObject, pyqtSignal
from ffpyplayer.player import MediaPlayer

class VideoPlayer(QObject):
    """视频播放器类 (基于 ffpyplayer)"""

    # 定义信号
    frame_ready = pyqtSignal(np.ndarray)
    position_changed = pyqtSignal(float)
    duration_changed = pyqtSignal(float)
    state_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.player = None
        self.playing = False
        self.play_thread = None
        self.duration = 0
        self.current_time = 0
        self.speed = 1.0

    def load_video(self, file_path):
        """加载视频文件"""
        try:
            self.player = MediaPlayer(file_path, ff_opts={'paused': True})
            # ffpyplayer 没有直接的总帧数，但可以获取时长
            info = self.player.get_metadata()
            if info and 'duration' in info:
                self.duration = info['duration']
                self.duration_changed.emit(self.duration)
            return True, "视频加载成功"
        except Exception as e:
            return False, f"加载视频失败: {str(e)}"

    def play(self):
        """播放视频"""
        if not self.player or self.playing:
            return
        self.playing = True
        self.player.set_pause(False)
        self.play_thread = threading.Thread(target=self._play_loop)
        self.play_thread.daemon = True
        self.play_thread.start()
        self.state_changed.emit("playing")

    def pause(self):
        """暂停播放"""
        if self.player:
            self.player.set_pause(True)
        self.playing = False
        self.state_changed.emit("paused")

    def stop(self):
        """停止播放"""
        if self.player:
            self.player.seek(0, relative=False)
            self.player.set_pause(True)
        self.playing = False
        self.state_changed.emit("stopped")

    def _play_loop(self):
        """播放循环"""
        while self.playing:
            frame, val = self.player.get_frame()
            if frame is None:
                time.sleep(0.01)
                continue

            img, t = frame
            w, h = img.get_size()
            data = img.to_bytearray()[0]
            arr = np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)

            # 发射帧信号
            self.frame_ready.emit(arr)

            # 更新播放位置
            if val and 'pts' in val:
                self.current_time = val['pts']
                self.position_changed.emit(self.current_time)

            time.sleep(0.03 / self.speed)  # 控制播放速度

        self.state_changed.emit("stopped")

    def seek(self, position):
        """跳转到指定位置（秒）"""
        if self.player:
            self.player.seek(position, relative=False)
            self.current_time = position
            self.position_changed.emit(self.current_time)

    def get_frame(self, position=None):
        """获取指定位置的帧"""
        if not self.player:
            return None
        if position is not None:
            self.seek(position)
        frame, val = self.player.get_frame()
        if frame:
            img, t = frame
            w, h = img.get_size()
            data = img.to_bytearray()[0]
            arr = np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)
            return arr
        return None

    def get_duration(self):
        """获取视频时长（秒）"""
        return self.duration

    def close(self):
        """关闭播放器"""
        self.stop()
        if self.player:
            self.player.close_player()
            self.player = None

    def get_video_info(self):
        """获取视频信息"""
        if not self.player:
            return {}
        info = self.player.get_metadata()
        return {
            "duration": self.duration,
            "metadata": info
        }
