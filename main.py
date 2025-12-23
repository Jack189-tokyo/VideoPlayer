#!/usr/bin/env python3
"""
视频播放与编辑软件 - 主程序入口
"""
import os
os.environ["FFMPEG_BINARY"] = r"D:/ffmpeg/bin/ffmpeg.exe"

import sys
import os
import logging
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt



# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ui.main_window import MainWindow

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('video_player.log'),
        logging.StreamHandler()
    ]
)


def check_ffmpeg():
    """检查FFmpeg是否可用"""
    try:
        import subprocess
        ffmpeg_path = os.environ.get("FFMPEG_BINARY", "ffmpeg")  # 优先用你设置的路径
        result = subprocess.run([ffmpeg_path, "-version"],
                                capture_output=True,
                                text=True)
        return result.returncode == 0
    except Exception as e:
        print("FFmpeg 检查失败:", e)
        return False



def main():
    """主函数"""
    # 检查FFmpeg
    if not check_ffmpeg():
        print("错误: 未找到FFmpeg，请先安装FFmpeg并添加到系统PATH")
        print("Windows: 从 https://ffmpeg.org/download.html 下载")
        print("macOS: brew install ffmpeg")
        print("Linux: sudo apt-get install ffmpeg")
        return

    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("轻量级视频播放与编辑器")
    app.setApplicationVersion("1.0.0")

    # 设置样式
    app.setStyle('Fusion')

    # 创建主窗口
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()