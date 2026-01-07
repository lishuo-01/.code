# 导入OpenCV库，这是计算机视觉领域的核心库，缩写为cv2
import cv2
# 导入NumPy库，用于数值计算和数组处理，是OpenCV的基础依赖
import numpy as np
# 导入PyAutoGUI库，用于模拟鼠标和键盘的自动化操作
import pyautogui
# 导入mss库，用于高性能的屏幕截图（比PyAutoGUI的截图更快）
import mss
# 导入Python内置的time库，用于时间相关操作（如延时、计时）
import time
# 导入Python内置的os库，用于操作系统交互（如文件/文件夹操作、路径处理）
import os


# 打印当前工作目录（方便调试路径问题）
print("当前工作目录：", os.getcwd())  

# 1. 加载模板
template_path_begin = 'begin.png'   # 确认匹配图片
template_path_over = 'over.png'     # 结束游戏图片

# 以灰度模式加载模板
template_begin = cv2.imread(template_path_begin, 0)  
template_over = cv2.imread(template_path_over, 0)  

# 校验模板是否加载成功
if template_begin is None or template_over is None:
    raise FileNotFoundError(f"未找到模板图片，检查路径和文件名！")

# 获取模板宽高（修正变量名，与模板对应）
w_begin, h_begin = template_begin.shape[::-1]  
w_over, h_over = template_over.shape[::-1]  
print(f"begin 模板尺寸：宽 {w_begin} 像素，高 {h_begin} 像素")
print(f"over 模板尺寸：宽 {w_over} 像素，高 {h_over} 像素")

# 基础配置（一次性设置，符合Py习惯）
pyautogui.FAILSAFE = False  # 禁用安全中断
pyautogui.MOUSE_MOVE_DURATION = 0  # 瞬间移动
pyautogui.PAUSE = 0.1  # 每次鼠标操作后默认暂停0.1秒，提升稳定性

def detect_template(template, template_w, template_h, threshold=0.8):
    """仅检测模板是否存在，不点击，返回是否匹配+最高相似度"""
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # 截取主屏幕
        sct_img = sct.grab(monitor)
        screen = np.array(sct_img)
        screen_gray = cv2.cvtColor(screen, cv2.COLOR_BGRA2GRAY)

        # 模板匹配（归一化相关系数法）
        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        loc = np.where(res >= threshold)
        max_sim = np.max(res) if res.size > 0 else 0
        return loc[0].size > 0, max_sim

def click_template(template, template_w, template_h, threshold=0.8):
    """仅点击一次模板，点击后返回True（避免重复点击）"""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        sct_img = sct.grab(monitor)
        screen = np.array(sct_img)
        screen_gray = cv2.cvtColor(screen, cv2.COLOR_BGRA2GRAY)

        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        loc = np.where(res >= threshold)

        if loc[0].size > 0:
            pt = next(zip(*loc[::-1]))
            print(pt)
            click_x = pt[0] + template_w // 2
            click_y = pt[1] + template_h // 2
            pyautogui.click(click_x, click_y)
            print(f"✅ 点击目标：({click_x}, {click_y})")
            return True
    return False

