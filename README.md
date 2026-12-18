# 蓝媒智创 V1.0 Cloud — 云端候选工程
无需本地 Docker。此包基于 V0.2 的真实源码升级，不是已上线服务。单企业共享工作区（不是多租户 SaaS）。

## 浏览器部署
1. 在 GitHub 创建私有仓库，网页 Upload files 上传本目录内容（保留 backend、frontend 层级，勿上传真实密钥）。
2. Supabase 新建专用项目，SQL Editor 执行 backend/migrations/001.sql。Authentication 创建或邀请团队用户，关闭公开注册；复制用户 UUID，在 SQL Editor 执行 `INSERT INTO team_members VALUES ('实际UUID','admin');`。其他用户使用 editor 或 viewer。管理员审批，编辑员创建，观察员只读。所有成员共享同一企业项目。
3. Supabase Connect 复制 Session pooler 连接串（端口通常5432，非 transaction pooler；Worker 使用 session advisory lock）。填写数据库密码并正确 URL 编码。数据库需 SSL。不要公开连接串。
4. Railway 从 GitHub 仓库创建 API 服务，Root Directory `/backend`，Start Command `uvicorn app:app --host 0.0.0.0 --port $PORT`，健康检查 `/healthz`，生成 HTTPS 域名。按 backend/.env.example 在 Variables 配置，不上传 .env。SUPABASE_ANON_KEY 使用项目 anon/publishable key（不是 service role）；SUPABASE_URL 为项目 URL。
5. Railway 同仓库创建独立 Worker 服务，Root Directory `/backend`，Start Command `python worker.py`，不要配置 HTTP 健康检查或公开域名。两个服务分别手工设置启动命令。Worker 与 API 使用同一数据库和模型配置；关闭休眠，先运行1个实例。Worker 需要持续运行的付费额度。
6. Vercel 导入仓库，Root Directory `frontend`，Framework Other，无 build command，输出目录 `.`。先在 GitHub 编辑 frontend/config.json，把 api 改成 Railway HTTPS 域名。部署后把 Vercel HTTPS origin（无尾斜杠）填入 API 的 FRONTEND_ORIGIN 并重启 API。打开 Vercel URL 登录。
7. 火山方舟 https://console.volcengine.com/ark 创建 API Key 并开通模型，设置 ARK_API_KEY、ARK_MODEL、可选 REVIEW_MODEL（同一方舟账户的模型ID）。Google Cloud https://console.cloud.google.com/ 启用 YouTube Data API v3 并创建限制到该 API 的密钥，设置 YOUTUBE_API_KEY。密钥只放 Railway Variables。重启相关服务。网页测试连接（豆包可能计费）。
8. 创建原创题材，Worker 生成大纲，管理员批准后逐集生产；两套评分均达80且无否决项才接受单集，最多3次尝试；全季终审通过后下载 Word。失败时查看错误并人工恢复。关闭浏览器不影响 Worker。

## 任务可靠性
Postgres queue 与创建/恢复事务绑定；Worker 以 session advisory lock 互斥，单集提交后轮转。进程崩溃时数据库释放锁，队列保留；尚未提交的模型调用可能重复计费，不保证 exactly-once。不可使用 transaction pooler。当前无暂停/取消、自动重试退避、预算硬限制、自动定时选题；失败需人工恢复。全季不达标需人工处理，尚无全季局部返修编辑器。时长为模型估计。V48原文保留，派生规则沿用旧版；未实现完整母本核验。

## 验收
先确认 API /healthz、登录、未登录拒绝、viewer 写入拒绝、数据库持久化、两个 API 真连接、Worker 关闭重启后继续、40集终审和下载。再进行并发及费用压测。不要将当前候选工程视作生产级安全或产能保证。未实现独立多租户、完整审计、自动市场选题、每日调度和文件对象存储；Word 按需从数据库生成。前端登录令牌仅保存在页面内存，过期需重新登录。建议正式上线前安全审查及数据库备份。
