# 📊 云上监控告警体系 | Monitoring Stack

> 基于 Prometheus + Grafana + Alertmanager 构建的云服务器监控告警平台，实现指标采集、可视化、多渠道告警推送全链路闭环。

![Prometheus](https://img.shields.io/badge/Prometheus-2.48.0-orange?logo=prometheus)
![Grafana](https://img.shields.io/badge/Grafana-13.x-yellow?logo=grafana)
![Alertmanager](https://img.shields.io/badge/Alertmanager-0.26.0-red)
![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Platform](https://img.shields.io/badge/platform-阿里云ECS-blue)

-----

## 📌 项目背景

在管理阿里云 ECS 服务器过程中，缺乏对服务器资源的实时感知，磁盘满了才发现、内存溢出才告警，运维处于被动状态。

本项目通过搭建完整的可观测性平台，解决以下问题：

- 无法实时感知服务器资源状态 → **Prometheus + Node Exporter 15秒采集**
- 故障发现滞后 → **分级告警规则 + 多渠道推送，3分钟内感知**
- 数据只有数字没有趋势 → **Grafana 可视化仪表盘**
- 告警太多产生疲劳 → **Alertmanager 分组聚合 + 抑制规则**

-----

## 🏗️ 系统架构

```text
阿里云 ECS
│
├── Node Exporter  :9100   ← 采集系统指标（CPU/内存/磁盘/网络）
│
├── Prometheus     :9090   ← 定时拉取指标 + 评估告警规则
│
├── Alertmanager   :9093   ← 告警分组聚合 + 路由推送
│
├── Alert Gateway  :8888   ← 告警格式转换（Webhook → 钉钉/企业微信/飞书）
│
└── Grafana        :3000   ← 可视化仪表盘
```

**数据流向：**

```text
Node Exporter → Prometheus 采集 → 触发告警规则
                                        ↓
                              Alertmanager 路由
                                        ↓
                              Alert Gateway 转换
                                        ↓
                         钉钉 / 企业微信 / 飞书 / Email
```

-----

## 📁 项目结构

```text
monitoring-stack/
├── prometheus/
│   ├── prometheus.yml          # Prometheus主配置（采集目标、告警规则路径）
│   └── rules/
│       └── alerts.yml          # 告警规则（CPU/内存/磁盘/网络/失联）
├── alertmanager/
│   └── alertmanager.yml        # 告警路由、分组、抑制规则、邮件配置
├── alert-gateway/
│   ├── gateway.py              # 告警转发服务（Flask）
│   └── requirements.txt
├── grafana/
│   └── dashboards.md           # 仪表盘ID记录与PromQL查询语句
├── scripts/
│   ├── install.sh              # 一键安装脚本
│   └── check_status.sh         # 服务状态快速检查
└── README.md
```

-----

## ✅ 功能说明

### 1. 指标采集（Node Exporter + Prometheus）

Node Exporter 部署在每台被监控服务器上，暴露以下指标：

| 指标类型|  说明              |
| ---- | ---------------- |
|CPU |使用率、各模式占比、系统负载  |
|内存  |使用率、可用内存、Swap使用 |
|磁盘  |各挂载点使用率、读写IO    |
|网络  |入/出流量、丢包率       |
|系统  |进程数、文件描述符、系统运行时长|

Prometheus 每 **15秒** 采集一次，数据保留 **30天**。

-----

### 2. 告警规则（分级）

|告警名称    |触发条件        |持续时长|级别      |
|--------|------------|----|--------|
|CPU使用率过高|CPU > 80%   |2分钟 |warning |
|内存使用率过高 |内存 > 85%    |2分钟 |warning |
|磁盘空间不足  |磁盘 > 85%    |5分钟 |warning |
|磁盘空间严重不足|磁盘 > 90%    |1分钟 |critical|
|网络流量异常  |入流量 > 50MB/s|5分钟 |warning |
|服务器失联   |up == 0     |1分钟 |critical|

`for` 字段设计意图：避免资源瞬时毛刺造成误报，持续超阈值才真正告警。

-----

### 3. 告警路由策略

```markdown
所有告警
├── severity=critical → 钉钉 + 企业微信 + 邮件（每1小时重复）
└── severity=warning  → 仅钉钉（每4小时重复）

抑制规则：
同一台服务器，critical存在时自动压制warning，避免告警风暴
```

**告警推送样例：**

```text
🚨 告警触发  共1条
==============================
名称: localhost:9100 磁盘严重告警
主机: localhost:9100
级别: CRITICAL
详情: 磁盘 / 使用率 91.3%，请立即处理
------------------------------
```

-----

### 4. Grafana 可视化

导入仪表盘 ID **1860**（Node Exporter Full），包含：

- CPU使用率实时曲线 + 历史趋势
- 内存使用率 + 可用内存
- 磁盘使用率 + 读写速度
- 网络入/出流量
- 系统负载（1m / 5m / 15m）
- 多服务器横向对比

-----

## 🚀 快速开始

### 环境要求
|依赖    |版本                   |
|------|-------------------------|
|Linux |CentOS 7+ / Ubuntu 20.04+|
|Python|3.6+                     |
|内存    |≥ 2GB（运行所有组件）   |

### 安装步骤(命令下载太慢，直接github上下载对应版本的二进制包安装再复制到文件目录)

**1. 克隆项目**

```bash
git clone https://github.com/你的用户名/monitoring-stack.git
cd monitoring-stack
```

**2. 安装 Node Exporter**

```bash
cd /tmp

wget https://github.com/prometheus/node_exporter/releases/download/v1.7.0/node_exporter-1.7.0.linux-amd64.tar.gz

tar -xzf node_exporter-1.7.0.linux-amd64.tar.gz

cp node_exporter-1.7.0.linux-amd64/node_exporter /usr/local/bin/

systemctl start node_exporter
```

**3. 安装 Prometheus**

```bash
cd /tmp

wget https://github.com/prometheus/prometheus/releases/download/v2.48.0/prometheus-2.48.0.linux-amd64.tar.gz

tar -xzf prometheus-2.48.0.linux-amd64.tar.gz

mv prometheus-2.48.0.linux-amd64 /opt/prometheus

# 复制本项目配置
cp prometheus/prometheus.yml /opt/prometheus/

cp prometheus/rules/alerts.yml /opt/prometheus/rules/

systemctl start prometheus
```

**4. 安装 Alertmanager**

```bash
cd /tmp

wget https://github.com/prometheus/alertmanager/releases/download/v0.26.0/alertmanager-0.26.0.linux-amd64.tar.gz

tar -xzf alertmanager-0.26.0.linux-amd64.tar.gz

mv alertmanager-0.26.0.linux-amd64 /opt/alertmanager

# 复制并修改配置（填入你的邮箱/Webhook信息）
cp alertmanager/alertmanager.yml /opt/alertmanager/

systemctl start alertmanager
```

**5. 启动告警转发网关**

```bash
pip3 install -r alert-gateway/requirements.txt

cp alert-gateway/gateway.py /opt/alert-gateway/

# 编辑 gateway.py，填入你的钉钉/企业微信/飞书 Webhook
vim /opt/alert-gateway/gateway.py

systemctl start alert-gateway
```

**6. 安装 Grafana**

```bash
# 镜像安装
cat > /etc/yum.repos.d/grafana.repo << 'EOF'
[grafana]
name=grafana
baseurl=https://mirrors.tuna.tsinghua.edu.cn/grafana/yum/rpm
repo_gpgcheck=0
enabled=1
gpgcheck=0
exclude=*beta*
EOF

dnf install -y grafana

systemctl start grafana-server

# 访问 http://你的IP:3000  默认账号密码: admin/admin
```

**7. 验证所有服务**

```bash
bash scripts/check_status.sh
```

-----

## ⚙️ 配置说明

### 添加被监控服务器

编辑 `prometheus/prometheus.yml`，在 targets 中添加新服务器 IP：

```yaml
- job_name: 'linux-servers'
  static_configs:
    - targets:
        - 'localhost:9100'
        - '新服务器内网IP:9100'
```

修改后热加载（无需重启）：

```bash
curl -X POST http://localhost:9090/-/reload
```

### 修改告警阈值

编辑 `prometheus/rules/alerts.yml`，修改 `expr` 中的数值，修改后热加载：

```bash
curl -X POST http://localhost:9090/-/reload
```

### 配置告警渠道

编辑 `alertmanager/alertmanager.yml` 填入邮箱授权码，
编辑 `alert-gateway/gateway.py` 填入各渠道 Webhook URL。

-----

## 🧪 故障演练

### 场景一：CPU打满

```bash
dnf install -y stress
stress --cpu $(nproc) --timeout 300
# 约2分钟后收到告警，5分钟后收到恢复通知
```

### 场景二：内存占满

```bash
stress --vm 1 --vm-bytes 800M --timeout 180
```

### 场景三：磁盘写满

```bash
dd if=/dev/zero of=/tmp/bigfile bs=1M count=2048
df -h
rm -f /tmp/bigfile   # 测试后立即清理
```

### 场景四：模拟服务器失联

```bash
systemctl stop node_exporter
# 等待1分钟触发 critical 告警
systemctl start node_exporter
# 收到恢复通知
```

### 手动触发测试告警

```bash
curl -X POST http://localhost:9093/api/v1/alerts \
  -H "Content-Type: application/json" \
  -d '[{
    "labels": {"alertname":"链路测试","instance":"localhost:9100","severity":"warning"},
    "annotations": {"summary":"手动测试告警","description":"验证告警推送链路是否正常"}
  }]'
```

-----

## 📊 项目效果

| 指标       | 数值                 |
|---------|------------------- |
|监控采集间隔   |15秒                |
|数据保留时长   |30天                |
|告警触发到推送延迟|≤ 3分钟              |
|支持告警渠道   |钉钉 / 企业微信 / 飞书 / 邮件|
|覆盖告警规则数  |6条（含分级）            |
|演练故障场景数  |4种                 |

-----

## 🔧 技术栈

|组件            |版本    |用途            |
|--------------|------|--------------|
|Prometheus    |2.48.0|指标采集与存储、告警规则评估|
|Node Exporter |1.7.0 |系统指标暴露        |
|Alertmanager  |0.26.0|告警路由、分组、抑制    |
|Grafana       |13.x  |可视化仪表盘        |
|Python / Flask|3.x   |告警转发网关        |
|阿里云 ECS       |-     |云服务器基础设施      |
