# blackboard_crawler.py
import requests
from bs4 import BeautifulSoup
import gzip
from io import BytesIO
from datetime import datetime
import os  # 新增：规范化路径，确保跨系统兼容

class BlackboardCrawler:
    """
    大连海事大学Blackboard平台爬虫类
    对外暴露参数：cookie（登录态）、target_url（目标爬取URL）
    特性：自动生成「当日日期+学生名单列表信息.html」的保存文件名，返回完整保存路径
    """
    def __init__(self, cookie: str, target_url: str):
        self.cookie = cookie
        self.target_url = target_url
        self.headers = {"Cookie": self.cookie}
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def _smart_decompress(self, response: requests.Response) -> str:
        """【内部方法】智能解压响应内容"""
        try:
            if response.headers.get("Content-Encoding") == "gzip" and response.content:
                compressed_data = BytesIO(response.content)
                with gzip.GzipFile(fileobj=compressed_data) as f:
                    return f.read().decode("utf-8", errors="ignore")
            return response.text
        except (gzip.BadGzipFile, OSError, EOFError):
            return response.text

    def crawl(self, save_html: bool = True, save_path: str = None) -> dict:
        """
        【核心对外方法】执行爬取操作（无登录验证逻辑）
        :param save_html: 是否保存页面源码到本地，默认True
        :param save_path: 保存页面源码的路径/文件名，若为None则自动生成「当日日期+学生名单列表信息.html」，默认None
        :return: 爬取结果字典（含完整保存文件路径）
        """
        result = {
            "status": "completed",       # 仅标记爬取完成/失败
            "status_code": None,         # HTTP状态码
            "final_url": None,           # 最终跳转后的URL
            "page_title": "",            # 页面标题
            "course_list": [],           # 课程列表（[{name: "", url: ""}, ...]）
            "announcements": [],         # 公告列表
            "error_msg": "",             # 错误信息（爬取失败时填充）
            "save_file_path": ""         # 返回完整的保存文件路径
        }

        # 第一步：动态生成当日日期的文件名（若未指定save_path）
        if save_html and save_path is None:
            today_date = datetime.now().strftime("%Y-%m-%d")  # 格式：2025-12-04
            save_path = f"{today_date}学生名单列表信息.html"
            # 仅记录文件名到result，不提前return！
            result["save_file_path"] = os.path.abspath(save_path)

        try:
            # 第二步：发送请求（修复后能正常执行）
            response = self.session.get(
                self.target_url,
                timeout=30,
                allow_redirects=True
            )
            response.encoding = "utf-8"
            page_text = self._smart_decompress(response)

            # 第三步：填充基础响应信息
            result["status_code"] = response.status_code
            result["final_url"] = response.url

            # 第四步：解析页面内容
            soup = BeautifulSoup(page_text, "html.parser")
            result["page_title"] = soup.title.text.strip() if soup.title else "无标题"
            
            # 提取课程列表（去重，仅保留前10条）
            course_links = soup.find_all("a", href=lambda x: x and (
                "/webapps/blackboard/content/" in x or
                "/courses/" in x or
                "course_id" in x
            ))
            unique_courses = {}
            for link in course_links:
                course_name = link.get_text(strip=True)
                course_url = link["href"]
                if course_name and course_name not in unique_courses:
                    unique_courses[course_name] = course_url
            result["course_list"] = [
                {"name": name, "url": url} for name, url in list(unique_courses.items())[:10]
            ]
            
            # 提取公告（仅保留前5条，截断过长内容）
            announcements = soup.find_all(["div", "p", "span"], class_=lambda x: x and (
                "announcement" in x or "notice" in x or "alert" in x
            ))
            for ann in announcements[:5]:
                ann_text = ann.get_text(strip=True).replace("\n", " ").replace("  ", " ")
                if ann_text and len(ann_text) > 5:
                    result["announcements"].append(ann_text[:100] + "...")

            # 第五步：保存页面源码（若开启）
            if save_html and save_path:  # 增加save_path非空判断，避免空路径报错
                # 规范化路径，自动创建保存目录（如果需要）
                save_path = os.path.abspath(save_path)
                save_dir = os.path.dirname(save_path)
                if not os.path.exists(save_dir):
                    os.makedirs(save_dir)
                
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(page_text)
                # 记录最终的完整保存路径
                result["save_file_path"] = save_path

        except requests.exceptions.Timeout:
            result["status"] = "failed"
            result["error_msg"] = "请求超时：网络连接缓慢"
        except requests.exceptions.ConnectionError:
            result["status"] = "failed"
            result["error_msg"] = "连接失败：无法访问Blackboard系统"
        except Exception as e:
            result["status"] = "failed"
            result["error_msg"] = f"程序异常：{str(e)}（类型：{type(e).__name__}）"

        # 最终只返回result字典，包含所有信息（含文件名）
        return result

# 对外暴露的快捷函数（简化调用）
def crawl_blackboard(cookie: str, target_url: str) -> dict:
    """
    快捷爬取函数（无需实例化类，直接调用）
    :param cookie: Blackboard登录Cookie
    :param target_url: 目标URL
    :return: 爬取结果字典（含完整保存文件路径）
    """
    crawler = BlackboardCrawler(cookie, target_url)
    return crawler.crawl()

# 测试代码（仅直接运行模块时执行，导入时不生效）
if __name__ == "__main__":
    # 替换为实际有效的Cookie和URL
    TEST_COOKIE = "JSESSIONID=BB7F53061B34DB32242C254D4EF96200; session_id=E72B79D4CA4BD867E316D18BDF473455"
    TEST_URL = "https://bb.dlmu.edu.cn/webapps/gradebook/do/instructor/viewNeedsGrading?sortCol=attemptDate&sortDir=ASCENDING&showAll=true&editPaging=false&course_id=_44502_1&startIndex=0"
    
    # 调用示例
    crawl_result = crawl_blackboard(TEST_COOKIE, TEST_URL)
    
    # 打印爬取结果（重点看save_file_path）
    print("===== 爬取结果 =====")
    for key, value in crawl_result.items():
        print(f"{key}: {value}")