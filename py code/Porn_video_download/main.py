import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from task_manager import run_download_workflow
from utils import Logger, check_environment, TaskSignal

class DownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("视频全自动解密下载器 V4.0 (含停止功能)")
        self.root.geometry("700x580")
        self._setup_ui()
        Logger.set_callback(self.append_log)
        self.env_ok, self.env_msg = check_environment()

    def _setup_ui(self):
        tk.Label(self.root, text="视频链接:", font=("微软雅黑", 12)).pack(pady=10)
        self.url_entry = tk.Entry(self.root, width=70, font=("微软雅黑", 11))
        self.url_entry.pack(pady=5)
        
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=15)

        self.start_btn = tk.Button(btn_frame, text="开始下载", command=self.handle_click, 
                                   bg="#1e90ff", fg="white", font=("微软雅黑", 11), width=12)
        self.start_btn.pack(side=tk.LEFT, padx=10)

        self.stop_btn = tk.Button(btn_frame, text="停止下载", command=self.handle_stop, 
                                  bg="#f44336", fg="white", font=("微软雅黑", 11), width=12, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        self.log_area = scrolledtext.ScrolledText(self.root, width=80, height=22, font=("Consolas", 10))
        self.log_area.pack(pady=10)

    def append_log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)

    def handle_click(self):
        if not self.env_ok:
            messagebox.showerror("环境错误", self.env_msg); return

        url = self.url_entry.get().strip()
        if not url: return
        
        TaskSignal.reset()
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        threading.Thread(target=self._run_task, args=(url,), daemon=True).start()

    def handle_stop(self):
        TaskSignal.stop()
        self.stop_btn.config(state=tk.DISABLED)
        Logger.write("⚠️ 收到停止请求，正在中断当前操作...")

    def _run_task(self, url):
        run_download_workflow(url)
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = DownloaderGUI(root)
    root.mainloop()