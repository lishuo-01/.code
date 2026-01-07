from playwright.sync_api import sync_playwright, TimeoutError, expect
import os  # 新增：用于创建文件夹
import pandas as pd

# 原始Cookie字符串
FULL_COOKIE = "JSESSIONID=7E97D43D06DAED5D575F0A02F55FAA90; session_id=EAA008B0A973A78BC943E94DF873A675; s_session_id=3C200EC4C43988744D14683E4D37F6DB; web_client_cache_guid=41b6e48c-5f17-4fb9-ade3-0a066a2cb9ec"

# User-Agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Cookie域名（抽离为常量）
COOKIE_DOMAIN = "bb.dlmu.edu.cn"

# 新增：全局序号变量，用于截图命名的序号递增
student_index = 1
# 新增：截图文件夹名称
SCREENSHOT_FOLDER = "学生评分截图"

# #1.功能函数，解析Cookie字符串给Playwright使用
def parse_cookie(cookie_str: str, domain: str) -> list:
    """解析Cookie为Playwright可识别的格式（增强健壮性）"""
    cookies = []
    if not cookie_str.strip():
        return cookies
    for item in cookie_str.strip().split(';'):
        item = item.strip()
        if not item or '=' not in item:
            continue  # 跳过空值或无效Cookie项
        key, value = item.split('=', 1)  # 按第一个等号分割（避免value含等号）
        cookies.append({
            "name": key.strip(),
            "value": value.strip(),
            "domain": domain,
            "path": "/",
            "httpOnly": True,
            "secure": True
        })
    return cookies


#2.功能函数，用playwright提交评分        （他为子函数，被父函数调用）   
# 修改：新增name参数，用于截图命名
def fill_grade(page, point: str | int, name: str) -> None:
    """
    核心逻辑：展开评分区域 → 填写分数 → 提交评分
    :param page: Playwright的Page对象
    :param point: 要填写的分数（支持字符串/数字类型）
    :param name: 学生姓名，用于截图命名
    """
    global student_index  # 声明使用全局序号变量
    try:
        # 新增：创建截图文件夹（不存在则创建）
        if not os.path.exists(SCREENSHOT_FOLDER):
            os.makedirs(SCREENSHOT_FOLDER)
            print(f"已创建截图文件夹：{SCREENSHOT_FOLDER}")

        # 等待页面完全渲染
        page.wait_for_load_state("networkidle")
        print("页面动态资源加载完成")

        # 定位分数输入框（优先按name属性，最稳定）
        score_input = page.locator('input[name$="grade"]')
        
        # 等待元素可交互
        expect(score_input).to_be_visible(timeout=5000)
        expect(score_input).to_be_enabled(timeout=5000)
        
        # 填写分数（统一转为字符串，避免类型问题）
        score_input.fill(str(point))
        print(f"已在评分输入框填写分数：{point}")

        # 新增：按「序号+姓名+分数」命名截图，并保存到指定文件夹
        screenshot_name = f"{student_index}_{name}_{point}.png"
        screenshot_path = os.path.join(SCREENSHOT_FOLDER, screenshot_name)
        page.screenshot(path=screenshot_path)  # 保存填写分数后的截图
        print(f"已保存截图：{screenshot_path}")

        # 定位提交按钮
        submit_button = page.locator("#currentAttempt_submitButton")
        expect(submit_button).to_be_visible(timeout=5000)
        print("提交按钮已定位，准备提交（如需提交请取消注释）")
        # submit_button.click()  # 如需提交，取消注释这行
        # page.wait_for_load_state("networkidle")
        # print(f"分数{point}提交成功！")

        # 新增：序号自增，为下一个学生做准备
        student_index += 1

    except TimeoutError as e:
        print(f"元素等待超时：可能是定位器错误或页面加载慢 → {e}")
    except Exception as e:
        print(f"填写评分过程出错 → {str(e)}")


#3.功能函数，启动浏览器并且执行评分脚本   (他为父函数，调用上面的fill_grade函数)
def run_grade_script(point: str | int , URL: str, name: str) -> None:
    """
    执行评分脚本的主函数
    :param point: 要填写的分数
    :param URL: 学生的评分页面URL
    :param name: 学生姓名，用于截图命名
    """
    with sync_playwright() as playwright:
        # 启动浏览器（非无头模式，慢动作1000ms）
        browser = playwright.chromium.launch(headless=False, slow_mo= 0 )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=USER_AGENT
        )
        
        # 注入Cookie
        cookie_list = parse_cookie(FULL_COOKIE, COOKIE_DOMAIN)
        if cookie_list:
            context.add_cookies(cookie_list)
            print("Cookie注入成功")
        else:
            print("警告：Cookie解析为空，可能导致页面访问失败")
        
        page = context.new_page()

        try:
            # 访问目标页面
            page.goto( URL , wait_until="domcontentloaded")
            print(f"页面加载完成，标题：{page.title()}")

            # 执行评分填写逻辑：新增传递name参数
            fill_grade(page, point=point, name=name)

            # 可选：如果需要保存最终页面截图，也按相同规则命名（如需则取消注释）
            # final_screenshot_name = f"{student_index-1}_{name}_{point}_最终页面.png"
            # final_screenshot_path = os.path.join(SCREENSHOT_FOLDER, final_screenshot_name)
            # page.screenshot(path=final_screenshot_path)
            # print(f"已保存最终页面截图：{final_screenshot_path}")

        except TimeoutError:
            print("访问页面超时，请检查网络或URL有效性")
        except Exception as e:
            print(f"主流程执行出错 → {str(e)}")
        finally:
            # 如需手动操作，注释下面的关闭代码
            # browser.close()
            pass

# 从目标文件中提取学生ID信息，并且放入URL中，让url可变          这个没有智能路径，要把文件放在根目录
studentid = pd.read_csv("25.11.27学生ID.csv", encoding="utf-8-sig")

studentpoint = pd.read_csv("25.11.27学生最终成绩.csv", encoding="utf-8-sig")

for  id , point ,name  in zip(studentid["学生ID"].tolist() , studentpoint["最终总分"]. tolist(), studentpoint["姓名"].tolist() ): 
    

    print(f"正在处理学生：{name}，身份ID：{id}，分数：{point}")
    
    # 目标URL（建议抽离为常量，方便修改）
    URL1 = 'https://bb.dlmu.edu.cn/webapps/assignment/gradeAssignmentRedirector?outcomeDefinitionId=_123972_1&currentAttemptIndex=1&numAttempts=78&anonymousMode=false&sequenceId=_44502_1_0&course_id=_44502_1&source=cp_gradebook_needs_grading&viewInfo=%E9%9C%80%E8%A6%81%E8%AF%84%E5%88%86&'
    URL2 = 'attempt_id=' + id + '&courseMembershipId=_2502238_1&cancelGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FviewNeedsGrading%3Fcourse_id%3D_44502_1&submitGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FperformGrading%3Fcourse_id%3D_44502_1%26cmd%3Dnext%26sequenceId%3D_44502_1_0'
    TARGET_URL = URL1 + URL2     #随着学生不同，URL也不同，可以批量处理


    # 修改：调用评分脚本时新增传递name参数
    run_grade_script(point=point, URL=TARGET_URL, name=name)   #调用评分脚本


