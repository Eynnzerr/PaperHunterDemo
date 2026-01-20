# PaperHunter 与 Dify 集成指南

## 构建状态

✅ 镜像构建完成：
- `paperhunterdemo-paperhunter-backend`
- `paperhunterdemo-paperhunter-frontend`

---

## 与 Dify 集成方法

### 方式一：添加服务到 Dify 的 compose 文件（推荐）

在你的 Dify docker compose 文件的 `services:` 部分末尾添加以下内容：

```yaml
  # ========== PaperHunter 服务 ==========
  paperhunter-backend:
    build:
      context: /home/eynnzerr/github/PaperHunterDemo/packages/backend
      dockerfile: Dockerfile
    # 或者使用已构建的镜像：
    # image: paperhunterdemo-paperhunter-backend
    container_name: paperhunter-backend
    restart: always
    ports:
      - "28080:28080"
    environment:
      - DIFY_API_KEY=${DIFY_API_KEY:-dataset-0Ql1wmhLX3ZGAZmBagPOoqSB}
      - DIFY_BASE_URL=http://api:5001/v1
      - DIFY_DATASET_ID=${DIFY_DATASET_ID:-573acd57-52b4-4ff0-a158-04b16019d087}
      - PDF_DOWNLOAD_DIR=/app/pdf
    volumes:
      - paperhunter-pdf:/app/pdf
    networks:
      - default

  paperhunter-frontend:
    build:
      context: /home/eynnzerr/github/PaperHunterDemo/packages/frontend
      dockerfile: Dockerfile
    # 或者使用已构建的镜像：
    # image: paperhunterdemo-paperhunter-frontend
    container_name: paperhunter-frontend
    restart: always
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:28080
      - NEXT_PUBLIC_WS_URL=ws://localhost:28080
    depends_on:
      - paperhunter-backend
    networks:
      - default
```

在 `volumes:` 部分添加：

```yaml
  paperhunter-pdf:
```

### 方式二：独立运行并使用外部网络

1. **获取 Dify 网络名称**
   ```bash
   docker network ls | grep -E "dify|docker"
   ```

2. **修改 PaperHunter 的 docker-compose.yaml**
   添加外部网络配置，更新 `DIFY_BASE_URL` 为 `http://api:5001/v1`

3. **启动 PaperHunter**
   ```bash
   cd /home/eynnzerr/github/PaperHunterDemo
   docker compose up -d
   ```

---

## 关键配置说明

| 环境变量 | 说明 | 容器内使用值 |
|----------|------|--------------|
| `DIFY_BASE_URL` | Dify API 地址 | `http://api:5001/v1` |
| `DIFY_API_KEY` | 数据集 API 密钥 | 从 Dify 知识库获取 |
| `DIFY_DATASET_ID` | 数据集 ID | 从 Dify 知识库获取 |

> **注意**：在 Docker 网络内部，后端使用 `http://api:5001/v1` 访问 Dify API（`api` 是 Dify API 服务的容器名）。

---

## 快速测试

```bash
# 启动服务
docker compose up -d

# 检查状态
docker compose ps

# 查看日志
docker compose logs -f

# 测试后端 API
curl http://localhost:28080/docs

# 测试前端
curl http://localhost:3000
```

---

## 服务访问

- **前端**: http://localhost:3000
- **后端 API 文档**: http://localhost:28080/docs
- **Dify 控制台**: http://localhost (通过 nginx)
