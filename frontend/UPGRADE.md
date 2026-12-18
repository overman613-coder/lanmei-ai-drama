# 蓝媒智创 V1.0.1 Cloud 网页升级指南

## 1. GitHub 替换
保留现有仓库及 frontend/config.json（其中可能已有正式域名）。解压 ZIP，进入 GitHub 仓库 main 分支的 backend 文件夹，点击 Add file → Upload files，上传以下六个文件：app.py、worker.py、db.py、diagnose_db.py、sqlite_schema.sql、.env.example（隐藏文件可选）。Commit changes。不要把整个 ZIP 上传，也不要多套一层目录。原 requirements.txt、skill-auto.txt、skill-v48.txt、migrations/001.sql 保留。若使用完整包新建仓库则上传整个解压目录内容。不要上传真实 .env。

## 2. Supabase
SQL Editor 执行原 backend/migrations/001.sql（可重复执行，保留已有数据；建议先备份）。确认七张表存在。已有管理员不用重新创建；若没有，在 Authentication 创建用户后用真实 UUID 执行 INSERT INTO team_members(user_id,role) VALUES ('实际UUID','admin') ON CONFLICT(user_id) DO UPDATE SET role='admin'; 关闭公开注册。
Connect → Direct → Session pooler，复制 Connection parameters 的 host、user、port、database。使用最后一次重置后的数据库密码，不是登录密码或 API key。

## 3. Railway API
服务 Settings：Root Directory /backend；Start Command `uvicorn app:app --host 0.0.0.0 --port $PORT`；Healthcheck Path `/readyz`（必须数据库可用才通过）。Variables → New Variable，逐项填写：

| 名称 | 值 |
|---|---|
| DB_HOST | Supabase Session pooler 的 host，直接复制 |
| DB_PORT | 5432 |
| DB_NAME | postgres |
| DB_USER | Supabase Session pooler 的完整 user（postgres.项目ID） |
| DB_PASSWORD | 真实原始数据库密码，不编码、不加引号或方括号 |
| DB_SSLMODE | require（程序强制 SSL require） |

删除旧 DATABASE_URL（新版也兼容旧 URI，但 DB_HOST 存在时优先使用拆分参数）。保留 SUPABASE_URL、SUPABASE_ANON_KEY、FRONTEND_ORIGIN 和已配置的模型参数。保存并 Deploy。不要把表中的中文说明当作真实值。

若 /readyz 失败，查看 Deploy Logs 中 Database connection 的分类。可临时将健康检查改为 /healthz 并生成域名，再访问 /readyz 查看分类；此时仅表示进程存活，不能视作业务上线。排除故障后恢复 /readyz。

Settings → Networking → Generate Domain，打开 HTTPS 域名加 /healthz，应返回 ok:true 和 version:1.0.1；/readyz 应返回 HTTP 200 与 ok:true。若返回 503：DB_AUTH_FAILED 核对真实密码和完整 user；DB_USER_INVALID 核对项目ID；DB_CONFIG_INVALID 核对变量；DB_SCHEMA_MISSING 执行迁移；DB_NETWORK_FAILED 核对 host/端口；DB_UNAVAILABLE 查看服务状态及日志。SQL Editor 成功不代表外部凭证有效。

## 4. Worker
同项目创建第二个 GitHub 服务，选择同一仓库，Root Directory /backend，Start Command `python worker.py`，不设 HTTP 健康检查、不生成域名。复制相同六项 DB 参数及 ARK_API_KEY、ARK_MODEL、可选 REVIEW_MODEL。先运行一个实例，保持持续运行；使用 Session pooler，不能用 transaction pooler，因为原队列使用会话级 advisory lock。数据库不可用时 Worker 每5秒以上重试，不会丢弃队列。API 与 Worker 均更新后再提交新任务。

## 5. 前端和验收
保留原 Vercel 项目；若尚未部署，参照 README 原步骤，frontend/config.json 的 api 填 Railway HTTPS 域名，API 的 FRONTEND_ORIGIN 填 Vercel HTTPS origin。登录后验证团队权限、豆包和 YouTube 连通、创建题材、大纲审核、逐集生产、终审及 Word 下载。不要公开数据库密码或服务端密钥。

## 6. 回滚与限制
保留原 ZIP；如需回滚，GitHub 恢复旧文件版本，Railway 恢复 DATABASE_URL 和 /healthz，再部署 API 与 Worker。无破坏性数据库迁移。此版本不改变原有业务流程，也不新增原版尚未实现的自动选题、预算硬限制或多租户功能。真实 PostgreSQL、Railway、豆包、YouTube 和40集生产仍需在线验收。
