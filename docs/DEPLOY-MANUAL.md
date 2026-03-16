# OpenCode + New API 手动部署指南

## 问题说明
SSH 连接超时，无法远程部署。需要你直接登录阿里云服务器手动执行。

## 部署步骤

### 1. 登录服务器
通过阿里云控制台的 VNC 或者修复 SSH 后登录到：121.41.87.115

### 2. 部署 New API

```bash
# 创建数据目录
mkdir -p /opt/new-api/data

# 停止旧容器（如果有）
docker stop new-api 2>/dev/null || true
docker rm new-api 2>/dev/null || true

# 运行 New API 容器
docker run -d \
  --name new-api \
  --restart always \
  -p 3000:3000 \
  -v /opt/new-api/data:/data \
  -e TZ=Asia/Shanghai \
  -e SQL_DSN=/data/new-api.db \
  -e SESSION_SECRET=random_string_here \
  -e INITIAL_ROOT_TOKEN=sk-newapi-admin-token \
  calciumion/new-api:latest \
  --log-dir /data/logs

# 检查运行状态
docker ps | grep new-api
docker logs new-api
```

### 3. 部署 OpenCode

```bash
# 安装 Node.js（如果没有）
curl -fsSL https://rpm.nodesource.com/setup_20.x | bash -
yum install -y nodejs

# 全局安装 OpenCode
npm install -g @anomalyco/opencode

# 创建工作目录
mkdir -p /opt/opencode/workspace
mkdir -p /opt/opencode/config

# 创建 systemd 服务
cat > /etc/systemd/system/opencode.service << 'EOF'
[Unit]
Description=OpenCode AI Coding Agent
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/opencode/workspace
Environment="HOME=/root"
Environment="OPENCODE_CONFIG_DIR=/opt/opencode/config"
ExecStart=/usr/bin/opencode --port 3001
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
systemctl daemon-reload
systemctl enable opencode
systemctl start opencode

# 检查状态
systemctl status opencode
journalctl -u opencode -n 50
```

### 4. 验证部署

```bash
# 检查端口监听
netstat -tlnp | grep -E '3000|3001'

# 测试 New API
curl http://localhost:3000

# 测试 OpenCode
curl http://localhost:3001
```

### 5. 配置防火墙（如果需要）

```bash
# 开放端口
firewall-cmd --permanent --add-port=3000/tcp
firewall-cmd --permanent --add-port=3001/tcp
firewall-cmd --reload
```

## 访问地址

**New API:**
- URL: http://121.41.87.115:3000
- 管理员 Token: `sk-newapi-admin-token`
- 数据目录: `/opt/new-api/data`

**OpenCode:**
- URL: http://121.41.87.115:3001
- 工作目录: `/opt/opencode/workspace`
- 配置目录: `/opt/opencode/config`

## 常用命令

```bash
# New API
docker logs -f new-api          # 查看日志
docker restart new-api          # 重启
docker stop new-api             # 停止

# OpenCode
systemctl status opencode       # 查看状态
systemctl restart opencode      # 重启
journalctl -u opencode -f       # 查看日志
```

## 备注
- New API 使用 calciumion/new-api 镜像（国内可访问）
- OpenCode 使用 npm 全局安装（避免 Docker 构建问题）
- 如果 SSH 恢复正常，我可以远程帮你部署
