import os
import re
import requests
import urllib3
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
from utils import Logger, retry, TaskSignal

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

@retry(max_attempts=3, delay=2)
def _download_segment(session, url, path):
    if not TaskSignal.is_running: return False # 中断检查
    r = session.get(url, timeout=15, verify=False)
    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)
        return True
    raise Exception(f"HTTP {r.status_code}")

def download_all_assets(m3u8_url, temp_dir, max_workers=10):
    abs_temp_dir = os.path.abspath(temp_dir)
    if not os.path.exists(abs_temp_dir):
        os.makedirs(abs_temp_dir)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    })

    try:
        res = session.get(m3u8_url, verify=False, timeout=10)
        content = res.text
    except Exception as e:
        Logger.write(f"❌ 无法解析 m3u8 地址: {e}")
        return 0

    # Key 下载逻辑
    key_match = re.search(r'#EXT-X-KEY:.*?URI="(.*?)"', content)
    if key_match:
        key_url = urljoin(m3u8_url, key_match.group(1))
        try:
            key_res = session.get(key_url, verify=False, timeout=10)
            if key_res.status_code == 200:
                with open(os.path.join(abs_temp_dir, "ts.key"), "wb") as f:
                    f.write(key_res.content)
        except Exception as e:
            Logger.write(f"❌ 下载密钥失败: {e}")

    ts_urls = [urljoin(m3u8_url, l.strip()) for l in content.split('\n') 
               if l and not l.startswith('#')]
    total_count = len(ts_urls)
    
    if total_count == 0: return 0

    Logger.write(f"📦 准备下载 {total_count} 个分片...")

    downloaded = 0
    def task_wrapper(task):
        nonlocal downloaded
        if not TaskSignal.is_running: return # 停止信号检查
        url, index = task
        path = os.path.join(abs_temp_dir, f"index{index}.ts")
        try:
            if _download_segment(session, url, path):
                downloaded += 1
                if downloaded % max(1, total_count // 10) == 0 or downloaded == total_count:
                    Logger.write(f" 📥 下载进度: {int((downloaded/total_count)*100)}% ({downloaded}/{total_count})")
        except: pass

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for task in [(url, i) for i, url in enumerate(ts_urls)]:
            if not TaskSignal.is_running: break
            executor.submit(task_wrapper, task)
        executor.shutdown(wait=True)

    return downloaded