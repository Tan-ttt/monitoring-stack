# Grafana 仪表盘配置记录

## 已导入仪表盘

| Dashboard ID | 名称 | 用途 |
|---|---|---|
| 1860 | Node Exporter Full | 服务器全维度监控 |

## 导入方式
Dashboards → Import → 输入ID → Load → 选择Prometheus数据源 → Import

## 核心PromQL查询

CPU使用率：
100 - (avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

内存使用率：
(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100

磁盘使用率：
(1 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) * 100

网络入流量(MB/s)：
rate(node_network_receive_bytes_total{device!="lo"}[5m]) / 1024 / 1024