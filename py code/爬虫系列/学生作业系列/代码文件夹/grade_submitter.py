# grade_submitter.py
from playwright.sync_api import sync_playwright, TimeoutError, expect
import os
import pandas as pd
from typing import Optional

# 基础配置常量（无敏感信息）
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
COOKIE_DOMAIN = "bb.dlmu.edu.cn"
SCREENSHOT_FOLDER = "学生评分截图"

# URL固定部分
URL_FIXED_PART1 = 'https://bb.dlmu.edu.cn/webapps/assignment/gradeAssignmentRedirector?outcomeDefinitionId=_123972_1&currentAttemptIndex=1&numAttempts=78&anonymousMode=false&sequenceId=_44502_1&course_id=_44502_1&source=cp_gradebook_needs_grading&viewInfo=%E9%9C%80%E8%A6%81%E8%AF%84%E5%88%86&'
URL_FIXED_PART2 = '&courseMembershipId=_2502238_1&cancelGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FviewNeedsGrading%3Fcourse_id%3D_44502_1&submitGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FperformGrading%3Fcourse_id%3D_44502_1%26cmd%3Dnext%26sequenceId%3D_44502_1_0'

class GradeSubmitter:
    """学生评分提交工具类"""
    
    def __init__(self, full_cookie: str):
        """
        初始化
        :param full_cookie: 完整的Cookie字符串
        """
        self.full_cookie = full_cookie
        self.student_index = 1
        # 创建截图文件夹
        if not os.path.exists(SCREENSHOT_FOLDER):
            os.makedirs(SCREENSHOT_FOLDER)
            print(f"✅ 已创建截图文件夹：{SCREENSHOT_FOLDER}")

    def _parse_cookie(self) -> list:
        """解析Cookie为Playwright格式"""
        cookies = []
        if not self.full_cookie.strip():
            return cookies
        for item in self.full_cookie.strip().split(';'):
            item = item.strip()
            if not item or '=' not in item:
                continue
            key, value = item.split('=', 1)
            cookies.append({
                "name": key.strip(),
                "value": value.strip(),
                "domain": COOKIE_DOMAIN,
                "path": "/",
                "httpOnly": True,
                "secure": True
            })
        return cookies

    def _fill_grade(self, page, point: str | int, name: str) -> None:
        """填写分数+截图"""
        try:
            page.wait_for_load_state("networkidle")
            
            # 定位并填写分数
            score_input = page.locator('input[name$="grade"]')
            expect(score_input).to_be_visible(timeout=5000)
            expect(score_input).to_be_enabled(timeout=5000)
            score_input.fill(str(point))
            print(f"✅ 已为【{name}】填写分数：{point}")

            # 保存截图
            screenshot_name = f"{self.student_index}_{name}_{point}.png"
            screenshot_path = os.path.join(SCREENSHOT_FOLDER, screenshot_name)
            page.screenshot(path=screenshot_path)
            print(f"✅ 截图已保存：{screenshot_path}")

            # 定位提交按钮（如需自动提交，取消下面注释）
            submit_button = page.locator("#currentAttempt_submitButton")
            expect(submit_button).to_be_visible(timeout=5000)
            print("✅ 提交按钮已定位（如需自动提交请取消submit_button.click()注释）")
            submit_button.click()
            page.wait_for_load_state("networkidle")
            print(f"✅ 【{name}】分数{point}提交成功！")

            self.student_index += 1

        except TimeoutError as e:
            print(f"❌ 【{name}】元素等待超时：{e}")
        except Exception as e:
            print(f"❌ 【{name}】填写评分出错：{str(e)}")

    def _run_single_grade(self, point: str | int, url: str, name: str) -> None:
        """处理单个学生评分流程"""
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=False, slow_mo=0)
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent=USER_AGENT
            )

            # 注入Cookie
            cookie_list = self._parse_cookie()
            if cookie_list:
                context.add_cookies(cookie_list)
                print("✅ Cookie注入成功")
            else:
                print("⚠️ 警告：Cookie解析为空，可能导致页面访问失败")

            page = context.new_page()
            try:
                page.goto(url, wait_until="domcontentloaded")
                print(f"✅ 页面加载完成：{page.title()}")
                self._fill_grade(page, point=point, name=name)
            except TimeoutError:
                print(f"❌ 【{name}】访问页面超时，请检查URL是否有效")
            except Exception as e:
                print(f"❌ 【{name}】主流程出错：{str(e)}")
            finally:
                # 如需手动操作，注释下面这行
                browser.close()

    def batch_grade(self, id_file: str, score_file: str, 
                    score_col: str = "最终得分", name_col: str = "姓名", id_col: str = "学生ID") -> None:
        """
        批量处理学生评分（核心接口）
        :param id_file: 学生ID CSV文件路径
        :param score_file: 学生分数 CSV文件路径
        :param score_col: 分数列名（默认适配你的实际列名：最终得分）
        :param name_col: 姓名列名（默认适配你的实际列名：姓名/学号）
        :param id_col: ID列名
        """
        # 读取CSV文件
        try:
            student_id_df = pd.read_csv(id_file, encoding="utf-8-sig")
            student_score_df = pd.read_csv(score_file, encoding="utf-8-sig")
            print(f"\n✅ 成功读取文件：")
            print(f"- ID文件：{id_file}（{len(student_id_df)}条数据）")
            print(f"- 分数文件：{score_file}（{len(student_score_df)}条数据）")
            
            # 校验列名是否存在
            if id_col not in student_id_df.columns:
                raise ValueError(f"ID文件中未找到列名【{id_col}】，当前列名：{student_id_df.columns.tolist()}")
            if score_col not in student_score_df.columns:
                raise ValueError(f"分数文件中未找到列名【{score_col}】，当前列名：{student_score_df.columns.tolist()}")
            if name_col not in student_score_df.columns:
                raise ValueError(f"分数文件中未找到列名【{name_col}】，当前列名：{student_score_df.columns.tolist()}")

        except FileNotFoundError as e:
            print(f"❌ 文件不存在：{e}")
            return
        except ValueError as e:
            print(f"❌ 列名错误：{e}")
            return
        except Exception as e:
            print(f"❌ 读取CSV文件出错：{e}")
            return

        # 批量处理每个学生
        total = len(student_id_df)
        for idx, (id_, point, name) in enumerate(zip(
            student_id_df[id_col].tolist(),
            student_score_df[score_col].tolist(),
            student_score_df[name_col].tolist()
        ), 1):
            print(f"\n===== 处理进度 {idx}/{total}：{name}（ID：{id_}，分数：{point}）=====")
            # 拼接目标URL
            target_url = URL_FIXED_PART1 + f'attempt_id={id_}' + URL_FIXED_PART2
            self._run_single_grade(point=point, url=target_url, name=name)

