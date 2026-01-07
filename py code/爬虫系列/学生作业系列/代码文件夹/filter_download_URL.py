import re
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import gzip
from io import BytesIO

def filterURL(htmlfilename: str, date: str, cookie: str = None):
    """
    从指定HTML文件提取学生作业下载链接，保存为【日期+作业下载链接.html】文件
    :param htmlfilename: HTML文件名（支持带/不带.html后缀，如"2025-12-04学生名单列表信息"或"2025-12-04学生名单列表信息.html"）
    :param date: 日期字符串（用于命名输出文件，如"2025-12-04"）
    :param cookie: 可选，请求用的Cookie字符串，不传则使用默认值
    :return: 元组 (是否执行成功, 提取的链接数量, 输出文件路径)
    """
    # ========== 1. Cookie参数处理（外部传入优先，无则用默认） ==========
    DEFAULT_COOKIE = "JSESSION-57c958e6894c"
    FULL_COOKIE = cookie if cookie is not None and cookie.strip() else DEFAULT_COOKIE
    HEADERS = {"Cookie": FULL_COOKIE}

    # ========== 2. 修复参数拼写错误 + 兼容文件名后缀 ==========
    if htmlfilename.endswith(".html"):
        match_pattern = f"**/{htmlfilename}"
        clean_name = htmlfilename[:-5]  # 去掉.html后缀
    else:
        match_pattern = f"**/{htmlfilename}.html"
        clean_name = htmlfilename

    # ========== 3. 扩大文件匹配范围（当前/上级/子目录） ==========
    target_files = (
        list(Path(".").glob(match_pattern)) +  # 当前目录及子目录
        list(Path("..").glob(match_pattern))   # 上级目录及子目录
    )

    # ========== 4. 处理文件未找到的情况 ==========
    if not target_files:
        error_msg = f"❌ 未找到匹配的HTML文件！匹配规则：{match_pattern}"
        print(error_msg)
        return (False, 0, "")

    # 取第一个匹配的文件（避免多文件冲突）
    target_path = target_files[0]
    print(f"✅ 找到目标HTML文件：{target_path.absolute()}")

    # ========== 5. 安全读取HTML文件（兼容UTF-8/GBK编码） ==========
    try:
        with open(target_path, "r", encoding="utf-8") as f:
            html_content = f.read()
    except UnicodeDecodeError:
        # Windows下常见的GBK编码兼容
        with open(target_path, "r", encoding="gbk") as f:
            html_content = f.read()
        print(f"⚠️  文件{clean_name}采用GBK编码读取")
    except Exception as e:
        error_msg = f"❌ 读取HTML文件失败：{str(e)}"
        print(error_msg)
        return (False, 0, "")

    # ========== 6. 正则提取学生信息 ==========
    obj1 = re.compile(
        r'<th\s+scope="row"\s+class=""\s+valign="top"><a aria-label="(?P<studentname>.*?)的尝试详情" title=".*?attemptId="(?P<attemptId>.*?)" groupAttemptId',
        re.S  # 让.匹配换行符
    )
    results = obj1.finditer(html_content)
    match_list = list(results)  # 转换为列表，方便统计和复用
    link_count = len(match_list)
    has_match = link_count > 0

    # ========== 7. 智能解压函数 ==========
    def smart_decompress(response):
        try:
            if response.headers.get("Content-Encoding") == "gzip" and response.content:
                with gzip.GzipFile(fileobj=BytesIO(response.content)) as f:
                    return f.read().decode("utf-8", errors="ignore")
        except (gzip.BadGzipFile, OSError, EOFError):
            pass
        return response.text

    # ========== 8. 初始化输出文件（用传入的date命名） ==========
    output_filename = f"{date}作业下载链接.html"
    # 清空文件并写入标题
    with open(output_filename, "w", encoding="utf-8") as f_init:
        f_init.write(f"{date}学生作业下载链接列表：\n")
        f_init.write("-" * 50 + "\n")

    # ========== 9. 遍历提取下载链接 ==========
    num = 1
    success_count = 0  # 成功提取的链接数
    for it in match_list:
        # 空值兜底
        student_name = it.group("studentname") or "未知学生"
        attemptId = it.group("attemptId") or "未知ID"

        # 构造目标URL
        DOMAIN = "https://bb.dlmu.edu.cn"
        DOMAIN_URL = "https://bb.dlmu.edu.cn/webapps/assignment/gradeAssignmentRedirector?outcomeDefinitionId=_123972_1&currentAttemptIndex=1&numAttempts=36&anonymousMode=false&sequenceId=_44502_1_0&course_id=_44502_1&source=cp_gradebook_needs_grading&viewInfo=%E9%9C%80%E8%A6%81%E8%AF%84%E5%88%86&"
        TARGET_URL = f"attempt_id={attemptId}&courseMembershipId=_2502183_1&cancelGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FviewNeedsGrading%3Fcourse_id%3D_44502_1&submitGradeUrl=%2Fwebapps%2Fgradebook%2Fdo%2Finstructor%2FperformGrading%3Fcourse_id%3D_44502_1%26cmd%3Dnext%26sequenceId%3D_44502_1_0"
        URL = DOMAIN_URL + TARGET_URL

        try:
            # 发送请求获取作业详情页
            session = requests.Session()
            session.headers.update(HEADERS)
            response = session.get(URL, timeout=30, allow_redirects=True)
            response.raise_for_status()  # 触发HTTP错误（如404/500）
            response.encoding = "utf-8"
            session.close()
            page_text = smart_decompress(response)

            # 提取下载链接
            obj2 = re.compile(r'<a class="dwnldBtn" href="(?P<downpath>.*?)" role="button">')
            down_results = obj2.finditer(page_text)
            for down_it in down_results:
                downpath = down_it.group("downpath")
                full_down_url = (DOMAIN + downpath).replace("&amp;", "&")

                # 写入链接到输出文件
                with open(output_filename, "a", encoding="utf-8") as f:
                    f.write(f"[{num}] 学生姓名：{student_name}\n")
                    f.write(f"下载链接：{full_down_url}\n")
                    f.write("-" * 50 + "\n")
                success_count += 1

        except Exception as e:
            error_msg = f"[{num}] 保存{student_name}的作业链接失败：{str(e)}"
            print(error_msg)
            # 写入错误信息到输出文件
            with open(output_filename, "a", encoding="utf-8") as f:
                f.write(f"{error_msg}\n")
                f.write("-" * 50 + "\n")

        num += 1

    # ========== 10. 结果提示 + 返回状态 ==========
    if not has_match:
        print("⚠️  未从HTML文件中匹配到学生信息，请检查正则表达式！")
        with open(output_filename, "a", encoding="utf-8") as f:
            f.write("未匹配到任何学生信息，无下载链接可提取！\n")
    else:
        print(f"\n✅ 执行完成！共提取 {success_count} 条有效作业链接，文件保存至：{output_filename}")

    return (True, success_count, output_filename)

# 测试代码（仅直接运行该模块时执行）
if __name__ == "__main__":
    print("正在测试 filter_download_URL 模块...")
    # 测试调用1：使用默认Cookie
    test_html_name = "2025-12-04学生名单列表信息"
    test_date = "2025-12-04"
    success, count, file_path = filterURL(test_html_name, test_date)
    print(f"测试结果（默认Cookie）：成功={success}，提取链接数={count}，输出文件={file_path}")

    # 测试调用2：传入自定义Cookie（替换为实际有效Cookie）
    custom_cookie = "JSESSIONID=XXXXXX; session_id=XXXXXX; s_session_id=XXXXXX; web_client_cache_guid=XXXXXX"
    success2, count2, file_path2 = filterURL(test_html_name, test_date, custom_cookie)
    print(f"测试结果（自定义Cookie）：成功={success2}，提取链接数={count2}，输出文件={file_path2}")