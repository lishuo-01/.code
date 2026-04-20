import os
import re

# 目标路径（已确认存在）
target_path = r"D:\A1考研网课\力学总类\塑性力学_弹塑性力学_CONTINUUM_THEORY_OF_PLASTICITY"

# 中文数字转阿拉伯数字的映射（覆盖到十五）
chinese2num = {
    "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
    "十一": 11, "十二": 12, "十三": 13, "十四": 14, "十五": 15
}

# 1. 获取路径下所有.mp4文件并排序
video_files = [f for f in os.listdir(target_path) if f.endswith(".mp4")]
# 按课程数字排序（保证顺序正确）
def sort_by_lesson_num(filename):
    # 提取“第X课”中的X（中文/阿拉伯数字）
    match_chinese = re.search(r"第([一二三四五六七八九十]+)课", filename)
    match_num = re.search(r"第(\d+)课", filename)
    if match_chinese:
        return chinese2num.get(match_chinese.group(1), 999)
    elif match_num:
        return int(match_num.group(1))
    else:
        return 999  # 非课程文件排最后

video_files.sort(key=sort_by_lesson_num)
renamed_count = 0

print(f"🔍 找到{len(video_files)}个MP4文件，开始重命名：\n")

# 2. 批量重命名视频文件
for file in video_files:
    old_path = os.path.join(target_path, file)
    new_name = None
    
    # 匹配“第+中文数字+课”（如第一课、第十一课）
    match_chinese = re.search(r"第([一二三四五六七八九十]+|十一|十二|十三|十四|十五)课", file)
    # 匹配“第+阿拉伯数字+课”（如第1课、第11课）
    match_num = re.search(r"第(\d+)课", file)

    if match_chinese:
        chinese_num = match_chinese.group(1)
        num = chinese2num.get(chinese_num, None)
        if num:
            # 构造新名称：数字.原名称（保留.mp4后缀）
            new_name = f"{num}.{file}"
    elif match_num:
        num = match_num.group(1)
        new_name = f"{num}.{file}"

    # 执行重命名
    if new_name:
        new_path = os.path.join(target_path, new_name)
        os.rename(old_path, new_path)
        print(f"✅ 已重命名：{file} → {new_name}")
        renamed_count += 1
    else:
        print(f"⏩ 跳过非课程文件：{file}")

# 3. 最终统计
print(f"\n📊 重命名完成！共处理{len(video_files)}个MP4文件，成功重命名{renamed_count}个。")