from flask import Flask, render_template, request, jsonify, make_response
import datetime

app = Flask(__name__)

# 用于存储整蛊记录（内存存储，重启后清空）
prank_logs = []

@app.route('/')
def index():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # --- 1. 抓取访客所有可用的 HTTP 报文信息 ---
    # 获取真实 IP (处理 cpolar 穿透)
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    # 获取设备指纹 (User-Agent)
    ua_string = request.headers.get('User-Agent', 'Unknown')
    # 获取语言偏好
    lang = request.headers.get('Accept-Language', 'Unknown')
    # 获取来源页面
    referer = request.headers.get('Referer', '直接访问/书签')
    # 获取连接协议
    protocol = request.environ.get('SERVER_PROTOCOL')

    # --- 2. 识别老访客 (Cookie) ---
    visitor_tag = request.cookies.get('visitor_tag')
    is_new = False
    if not visitor_tag:
        is_new = True
        visitor_tag = f"Target_{datetime.datetime.now().strftime('%M%S%f')}"

    # --- 3. 终端情报汇总展示 ---
    print(f"\n{'='*25} 🕵️ 访客档案 {'='*25}")
    print(f"⏰ 捕获时间: {now}")
    print(f"🏷️ 访客标记: {visitor_tag} ({'新目标' if is_new else '老熟人'})")
    print(f"📍 真实 IP : {ip}")
    print(f"📱 设备指纹: {ua_string}")
    print(f"🌐 语言环境: {lang.split(',')[0]}")
    print(f"🔗 来源渠道: {referer}")
    print(f"{'='*60}\n")

    # 渲染页面并植入 Cookie
    resp = make_response(render_template('index.html'))
    if is_new:
        resp.set_cookie('visitor_tag', visitor_tag, max_age=60*60*24*30)
    return resp

@app.route('/api/report', methods=['POST'])
def handle_report():
    data = request.json
    visitor_tag = request.cookies.get('visitor_tag', 'Unknown')
    
    # 记录整蛊结果
    result = {
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "tag": visitor_tag,
        "choice": data.get('choice'),
        "msg": data.get('msg')
    }
    prank_logs.append(result)
    
    print(f"🎊 【整蛊成功】访客 [{visitor_tag}] 选择了: {result['choice']} -> 后端评价: {result['msg']}")
    
    return jsonify({"status": "received"})

if __name__ == '__main__':
    # 确保端口与 cpolar 映射一致
    app.run(host='0.0.0.0', port=8080, debug=True)