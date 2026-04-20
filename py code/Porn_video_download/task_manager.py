import os
import shutil
import time
from sniffer import get_video_info_and_m3u8
from downloader import download_all_assets
from merger import fast_merge
from utils import Stopwatch, safe_filename, Logger, TaskSignal

def run_download_workflow(target_url):
    temp_folder = "cache_ts_parts"
    watch = Stopwatch()
    overall_start = time.time()

    try:
        TaskSignal.reset() # 开始前重置
        
        Logger.write("📡 [1/4] 正在解析网页地址...")
        m3u8_url, raw_title = get_video_info_and_m3u8(target_url)
        
        if not TaskSignal.is_running: return False, None
        if not m3u8_url:
            Logger.write("❌ 嗅探失败")
            return False, None
        
        title = safe_filename(raw_title)
        Logger.write(f"✅ 捕获成功！文件名: {title} (耗时: {watch.lap()}s)")

        if not TaskSignal.is_running: return False, None

        Logger.write("🚀 [2/4] 启动下载引擎...")
        if os.path.exists(temp_folder): shutil.rmtree(temp_folder)
        os.makedirs(temp_folder)
        
        download_all_assets(m3u8_url, temp_folder)
        
        if not TaskSignal.is_running:
            Logger.write("🛑 任务已手动停止，正在清理临时文件...")
            if os.path.exists(temp_folder): shutil.rmtree(temp_folder)
            return False, None

        Logger.write(f"📊 下载完成 (耗时: {watch.lap()}s)")

        final_name = f"{title}.mp4"
        Logger.write(f"🎬 [3/4] 正在合并视频...")
        if fast_merge(temp_folder, final_name):
            Logger.write(f"✅ 合并成功 (耗时: {watch.lap()}s)")
            Logger.write("🧹 [4/4] 正在清理缓存...")
            if os.path.exists(temp_folder): shutil.rmtree(temp_folder)
            Logger.write(f"\n🏆 全部完成！总耗时: {int(time.time() - overall_start)}s")
            return True, final_name
            
    except Exception as e:
        Logger.write(f"💥 核心流程出错: {str(e)}")
        if os.path.exists(temp_folder): shutil.rmtree(temp_folder)
        return False, None