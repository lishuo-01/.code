# -*- coding: utf-8 -*-  # 解决中文乱码问题，适配EXE打包
# 导入所需模块：PIPE用于进程输入输出管道，Popen用于创建子进程
from subprocess import PIPE, Popen
# 导入系统相关模块，用于处理系统命令执行的编码问题
import sys
# 导入正则表达式模块，用于精准提取数字
import re
# 导入tkinter模块，用于创建GUI提示框（Python内置，无需额外安装）
import tkinter as tk
from tkinter import simpledialog, messagebox

def check_disk_space(drive_letter):
    """
    检查Windows系统指定盘符的磁盘空间，并判断剩余空间是否低于10%
    参数：
        drive_letter (str): 要检查的盘符（如'C'、'D'、'E'，不区分大小写）
    返回值：
        tuple: (盘符(str), 总空间(GB), 已用空间(GB), 剩余空间(GB), 剩余百分比(%), 是否告急(bool))
    异常：
        捕获命令执行失败、解析失败、盘符格式错误等异常，返回None
    """
    try:
        # 1. 校验并格式化盘符（统一转为大写，拼接为 "X:" 格式）
        drive = drive_letter.strip().upper()
        if len(drive) != 1 or not drive.isalpha():
            raise ValueError(f"盘符格式错误！请输入单个字母（如C、D、E），你输入的是：{drive_letter}")
        drive_full = f"{drive}:"

        # 2. 执行系统命令获取指定盘符的空间信息
        cmd = f'fsutil volume diskfree {drive_full}'
        process = Popen(
            cmd,
            stdout=PIPE,
            stderr=PIPE,
            shell=True,
            encoding='gbk' if sys.platform == 'win32' else 'utf-8'
        )
        stdout, stderr = process.communicate()
        
        # 检查命令执行是否失败（如盘符不存在、权限不足）
        if process.returncode != 0 or stderr:
            raise RuntimeError(f"获取{drive}盘空间失败：{stderr.strip()}\n可能原因：1.盘符不存在 2.无访问权限")

        # 3. 解析命令输出，提取空间数据
        total_bytes = 0
        free_bytes = 0
        
        for line in stdout.strip().split('\n'):
            line = line.strip()
            if '总字节数' in line:
                num_str = line.split(':')[-1].strip()
                num_match = re.search(r'(\d[\d,]+)', num_str)
                if num_match:
                    total_bytes = int(num_match.group(1).replace(',', ''))
            elif '可用字节数' in line:
                num_str = line.split(':')[-1].strip()
                num_match = re.search(r'(\d[\d,]+)', num_str)
                if num_match:
                    free_bytes = int(num_match.group(1).replace(',', ''))

        # 校验解析结果
        if total_bytes == 0 or free_bytes == 0:
            raise ValueError(f"未能解析{drive}盘空间数据，命令原始输出：\n{stdout}")

        # 4. 计算已用空间和百分比
        used_bytes = total_bytes - free_bytes
        gb_convert = 1024 ** 3  # 1GB = 1024^3 字节
        total_gb = round(total_bytes / gb_convert, 2)
        free_gb = round(free_bytes / gb_convert, 2)
        used_gb = round(used_bytes / gb_convert, 2)
        free_percent = round((free_bytes / total_bytes) * 100, 2)

        # 5. 判断是否空间告急
        is_urgent = free_percent < 10

        return (drive, total_gb, used_gb, free_gb, free_percent, is_urgent)

    except Exception as e:
        # 捕获异常并返回错误信息（用于弹窗提示）
        return f"【错误】检查磁盘空间时出错：{str(e)}"

# ===================== GUI交互主函数 =====================
def main_gui():
    # 创建tkinter主窗口（隐藏，仅用弹窗）
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口，只显示弹窗
    root.iconify()   # 最小化主窗口，避免任务栏残留
    
    # 1. 弹窗输入盘符
    drive_input = simpledialog.askstring(
        title="Windows磁盘空间检查工具",
        prompt="请输入要检查的盘符（如C、D、E，仅输入字母即可）：",
        parent=root
    )
    
    # 处理用户关闭输入弹窗的情况
    if drive_input is None:
        messagebox.showinfo("提示", "你已取消输入，程序退出！")
        root.destroy()
        return
    
    # 2. 调用检查函数
    result = check_disk_space(drive_input)
    
    # 3. 弹窗输出结果
    if isinstance(result, tuple):
        # 检查成功，格式化结果弹窗
        drive, total_gb, used_gb, free_gb, free_percent, is_urgent = result
        result_text = f"""
{drive}盘空间信息：
------------------------
总空间：{total_gb} GB
已用空间：{used_gb} GB
剩余空间：{free_gb} GB
剩余百分比：{free_percent} %
------------------------
"""
        if is_urgent:
            result_text += f"⚠️  警告：{drive}盘剩余空间低于10%，空间告急！"
            messagebox.showwarning("空间告急", result_text)  # 警告弹窗
        else:
            result_text += f"✅ {drive}盘剩余空间充足，无需清理。"
            messagebox.showinfo("检查完成", result_text)     # 信息弹窗
    else:
        # 检查失败，错误提示弹窗
        messagebox.showerror("出错了", result)
    
    # 关闭主窗口，释放资源
    root.destroy()

# ===================== 程序入口 =====================
if __name__ == "__main__":
    # 启动GUI交互
    main_gui()