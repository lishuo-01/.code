import pyautogui
import time
import signal
import sys

def signal_handler(sig, frame):
    """处理Ctrl+C中断信号"""
    print("\n程序已终止")
    sys.exit(0)

def main():
    # 设置点击间隔(秒)
    interval = 0.1
    
    # 注册信号处理器，用于捕获Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    print(f"鼠标连点器已启动")
    print(f"点击间隔: {interval}秒")
    print("按Ctrl+C终止程序...")
    
    try:
        while True:
            # 只点击，不移动鼠标（使用当前鼠标位置）
            pyautogui.click()  # 不指定坐标即使用当前鼠标位置
            # 等待指定间隔
            time.sleep(interval)
    except Exception as e:
        print(f"发生错误: {e}")

if __name__ == "__main__":
    main()