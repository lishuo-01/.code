import time
import re
import os
import subprocess
import functools

class TaskSignal:
    """全局任务控制信号"""
    is_running = True

    @classmethod
    def stop(cls):
        cls.is_running = False

    @classmethod
    def reset(cls):
        cls.is_running = True

class Logger:
    """全局日志中转站：解耦前台显示与底层逻辑"""
    _callback = None

    @classmethod
    def set_callback(cls, func):
        cls._callback = func

    @classmethod
    def write(cls, message):
        if cls._callback:
            cls._callback(message)
        else:
            print(f"[Console]: {message}")

class Stopwatch:
    """专业计时秒表"""
    def __init__(self):
        self.last_mark = time.time()

    def lap(self):
        now = time.time()
        duration = int(now - self.last_mark)
        self.last_mark = now
        return duration

def safe_filename(text):
    """文件名安全清洗"""
    clean_text = re.sub(r'[\\/:*?"<>|]', '', text)
    return clean_text.strip().replace(' ', '_')

def check_environment():
    """FFmpeg 环境检测"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True, "✅ 环境检测正常"
    except:
        return False, "❌ 未检测到 FFmpeg，请确保其已加入环境变量！"

def retry(max_attempts=3, delay=2):
    """通用自动重试装饰器"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    if attempts == max_attempts: raise e
                    time.sleep(delay)
            return None
        return wrapper
    return decorator