# 快捷调用函数
def start_submit_grade(full_cookie: str, id_file: str, score_file: str,
                       score_col: str = "最终得分", name_col: str = "姓名", id_col: str = "学生ID") -> None:
    """
    快速启动批量评分
    :param full_cookie: Cookie字符串
    :param id_file: 学生ID CSV路径
    :param score_file: 学生分数 CSV路径
    :param score_col: 分数列名（默认：最终得分）
    :param name_col: 姓名列名（默认：姓名/学号）
    :param id_col: ID列名（默认：学生ID）
    """
    submitter = GradeSubmitter(full_cookie=full_cookie)
    submitter.batch_grade(
        id_file=id_file,
        score_file=score_file,
        score_col=score_col,
        name_col=name_col,
        id_col=id_col
    )

# 测试/使用示例（单独运行该文件时执行）
if __name__ == "__main__":
    # ==================== 请修改以下配置 ====================
    # 1. 替换为你的实际Cookie
    MY_COOKIE = "JSESSIONID=7E97D43D06DAED5D575F0A02F55FAA90; session_id=EAA008B0A973A78BC943E94DF873A675; s_session_id=3C200EC4C43988744D14683E4D37F6DB; web_client_cache_guid=41b6e48c-5f17-4fb9-ade3-0a066a2cb9ec"
    
    # 2. 替换为你的实际文件路径
    ID_FILE_PATH = "2025-12-04学生id信息.csv"
    SCORE_FILE_PATH = "2025-12-04学生最终得分.csv"
    
    # 3. 列名已适配你的实际情况，无需修改
    SCORE_COL_NAME = "最终得分"
    NAME_COL_NAME = "姓名/学号"
    ID_COL_NAME = "学生ID"
    # ======================================================

    # 启动批量评分
    start_submit_grade(
        full_cookie=MY_COOKIE,
        id_file=ID_FILE_PATH,
        score_file=SCORE_FILE_PATH,
        score_col=SCORE_COL_NAME,
        name_col=NAME_COL_NAME,
        id_col=ID_COL_NAME
    )