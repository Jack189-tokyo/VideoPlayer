"""
工具函数模块
"""
import os
import json
import subprocess
from datetime import datetime
from pathlib import Path

def get_file_size(file_path):
    """获取文件大小（MB）"""
    if os.path.exists(file_path):
        return os.path.getsize(file_path) / (1024 * 1024)
    return 0

def get_video_duration_ffmpeg(file_path):
    """使用FFmpeg获取视频时长"""
    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return float(result.stdout.strip())
    except:
        pass
    return 0

def format_duration(seconds):
    """格式化时长"""
    if seconds < 0:
        return "00:00:00"

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def format_file_size(size_bytes):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def is_video_file(file_path):
    """检查是否为视频文件"""
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv',
                       '.m4v', '.mpg', '.mpeg', '.webm', '.3gp'}
    return os.path.splitext(file_path)[1].lower() in video_extensions

def is_audio_file(file_path):
    """检查是否为音频文件"""
    audio_extensions = {'.mp3', '.wav', '.aac', '.flac', '.ogg', '.m4a',
                       '.wma', '.aiff', '.amr'}
    return os.path.splitext(file_path)[1].lower() in audio_extensions

def create_directory(directory):
    """创建目录（如果不存在）"""
    Path(directory).mkdir(parents=True, exist_ok=True)
    return directory

def generate_unique_filename(directory, filename):
    """生成唯一文件名"""
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename

    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{base}_{counter}{ext}"
        counter += 1

    return os.path.join(directory, new_filename)

def save_config(config, config_path="config.json"):
    """保存配置到文件"""
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def load_config(config_path="config.json"):
    """从文件加载配置"""
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def validate_ffmpeg():
    """验证FFmpeg是否可用"""
    try:
        result = subprocess.run(['ffmpeg', '-version'],
                              capture_output=True,
                              text=True)
        return result.returncode == 0
    except:
        return False