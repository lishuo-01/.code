from crawl_homework_website import crawl_blackboard
from filter_student_id import filterid
from filter_download_URL import filterURL
from download_homework_file import download_homework_file
from grade_submitter import start_submit_grade
import os  # 新增：用于提取纯文件名

# 从新请求中提取的完整Cookie（bb.dlmu.edu.cn域名）
FULL_COOKIE = "JSESSIONID=A911201100F0DC4009DF42A0372783C0; session_id=BA6C6D7DF3361B5E37DBE3B040E7C18E; s_session_id=C9EF1EB4379515BF548A0B5F6CF70970; web_client_cache_guid=fbdd5980-6661-457b-8c64-2837f6bfb91b"
# 学生名单列表信息URL（从referer中提取）
TARGET_URL = "https://bb.dlmu.edu.cn/webapps/gradebook/do/instructor/viewNeedsGrading?sortCol=attemptDate&sortDir=ASCENDING&showAll=true&editPaging=false&course_id=_44502_1&startIndex=0"

# # 调用爬虫爬需要评分总页面
# result = crawl_blackboard( FULL_COOKIE , TARGET_URL )

# # 获取完整文件名/日期，给下面的库用
# htmlfile_name = os.path.basename(crawl_blackboard(FULL_COOKIE, TARGET_URL)["save_file_path"])

# file_date = htmlfile_name.split("学生名单")[0].strip()

# # 调用获取学生id(本地筛选，无需联网，不用cookie)，筛选评分总页面
# filterid( htmlfile_name, file_date)

# # 调用获取下载链接(得进入子页面拿到，需要联网，传入cookie)，筛选评分总页面在进入子页面
# # 仅提取文件名，忽略执行状态和数量
# _, _, output_filename = filterURL(htmlfile_name, file_date, FULL_COOKIE)

# # 用上一步的链接下载文件(得进入下载页面拿到，需要联网，传入cookie)
# download_homework_file( output_filename  , FULL_COOKIE  )

# 调用学生评分提交工具，批量提交评分，（最后交分数再打开！！！！）
start_submit_grade(
    full_cookie= FULL_COOKIE ,
    id_file="2025-12-18学生id信息.csv",
    score_file="2025-12-18学生最终得分.csv"
)







