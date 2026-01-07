import cv2
import numpy as np
import pyautogui
import mss
import time
import os

# 打印当前工作目录（方便调试路径问题）
print("当前工作目录：", os.getcwd())  

# 1. 加载模板
template_path_red = 'red.png'   # 红包模板路径
template_path_open = 'open.png' # 开红包模板路径

# 以灰度模式加载模板
template_red = cv2.imread(template_path_red, 0)  
template_open = cv2.imread(template_path_open, 0)  

# 校验模板是否加载成功
if template_red is None or template_open is None:
    raise FileNotFoundError(f"未找到模板图片，检查路径和文件名！")

# 获取模板宽高
w_red, h_red = template_red.shape[::-1]  
w_open, h_open = template_open.shape[::-1]  
print(f"red 模板尺寸：宽 {w_red} 像素，高 {h_red} 像素")
print(f"open 模板尺寸：宽 {w_open} 像素，高 {h_open} 像素")

# 2. 初始化屏幕截图工具
with mss.mss() as sct:
    monitor = sct.monitors[1]  # 截取主屏幕
    print("开始监控屏幕，等待红包出现...")
    
    # 用 while True 循环，抢到后直接 break 退出
    while True:
        # 2.1 实时截取屏幕画面
        sct_img = sct.grab(monitor)
        screen = np.array(sct_img)
        screen_gray = cv2.cvtColor(screen, cv2.COLOR_BGRA2GRAY)

        # --------------------- 第一步：找 red 模板并点击（只点击一次） ---------------------
        res_red = cv2.matchTemplate(screen_gray, template_red, cv2.TM_CCOEFF_NORMED)
        threshold_red = 0.8
        loc_red = np.where(res_red >= threshold_red)

        if loc_red[0].size > 0:  # 找到红包
            # 只处理第一个找到的红包位置
            pt = next(zip(*loc_red[::-1]), None)  # 获取第一个匹配位置
            if pt:
                # 点击红包中心
                click_x = pt[0] + w_red // 2  
                click_y = pt[1] + h_red // 2  
                pyautogui.click(click_x, click_y)
                print(f"检测到 red 红包，已点击（仅一次）：({click_x}, {click_y})")
                time.sleep(0.5)  # 等待红包展开

                # --------------------- 第二步：找 open 模板并点击 ---------------------
                sct_img_new = sct.grab(monitor)
                screen_new = np.array(sct_img_new)
                screen_gray_new = cv2.cvtColor(screen_new, cv2.COLOR_BGRA2GRAY)

                res_open = cv2.matchTemplate(screen_gray_new, template_open, cv2.TM_CCOEFF_NORMED)
                threshold_open = 0.8
                loc_open = np.where(res_open >= threshold_open)

                if loc_open[0].size > 0:  # 找到开红包按钮
                    # 只处理第一个找到的开红包按钮
                    pt_open = next(zip(*loc_open[::-1]), None)
                    if pt_open:
                        click_x_open = pt_open[0] + w_open // 2  
                        click_y_open = pt_open[1] + h_open // 2  
                        pyautogui.click(click_x_open, click_y_open)
                        print(f"检测到 open 按钮，已点击：({click_x_open}, {click_y_open})")
                        print("抢红包完成，程序退出！")
                        # 完成一次操作后直接退出所有循环
                        cv2.destroyAllWindows()
                        exit()  # 终止程序

        # 按 'q' 键手动退出
        if cv2.waitKey(1) & 0xFF == ord('q'):  
            print("用户手动退出程序")
            break

        # 控制循环频率
        time.sleep(0.1)  

cv2.destroyAllWindows()