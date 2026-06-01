#!/usr/bin/env python3
"""
告警转发网关
接收 Alertmanager Webhook → 转发到钉钉/企业微信/飞书
"""
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# ========== 填写你的Webhook ==========
DINGTALK  = "https://oapi.dingtalk.com/robot/send?access_token=YOUR_DINGTALK_TOKEN"
WECOM     = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_WECOM_KEY"
FEISHU    = "https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_FEISHU_TOKEN"
# =====================================


def format_message(payload: dict) -> str:
    """把Alertmanager的Webhook格式化成可读文本"""
    alerts  = payload.get("alerts", [])
    status  = payload.get("status", "firing")
    emoji   = "🚨" if status == "firing" else "✅"
    action  = "告警触发" if status == "firing" else "告警恢复"

    lines = [f"{emoji} {action}  共{len(alerts)}条\n{'='*30}"]

    for alert in alerts:
        labels      = alert.get("labels", {})
        annotations = alert.get("annotations", {})
        lines.append(f"名称: {annotations.get('summary', labels.get('alertname'))}")
        lines.append(f"主机: {labels.get('instance', '未知')}")
        lines.append(f"级别: {labels.get('severity', '').upper()}")
        lines.append(f"详情: {annotations.get('description', '')}")
        lines.append("-" * 30)

    return "\n".join(lines)


def send(url, payload):
    try:
        r = requests.post(url, json=payload, timeout=5)
        print(f"推送结果: {r.status_code} {r.text}")
    except Exception as e:
        print(f"推送失败: {e}")


@app.route("/dingtalk", methods=["POST"])
def dingtalk():
    content = format_message(request.json)
    send(DINGTALK, {"msgtype": "text", "text": {"content": content}})
    return jsonify({"status": "ok"})


@app.route("/wecom", methods=["POST"])
def wecom():
    content = format_message(request.json)
    send(WECOM, {"msgtype": "text", "text": {"content": content}})
    return jsonify({"status": "ok"})


@app.route("/feishu", methods=["POST"])
def feishu():
    content = format_message(request.json)
    send(FEISHU, {"msg_type": "text", "content": {"text": content}})
    return jsonify({"status": "ok"})


@app.route("/alert", methods=["POST"])
def alert_all():
    """默认接口：全渠道发送"""
    content = format_message(request.json)
    send(DINGTALK, {"msgtype": "text", "text": {"content": content}})
    send(FEISHU,   {"msg_type": "text", "content": {"text": content}})
    return jsonify({"status": "ok"})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    print("告警转发网关启动: 0.0.0.0:8888")
    app.run(host="0.0.0.0", port=8888)