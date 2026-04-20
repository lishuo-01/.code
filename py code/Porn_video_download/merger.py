import os
import re  # 👈 核心修复：必须导入正则模块
import subprocess
import shutil
from utils import Logger

def fast_merge(temp_dir, output_name):
    # 使用绝对路径，防止 FFmpeg 找不到文件
    abs_temp_dir = os.path.abspath(temp_dir)
    m3u8_path = os.path.join(abs_temp_dir, "local.m3u8")
    
    # 1. 检测是否有加密钥匙
    has_key = os.path.exists(os.path.join(abs_temp_dir, "ts.key"))
    
    # 2. 智能排序文件名 (防止 1, 10, 2 的错误排序)
    try:
        ts_files = sorted(
            [f for f in os.listdir(abs_temp_dir) if f.endswith(".ts")],
            key=lambda x: int(re.findall(r'\d+', x)[0]) if re.findall(r'\d+', x) else 0
        )
    except Exception as e:
        Logger.write(f"⚠️ 文件排序异常: {e}")
        ts_files = sorted([f for f in os.listdir(abs_temp_dir) if f.endswith(".ts")])

    if not ts_files:
        Logger.write("❌ [合并器] 错误：未发现可合并的 .ts 文件")
        return False

    # 3. 生成符合标准的 local.m3u8
    try:
        with open(m3u8_path, "w", encoding="utf-8") as f:
            f.write("#EXTM3U\n")
            f.write("#EXT-X-VERSION:3\n")
            f.write("#EXT-X-TARGETDURATION:20\n")
            f.write("#EXT-X-MEDIA-SEQUENCE:0\n")
            
            # 注入钥匙指令
            if has_key:
                f.write('#EXT-X-KEY:METHOD=AES-128,URI="ts.key"\n')
                Logger.write("📝 [合并器] 检测到加密视频，已成功注入解密密钥指令")
            
            for ts in ts_files:
                f.write("#EXTINF:10.0,\n")
                f.write(f"{ts}\n")
            f.write("#EXT-X-ENDLIST\n")
    except Exception as e:
        Logger.write(f"❌ [合并器] 写入清单失败: {e}")
        return False

    # 4. 调用 FFmpeg
    # output_name 最好也用绝对路径，避免权限问题
    abs_output_path = os.path.join(os.getcwd(), output_name)
    
    cmd = [
        'ffmpeg', '-allowed_extensions', 'ALL', '-y',
        '-i', 'local.m3u8', 
        '-c', 'copy', 
        abs_output_path
    ]
    
    Logger.write(f"🚀 [合并器] FFmpeg 开始执行封装 (共 {len(ts_files)} 个片段)...")
    
    # cwd 参数让 FFmpeg 在 cache 文件夹内部运行，这样它能直接找到 index0.ts 和 ts.key
    result = subprocess.run(cmd, cwd=abs_temp_dir, capture_output=True, text=True, encoding='utf-8')
    
    if result.returncode == 0:
        return True
    else:
        # 如果报错，把 FFmpeg 的原生错误打出来方便排查
        Logger.write(f"❌ [合并器] FFmpeg 报错:\n{result.stderr}")
        return False