def single_game_flow():
    """单次游戏流程（从开人机到返回大厅）"""
    print("\n===== 开始单次游戏流程 =====")

    # 操作序列：开人机、选关卡、触发匹配
    operations = [
        (748, 787, 1.2),
        (613, 519, 1.2),
        (1072, 879, 1.2),
        (310, 915, 1.2),
        # 滚轮操作（选第一关）
        ("scroll", 2000, 1),
        ("scroll", 2000, 1),
        ("scroll", 2000, 1),
        ("scroll", 2000, 1),
        (426, 202, 2),
        # 触发匹配
        (1100, 960, 3),
    ]

    # 执行基础操作序列
    for op in operations:
        if op[0] == "scroll":
            pyautogui.scroll(op[1])
        else:
            pyautogui.moveTo(op[0], op[1])
            pyautogui.click()
        time.sleep(op[2])

    # 1. 检测begin.png，匹配到则点击并继续（仅点击一次）
    print("等待检测 begin.png...")
    begin_clicked = False
    while True:
        is_match, max_sim = detect_template(template_begin, w_begin, h_begin, threshold=0.75)
        if not begin_clicked and is_match:
            click_template(template_begin, w_begin, h_begin)
            begin_clicked = True
            print(f"begin.png 匹配成功（相似度：{max_sim:.3f}），继续流程")
            time.sleep(1.5)  # 延长等待，确保界面跳转
            break
        # 每5秒打印一次相似度，方便调试
        time.sleep(0.3)

    # 选英雄+确认（延长等待，适配界面加载）
    time.sleep(5)
    pyautogui.moveTo(106, 205)
    pyautogui.click()
    time.sleep(1)
    pyautogui.moveTo(1673, 973)
    pyautogui.click()
    time.sleep(1)

    # 2. 无限防踢循环（核心优化）：检测到over.png则终止
    print("进入无限防踢循环，等待 over.png...")
    skill_seq = [
        (1685, 884),  # 普攻
        (1399, 632),  # 升级二技能
        (1490, 726)   # 释放二技能
    ]
    over_detected = False
    check_interval = 5  # 每5秒打印一次相似度，方便调试
    check_count = 0
    while True:
        # 优先检测over.png，匹配到则执行点击逻辑
        is_over_match, over_sim = detect_template(template_over, w_over, h_over, threshold=0.75)
        if not over_detected and is_over_match:
            print(f"✅ 检测到 over.png（相似度：{over_sim:.3f}），准备退出")
            click_template(template_over, w_over, h_over)
            # 间隔1秒点击第二次
            time.sleep(1)
            click_template(template_over, w_over, h_over)
            print("✅ 已间隔1秒点击两次 over.png")
            over_detected = True
            time.sleep(2)  # 等待界面响应
            break

        # 调试用：每5秒打印一次当前相似度，确认是否在正常检测
        check_count += 1
        if check_count >= check_interval / 0.3:
            print(f"over.png 未检测到（当前最高相似度：{over_sim:.3f}），继续防踢")
            check_count = 0

        # 执行一轮防踢操作，每步后再次检测
        for pos in skill_seq:
            pyautogui.moveTo(pos)
            pyautogui.click()
            time.sleep(0.8)
            
            # 二次检测over.png，快速响应
            is_over_match, over_sim = detect_template(template_over, w_over, h_over, threshold=0.75)
            if not over_detected and is_over_match:
                print(f"✅ 检测到 over.png（相似度：{over_sim:.3f}），准备退出")
                click_template(template_over, w_over, h_over)
                time.sleep(1)
                click_template(template_over, w_over, h_over)
                print("✅ 已间隔1秒点击两次 over.png")
                over_detected = True
                time.sleep(2)
                break
        else:
            continue
        break

    # 结束比赛+返回大厅（优化等待时间）
    pyautogui.moveTo(937, 902)
    pyautogui.click()
    time.sleep(1)
    pyautogui.click()
    time.sleep(1.5)
    pyautogui.moveTo(791, 931)
    pyautogui.click()
    time.sleep(1.5)
    pyautogui.moveTo(1090, 750)
    pyautogui.click()
    time.sleep(1)

    print("===== 单次游戏流程结束，准备下一轮 =====")

def game_auto_operation():
    """游戏自动化主流程（执行两次循环）"""
    print("===== 游戏自动操作启动 =====")
    print("3秒后开始，请确保游戏在前台可视～")
    time.sleep(3)

    # 执行两次完整游戏流程
    for cycle in range(1, 30):
        print(f"\n========== 开始第 {cycle} 轮循环 ==========")
        single_game_flow()
        # 两轮之间延长等待，确保界面完全刷新
        if cycle < 2:
            print("等待界面刷新，准备下一轮...")
            time.sleep(1)

    print("\n🎉 两次循环全部完成！")

if __name__ == "__main__":
    try:
        game_auto_operation()
    except KeyboardInterrupt:
        print("\n❌ 程序被用户手动中断")
    except Exception as e:
        print(f"\n❌ 程序执行出错：{str(e)}")