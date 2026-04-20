import time
import re
import urllib.parse
import requests
from playwright.sync_api import sync_playwright

def translate_to_english(text):
    """
    使用 MyMemory 免费接口将中文翻译为英文，彻底规避 Python 3.13 兼容性问题
    """
    try:
        # 1. 净化中文，只保留核心词汇以提高翻译准确度
        words = re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', text)
        clean_zh = "".join(words)[:50] # 限制长度防止请求失败
        
        # 2. 调用 MyMemory 免费 API (无需 API Key)
        url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(clean_zh)}&langpair=zh-CN|en"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        # 3. 获取翻译结果
        english_text = data['responseData']['translatedText']
        
        # 4. 强力净化英文名：只留字母数字，空格转下划线
        # 这样处理后的文件名在 VS Code 插件里 100% 不会报错
        clean_en = re.sub(r'[^a-zA-Z0-9\s]', '', english_text)
        safe_en = clean_en.strip().replace(" ", "_")
        
        # 限制长度并在为空时兜底
        result = safe_en[:1000] if safe_en else f"video_{int(time.time())}"
        return result
    except Exception as e:
        print(f"⚠️ 翻译由于网络或接口原因失败: {e}")
        # 兜底：如果翻译失败，返回一个带时间戳的英文名，确保程序不崩
        return f"video_download_{int(time.time())}"

def get_video_info_and_m3u8(web_url, selector_index=2):
    m3u8_url = None
    safe_title = f"video_{int(time.time())}" 
    
    with sync_playwright() as p:
        print(f"📡 [1/4] 正在启动嗅探器并准备翻译标题...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        def handle_request(request):
            nonlocal m3u8_url
            if ".m3u8" in request.url and not m3u8_url:
                m3u8_url = request.url

        page.on("request", handle_request)

        try:
            page.goto(web_url, wait_until="domcontentloaded", timeout=60000)
            
            try:
                title_xpath = "/html/body/div[3]/main/div[3]/a"
                page.wait_for_selector(f"xpath={title_xpath}", timeout=5000)
                raw_title = page.locator(f"xpath={title_xpath}").inner_text()
                
                if raw_title:
                    print(f"📄 原始中文标题: {raw_title.strip()}")
                    # 关键步骤：执行纯英文翻译
                    start_time = time.time()
                    safe_title = translate_to_english(raw_title)
                    end_time = time.time()
                    print(f"✅ 翻译完成！英文标题: {safe_title} (耗时: {int(end_time - start_time)}秒)")
                    print(f"🌍 纯英文保存名: {safe_title}.mp4")
            except Exception as e:
                print(f"⚠️ 标题提取失败")

            page.get_by_role("button").nth(selector_index).click()
            for _ in range(10):
                if m3u8_url: break
                page.wait_for_timeout(1000)
                
        finally:
            browser.close()
            
    return m3u8_url, safe_title