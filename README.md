# 穴栖 · 城区雨燕巢位养护封闭期

西临区的模拟协作组由两名巡查员和一名养护复核员组成。过去他们靠表格和手绘立面记载雨燕巡查。遮挡记录常被误记成未发现，同一天的重复观测易被重复计数，新发现的邻面巢位也可能赶不上已签发的施工单。穴栖接收非接触外观观测，评估立面及相邻范围的占用和证据缺口，再给养护协调员提供保护性推迟、放行、暂停和收工记录。区名、材料单和观测均为合成示例。

## 业务流程

1. 08:30 读取观测季 `SWIFT-SIM-26`，核对院落观察面、南北连廊和独立钟楼。
2. 08:45 查询院落观测，6 月 13 日的低能见度记录不计入有效调查。
3. 09:00 登记 `PLATFORM-0616` 的两日平台养护计划并排队计算。
4. 09:15 北连廊 6 月 14 日确认检测落在十天缓冲期内，复核岗登记保护性推迟。
5. 10:00 独立提交院落非接触巡视 `VISUAL-0616`，按本区局部证据放行。
6. 10:30 补录院落检测 `NEST-COURT-015`，系统暂停已放行窗口并保留原决策记录。
7. 11:00 钟楼缺乏独立调查，先保护性推迟；补齐三日、两组记录后重新评分。
8. 14:00 复核钟楼新快照、放行并登记模拟收工，台账保留所有转态。

## 核心计算与养护规则

每个模拟暴露类别有 50 个历史点位和每点 4 次观测。令 `ψ` 为占用概率，`p` 为有占用时单次检出概率。给定无检出的 `k` 次观测，占用后验为 `ψ(1−p)^k / (1−ψ+ψ(1−p)^k)`。EM 对隐含占用求期望，分别按预计占用点位数和预计占用调查次数更新 `ψ`、`p`，收敛差阈值为 `1e-9`，上限 300 次。聚合当前记录时每个清晰调查日仅作一次无检出试验，遮挡证据不进入概率计算。

演示规则要求至少三个有效调查日、两个独立巡查代码，且末次有效调查在窗口开始前七日以内。活动类别决定评估本区还是合并相邻区，确认检测会优先启用现场缓冲，模型估计超过演示阈值时也会推迟。新记录使既有评分快照失效，检测补录还会暂停受影响的已放行窗口。例程只模拟主管单位指定的限制与记录，不提供法规阈值、真实巢址或现场作业依据。

## 运行

```sh
cp .env.example .env
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
curl -fsS http://localhost:18552/api/ready
docker compose down -v --remove-orphans
```

网关与 OpenAPI 分别位于 `http://localhost:18552` 和 `http://localhost:18552/openapi.json`。直接 API 为 19552，数据库为 18052。FastAPI 和 Python worker 使用 PostgreSQL 事务和同一任务表，Redis 用于访问限流，Nginx 转发 HTTP。源码按 `backend/domain` 业务模块、`backend/foundation` 基础设施、`backend/migrations` 数据约束组织。使用 `SEED_DEMO` 控制自动载入样例，`GATEWAY_PORT`、`BACKEND_PORT` 和 `DB_PORT` 控制回环绑定，`DB_PASSWORD`、`JWT_SECRET` 用于本地数据库与 JWT。使用独立配置和长随机密钥部署到共享环境。

| 角色账号 | 权限 |
|---|---|
| `operator@demo.local` | 登记调查、提交养护范围、发起占用评分、登记收工 |
| `reviewer@demo.local` | 查询观测、发起评分、签发放行或推迟 |
| `viewer@demo.local` | 查看区域与养护台账 |

样例密码为 `Demo-Repair-2026`。本地开发可在后端目录安装 `requirements.txt`，指向可用的 `DATABASE_URL` 和 `REDIS_URL`，设置 `JWT_SECRET`，分别运行 `uvicorn app:app --reload` 与 `python -m worker`。观测和活动枚举保存在 `domain/forms.py` 及观测、养护迁移，转态在 `domain/closure_ledger.py` 与台账迁移执行。MIT 许可证见 LICENSE。
