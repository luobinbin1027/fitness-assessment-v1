# 免费部署说明：Render + Supabase

这份工程已经做过云部署适配：

- 后端支持 `DATABASE_URL` 环境变量；本地默认 SQLite，云端建议用 Supabase Postgres。
- 前端支持 `VITE_API_BASE_URL` 环境变量；部署时填后端 API 地址。

## 方案选择

### 推荐测试方案

- 后端：Render Free Web Service
- 前端：Render Free Static Site
- 数据库：Supabase Free Postgres

优点：基本免费、能跑完整前后端、数据库相对持久。缺点：Render 免费后端 15 分钟无访问会休眠，首次访问可能等 1 分钟；免费平台不适合正式商业生产。

### 纯 Render 方案

也可以后端 + 前端 + Render Free Postgres，但 Render Free Postgres 有到期限制，适合演示，不适合长期保存学员数据。

## 第 1 步：上传到 GitHub

1. 新建 GitHub 仓库，例如 `fitness-assessment-v1`。
2. 把本文件夹内所有内容上传到仓库根目录。

## 第 2 步：创建 Supabase 数据库

1. 注册并登录 Supabase。
2. New project。
3. 进入 Project Settings → Database。
4. 复制 Connection string，选择 URI 格式。
5. 建议使用 direct connection 或 transaction pooler URI，末尾可加：

```text
?sslmode=require
```

最终格式类似：

```text
postgresql://postgres.xxxxxx:你的密码@aws-0-xxx.pooler.supabase.com:6543/postgres?sslmode=require
```

## 第 3 步：部署后端到 Render

1. 打开 Render Dashboard。
2. New → Web Service。
3. 连接 GitHub 仓库。
4. 配置：

```text
Name: fitness-assessment-api
Root Directory: backend
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
Instance Type: Free
```

5. Environment Variables 添加：

```text
DATABASE_URL = 你的 Supabase PostgreSQL 连接字符串
```

6. Deploy。
7. 部署成功后，打开：

```text
https://你的后端地址.onrender.com/docs
```

能看到 FastAPI 文档就说明后端成功。

## 第 4 步：部署前端到 Render Static Site

1. Render Dashboard → New → Static Site。
2. 连接同一个 GitHub 仓库。
3. 配置：

```text
Name: fitness-assessment-web
Root Directory: frontend
Build Command: npm install && npm run build
Publish Directory: dist
```

4. Environment Variables 添加：

```text
VITE_API_BASE_URL = https://你的后端地址.onrender.com/api
```

5. Deploy。

## 第 5 步：验证

打开前端地址，按顺序测试：

1. 查看学员列表。
2. 新增学员。
3. 选择专项模板。
4. 录入测试数据。
5. 生成报告。
6. 人工审核并确认。

## 常见问题

### 前端显示不出数据

检查前端环境变量 `VITE_API_BASE_URL` 是否包含 `/api`，例如：

```text
https://fitness-assessment-api.onrender.com/api
```

修改环境变量后需要重新部署前端。

### 后端报数据库连接错误

检查 `DATABASE_URL` 是否正确，密码里如果有特殊字符，可能需要 URL 编码。Supabase 连接字符串建议带 `?sslmode=require`。

### 第一次打开很慢

Render 免费后端会在 15 分钟无访问后休眠，首次访问需要冷启动，这是免费方案的限制。

### 数据不要当正式生产数据

第一版仍然是 MVP。正式商用前需要：账号权限、备份、日志、正式参考值库、隐私合规、付费数据库和付费后端实例。
