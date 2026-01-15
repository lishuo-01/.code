from playwright.sync_api import sync_playwright

def save_webpage():
    url = "https://www.byhy.net/etc/playwright/01/"
    
    with sync_playwright() as p:
        # 启动浏览器 (headless=True 表示后台运行，不弹出窗口)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"正在访问: {url} ...")
        page.goto(url)
        
        # 获取网页完整的源代码
        content = page.content()
        
        # 保存到本地文件
        file_name = "playwright_tutorial_01.html"
        with open(file_name, "w", encoding="utf-8") as f:
            f.write(content)
            
        print(f"✅ 成功！网页源代码已保存为: {file_name}")
        browser.close()

if __name__ == "__main__":
    save_webpage()