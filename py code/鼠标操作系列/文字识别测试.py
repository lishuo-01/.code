import cv2
import pytesseract
from PIL import Image

# 1. 配置 Tesseract 路径（根据实际安装位置修改）
pytesseract.pytesseract.tesseract_cmd = r'F:\AI\tesseract.exe'  # Windows 示例

def preprocess_image(image_path, save_preprocessed_path=None):
    """
    预处理流程：
    1. 读取图片 → 2. 转为灰度图 → 3. 自适应阈值二值化 → 4. 形态学降噪 → 5. （可选）保存预处理图
    """
    # 读取图片（彩色）
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"未找到图片：{image_path}")
    
    # 2. 转为灰度图（去色，简化计算）
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 3. 自适应阈值二值化（适配彩色背景、光照不均）
    # 参数：灰度图，最大值255，高斯加权自适应，二值化（文字黑、背景白），块大小11，常数2
    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2
    )
    
    # 4. 形态学降噪（先开运算去噪点，再闭运算连文字）
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    opened = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    processed_img = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)
    
    # 5. 保存预处理后的图片（如果传了路径）
    if save_preprocessed_path:
        cv2.imwrite(save_preprocessed_path, processed_img)
        print(f"预处理后的图片已保存至：{save_preprocessed_path}")
    
    # 转为 PIL Image（Tesseract 需要的格式）
    return Image.fromarray(processed_img)

def ocr_with_opencv(image_path, lang='chi_sim', save_preprocessed_path=None):
    """
    完整流程：预处理 → （可选保存） → OCR 识别
    """
    try:
        # 预处理 + （可选）保存
        processed_img = preprocess_image(image_path, save_preprocessed_path)
        
        # 显示预处理后的图片（调试用）
        processed_img.show()
        
        # 6. Tesseract 识别配置（重点：psm 6 适合纯文字块）
        custom_config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(
            processed_img, 
            lang=lang, 
            config=custom_config
        )
        
        # 输出识别结果
        print(f"识别结果（语言：{lang}）：\n{text.strip()}")
        return text
    except Exception as e:
        print(f"处理出错：{e}")
        return None

# 测试入口（替换为你的图片路径）
if __name__ == "__main__":
    test_image = "begin.png"  # 你的图片路径，如 "hongbao.png"
    # 预处理后的图片保存路径（可自定义，如 'preprocessed_hongbao.png'）
    save_preprocessed_path = 'preprocessed_hongbao.png'
    
    # 执行识别 + 保存预处理图
    ocr_with_opencv(
        test_image, 
        lang='chi_sim',  # 识别简体中文
        save_preprocessed_path=save_preprocessed_path
    )