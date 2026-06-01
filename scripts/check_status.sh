#!/bin/bash
echo "====== 监控服务状态检查 ======"
for svc in node_exporter prometheus alertmanager alert-gateway grafana-server; do
    status=$(systemctl is-active $svc 2>/dev/null)
    if [ "$status" = "active" ]; then
        echo "✅ $svc: 运行中"
    else
        echo "❌ $svc: $status"
    fi
done

echo ""
echo "====== 端口监听状态 ======"
for port in 9100 9090 9093 8888 3000; do
    if ss -tlnp | grep -q ":$port "; then
        echo "✅ 端口 $port: 监听中"
    else
        echo "❌ 端口 $port: 未监听"
    fi
done