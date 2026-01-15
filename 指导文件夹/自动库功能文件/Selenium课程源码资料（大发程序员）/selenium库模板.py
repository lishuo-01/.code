from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# 用到的常量
CHROME_DRIVER_PATH = r"F:\pycharm2025\.code\chromedriver.exe"
INPUT_ELEMENT_XPATH = r"/html/body/div[2]/div/div/div[2]/div[2]/div[2]/div[1]/div/div/input"
INPUT_BUTTON_XPATH = r"/html/body/div[2]/div/div/div[2]/div[2]/div[2]/div[1]/div/div/button"
OTHER_CHECK = r"/html/body/div[2]/div/div/div[1]/div/dl/dd[14]/a"
TOOLS_FOR_CHEIF = r"/html/body/div[2]/div/div/div[2]/div[14]/div[2]/div/ul[1]/li[2]/a"

IP_LOCATION = r"/html/body/div[2]/div[2]/div[1]/a[2]"

  

# ========== 核心：封装浏览器配置函数（指定你的驱动路径） ==========
def init_chrome_browser():
    """
    初始化Chrome浏览器（精准指向你的驱动路径）
    """
    # 1. 基础兼容配置（精简无冲突）
    chrome_options = Options()
    chrome_options.add_experimental_option("detach", True)  # 不自动关闭
    chrome_options.add_argument('--start-maximized')        # 全屏启动
    chrome_options.add_argument('--no-sandbox')             # 兼容虚拟环境
    chrome_options.add_argument('--disable-gpu')            # Windows适配
    chrome_options.add_argument('--disable-dev-shm-usage')  # 解决内存不足

    # 2. 关键：指定你本地的ChromeDriver路径
    driver_path = r"F:\pycharm2025\.code\chromedriver.exe"  # 你的驱动路径（r避免转义）
    service = Service(executable_path=driver_path)          # 绑定驱动服务

    # 3. 启动浏览器（强制使用指定驱动）
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # 隐性等待页面加载完成（如果元素加载完成立刻执行，超时没完成报错） 
    driver.implicitly_wait(5)  
    return driver

# ========== 调用函数测试（极简验证） ==========
def test_browser():
    try:
        # 启动浏览器（使用指定驱动，用变量driver接收）
        driver = init_chrome_browser()
        print(r"✅ Chrome浏览器启动成功 , 驱动路径：" + CHROME_DRIVER_PATH )
        
        # 访问简单网站验证元素操作
        driver.get("https://c.runoob.com")
        print("✅ 打开菜鸟工具官网")

        # 操作第一个网页,输入框输入内容
        driver.find_element(By.XPATH, INPUT_ELEMENT_XPATH).send_keys("驱动指定成功！")
        # 点击按钮
        driver.find_element(By.XPATH, OTHER_CHECK).click()

        time.sleep(0.5)
        # 点击工具导航栏的“站长工具”  ,打开新窗口
        driver.find_element(By.XPATH, TOOLS_FOR_CHEIF).click()

        # 获取所有窗口句柄
        alltab = driver.window_handles  
        print(f"所有窗口句柄：{alltab}")

        # 关闭当前窗口 , 即第一个窗口
        driver.close()  

        # 通过句柄切换到最新打开的窗口 ，即第二个窗口，在数列中索引为[1]
        driver.switch_to.window(alltab[1])  

        # 现在进入新网页了，点击新网页的IP地址查询元素
        driver.find_element(By.XPATH, IP_LOCATION).click()

        # 获取所有窗口句柄
        alltab = driver.window_handles  
        print(f"所有窗口句柄：{alltab}")

        print("✅ 元素输入操作成功")

        
        # 保持浏览器打开
        print("\n📌 测试完成！浏览器将一直打开，手动关闭后按回车结束...")
        while True:
            try:
                driver.title
                driver.implicitly_wait(1)
            except:
                break

    except Exception as e:
        print(f"❌ 启动失败：{str(e)}")
        input("按回车键退出...")
    finally:
        try:
            driver.quit()
        except:
            pass

# ========== 执行测试 ==========
if __name__ == "__main__":
    test_browser()