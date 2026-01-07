import re
from pathlib import Path
import requests
from requests.exceptions import RequestException, ConnectionError, Timeout

def download_homework_file(output_filename: str, cookie: str):
    """
    从指定的下载链接文件（output_filename）中提取链接，下载学生作业
    :param output_filename: 下载链接文件名（如"2025-12-04作业下载链接.html"）
    :param cookie: 请求用的Cookie字符串
    :return: 元组 (成功下载数, 失败下载数, 失败详情列表)
    """
    # ========== 1. 基础配置 ==========
    # 配置请求头（Cookie由外部传入，User-Agent固定）
    HEADERS = {
        "Cookie": cookie,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    # 下载文件夹（自动创建）
    DOWNLOAD_DIR = Path("学生作业下载")
    DOWNLOAD_DIR.mkdir(exist_ok=True)

    # ========== 2. 工具函数：清理非法文件名 ==========
    INVALID_CHAR_PATTERN = re.compile(r'[\/:*?"<>|]')  # Windows非法字符
    def clean_filename(filename):
        """清理文件名中的非法字符和乱码，返回合规文件名"""
        if not filename:
            return "未知文件"
        
        # 1. 替换Windows非法字符为下划线
        filename = INVALID_CHAR_PATTERN.sub('_', filename)
        # 2. 去除不可打印的控制字符
        filename = ''.join(char for char in filename if char.isprintable())
        # 3. 统一空格格式，去除首尾空格
        filename = filename.replace('　', ' ').strip()
        # 4. 兜底：空文件名处理
        if not filename or filename.strip('_') == '':
            filename = "未命名文件"
        
        return filename

    # ========== 3. 定位并读取下载链接文件 ==========
    # 匹配当前/上级目录下的output_filename文件
    target_files = list(Path(".").glob(f"**/{output_filename}")) + list(Path("..").glob(f"**/{output_filename}"))
    if not target_files:
        print(f"❌ 未找到下载链接文件：{output_filename}")
        return (0, 0, [f"未找到文件：{output_filename}"])
    
    target_path = target_files[0]
    print(f"✅ 找到下载链接文件：{target_path.absolute()}")

    # ========== 4. 读取文件内容并提取下载链接 ==========
    try:
        with open(target_path, "r", encoding="utf-8") as f:
            html_content = f.read()
    except UnicodeDecodeError:
        # 兼容GBK编码的文件
        with open(target_path, "r", encoding="gbk") as f:
            html_content = f.read()
        print(f"⚠️  文件{output_filename}采用GBK编码读取")
    except Exception as e:
        error_msg = f"❌ 读取文件失败：{str(e)}"
        print(error_msg)
        return (0, 0, [error_msg])

    # ========== 5. 正则提取学生信息和下载链接 ==========
    obj1 = re.compile(
        r'\[(?P<num>\d+)\] 学生姓名：(?P<name>.*?)\n下载链接：(?P<downURL>.*?)\n---------------',
        re.S  # 让.匹配换行符
    )
    result1 = obj1.finditer(html_content)
    match_list = list(result1)  # 转换为列表，方便统计

    if not match_list:
        print("⚠️  未从文件中提取到任何下载链接")
        return (0, 0, ["无可用下载链接"])

    # ========== 6. 批量下载作业文件 ==========
    success_count = 0
    fail_count = 0
    fail_list = []

    for match in match_list:
        # 提取并清洗数据
        num = match.group("num").strip()
        name = match.group("name").strip() or "未知学生"
        down_url = match.group("downURL").strip()

        print(f"\n正在处理第 {num} 个文件 | 学生：{name}")

        # 跳过空链接
        if not down_url or down_url in ["#", "javascript:void(0)"]:
            fail_msg = f"{num} - {name}：链接为空"
            print(f"❌ {fail_msg}")
            fail_count += 1
            fail_list.append(fail_msg)
            continue

        try:
            # 流式下载（适合大文件）
            response = requests.get(
                down_url,
                headers=HEADERS,
                timeout=30,
                stream=True,
                allow_redirects=True
            )
            response.raise_for_status()  # 触发HTTP错误（4xx/5xx）

            # 提取文件后缀（优先响应头，其次链接，兜底PDF）
            file_suffix = ".pdf"
            # 1. 从Content-Disposition提取原始文件名后缀
            if "Content-Disposition" in response.headers:
                disposition = response.headers["Content-Disposition"]
                name_match = re.search(r'filename="?([^";]+)"?', disposition)
                if name_match:
                    original_name = name_match.group(1)
                    file_suffix = Path(original_name).suffix or file_suffix
            # 2. 从链接提取后缀（兜底）
            if file_suffix == ".pdf":
                url_suffix = Path(down_url).suffix
                if url_suffix and len(url_suffix) <= 5:
                    file_suffix = url_suffix

            # 生成合规文件名
            clean_student_name = clean_filename(name)
            file_name = f"{num}_{clean_student_name}{file_suffix}"
            file_path = DOWNLOAD_DIR / file_name

            # 处理重复文件（添加数字后缀）
            if file_path.exists():
                file_stem = file_path.stem
                count = 1
                while (DOWNLOAD_DIR / f"{file_stem}_{count}{file_suffix}").exists():
                    count += 1
                file_path = DOWNLOAD_DIR / f"{file_stem}_{count}{file_suffix}"

            # 流式写入文件
            with open(file_path, "wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB分块
                    if chunk:
                        file.write(chunk)

            print(f"✅ 下载成功！保存至：{file_path}")
            success_count += 1

        except ConnectionError:
            fail_msg = f"{num} - {name}：网络连接错误"
        except Timeout:
            fail_msg = f"{num} - {name}：请求超时（30秒）"
        except RequestException as e:
            fail_msg = f"{num} - {name}：请求异常 - {str(e)}"
        except Exception as e:
            fail_msg = f"{num} - {name}：未知错误 - {str(e)}"
        # 统一处理失败逻辑
        if 'fail_msg' in locals():
            print(f"❌ {fail_msg}")
            fail_count += 1
            fail_list.append(fail_msg)
            # 清空fail_msg，避免下一次循环复用
            del locals()['fail_msg']

    # ========== 7. 输出下载汇总 ==========
    print("\n" + "=" * 60)
    print(f"📊 下载完成汇总 | 总计：{success_count + fail_count} 个文件")
    print(f"✅ 成功下载：{success_count} 个")
    print(f"❌ 下载失败：{fail_count} 个")
    if fail_list:
        print("\n❌ 失败详情：")
        for idx, fail in enumerate(fail_list, 1):
            print(f"  {idx}. {fail}")
    print(f"\n📁 所有成功文件保存至：{DOWNLOAD_DIR.absolute()}")

    return (success_count, fail_count, fail_list)

# ========== 测试调用示例 ==========
if __name__ == "__main__":
    # 测试参数（替换为实际值）
    test_output_filename = "2025-12-04作业下载链接.html"
    test_cookie = "JSESSIONID=你的有效Cookie; session_id=你的SessionID"
    
    # 调用函数
    success, fail, fail_details = download_homework_file(test_output_filename, test_cookie)
    print(f"\n测试结果：成功{success}个，失败{fail}个")