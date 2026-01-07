import requests
from requests.exceptions import RequestException
import time
import warnings

# 1. 忽略 SSL 证书验证警告（解决 InsecureRequestWarning）
warnings.filterwarnings('ignore', category=requests.packages.urllib3.exceptions.InsecureRequestWarning)

def safe_api_request(url, method="GET", params=None, data=None, headers=None, timeout=15, max_retries=2):
    """
    安全的 API 调用函数（修复警告+JSON 解析容错+重试机制）
    :param url: API 接口地址
    :param method: 请求方法（GET/POST）
    :param params: GET 请求参数（字典）
    :param data: POST 请求参数（字典）
    :param headers: 请求头（模拟浏览器）
    :param timeout: 超时时间（秒）
    :param max_retries: 失败重试次数
    :return: 解析后的 JSON 数据（成功）/ None（失败）
    """
    # 初始化默认参数
    if params is None:
        params = {}
    if data is None:
        data = {}
    default_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }
    if headers is None:
        headers = default_headers
    else:
        headers.update(default_headers)

    # 重试机制
    for retry in range(max_retries + 1):
        try:
            # 发送请求
            if method.upper() == "GET":
                response = requests.get(
                    url=url,
                    params=params,
                    headers=headers,
                    timeout=timeout,
                    verify=False  # 忽略 SSL 验证（必要时开启，不产生警告）
                )
            elif method.upper() == "POST":
                response = requests.post(
                    url=url,
                    data=data,
                    headers=headers,
                    timeout=timeout,
                    verify=False
                )
            else:
                print(f"错误：不支持的请求方法 {method}")
                return None

            # 状态码校验
            response.raise_for_status()

            # 空内容校验
            response_text = response.text.strip()
            if not response_text:
                print(f"重试 {retry}/{max_retries}：接口返回空内容")
                if retry < max_retries:
                    time.sleep(1)
                    continue
                else:
                    print("错误：多次重试后接口仍返回空内容")
                    return None

            # JSON 解析（核心修复 TypeError）
            try:
                result = response.json()
                print("API 调用成功！")
                # 兼容接口返回单个对象（非列表）的情况
                if isinstance(result, dict):
                    return [result]  # 转为列表，统一后续处理逻辑
                elif isinstance(result, list):
                    return result
                else:
                    print("警告：接口返回非字典/列表格式，无法处理")
                    return None
            except ValueError as e:
                print(f"重试 {retry}/{max_retries}：接口返回非 JSON 内容，错误：{e}")
                print(f"原始内容（前200字符）：{response_text[:200]}")
                if retry < max_retries:
                    time.sleep(1)
                    continue
                else:
                    print("错误：多次重试后仍无法解析 JSON")
                    return None

        except RequestException as e:
            print(f"重试 {retry}/{max_retries}：请求失败，错误：{str(e)[:100]}")
            if retry < max_retries:
                time.sleep(1)
                continue
            else:
                print("错误：多次重试后仍请求失败")
                return None

    return None

# ------------------------------
# 实战调用：稳定公开 API（修复索引错误）
# ------------------------------
if __name__ == "__main__":
    # 稳定的随机名言 API（返回格式统一）
    API_URL = "https://api.quotable.io/random"
    PARAMS = {"count": 3}  # 请求3条名言

    # 调用 API
    api_result = safe_api_request(
        url=API_URL,
        method="GET",
        params=PARAMS
    )

    # 处理结果（修复 TypeError 的核心逻辑）
    if api_result is not None and len(api_result) > 0:
        print("\n===== 名言列表 =====")
        for idx, quote in enumerate(api_result, 1):
            # 安全取值：判断键是否存在，避免 KeyError
            content = quote.get("content", "无名言内容")
            author = quote.get("author", "未知作者")
            tags = quote.get("tags", [])
            tag_str = ", ".join(tags[:3]) if tags else "无标签"
            
            print(f"\n{idx}. 名言：{content}")
            print(f"   作者：{author}")
            print(f"   标签：{tag_str}")
    else:
        print("\nAPI 调用最终失败，请检查接口地址或网络！")