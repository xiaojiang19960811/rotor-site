#!/usr/bin/env python3
"""Writing 二级页面生成器：单一数据源 -> /tmp/articles.js + writing/<slug>.html
用法: python3 gen.py
- 文章元数据在这里维护（标题/描述/合集/栏目/是否发布）
- 正文来自 drafts/<id>-<slug>.md 和 drafts/<id>-<slug>.en.md
- 站点 CSS 直接复用 index.html 的 <style>，视觉自动同步
"""
import re, json, html, os
from datetime import datetime, timezone
from email.utils import formatdate

ROOT = "/home/hatch/workspace/rotor-site"
DRAFTS = f"{ROOT}/writing/drafts"
OUTDIR = f"{ROOT}/writing"
SITE_CSS_ANCHOR = ("<style>", "</style>")

# id, slug, 合集, 栏目, 中标题, 英标题, 中一句话, 英一句话
ARTS = [
 ("01","newsletter-newsroom","infra","build","做资讯简报：机器干活，人把关","Newsletter, Built Like a Newsroom","发现初筛归机器，核验发布归人；六道质量门禁","Machines discover and draft; humans verify and ship. Six quality gates."),
 ("02","persona-from-briefs","agent","build","从 39 份日报，反推一个数字人的人格","Deriving a Persona from 39 Briefs","不从 prompt 空想性格，从 161 条简报行为提炼人格","Don't imagine a persona from prompts — distill it from 161 briefs of behavior."),
 ("03","fork-selective-upgrade","infra","build","Fork 开源项目：选择性升级","Forking Open Source: Selective Upgrades","按主题手工吸收上游，高风险项不得无确认删除","Absorb upstream by topic, by hand. High-risk hunks need explicit sign-off."),
 ("04","proxy-media-api","infra","build","接第三方媒体 API：代理、缓存和排障纪律","Proxying Media APIs: Discipline Over Magic","同源代理流式转发不落盘；没做 A/B 前不定根因","Same-origin proxy streaming, no disk. No root cause without A/B."),
 ("05","monorepo-future-split","agent","build","单仓不拆，但按“未来可拆”组织","Monorepo, Organized for a Future Split","拒绝拆微仓政治正确，也拒绝意大利面单仓","Neither micro-repo dogma nor spaghetti monorepo."),
 ("06","ai-comics-pipeline","infra","build","AI 漫画是连续生产，不是单图生成","AI Comics Are a Production Line","角色场景道具镜头受控；生成成功≠成品","Controlled cast, sets and shots. A successful call is not a finished product."),
 ("07","one-biz-four-clients","biz","build","一个业务四个端，怎么组织代码","One Business, Four Clients: Code Organization","目录第一层按端语义命名；清洗下沉 adapter 层","Name top-level dirs by client semantics; push cleanup into adapters."),
 ("08","selfhost-video-models","infra","build","部署开源视频模型前，先看三条边界","Before Self-Hosting Open Video Models","开放权重≠开放完整链路；许可证有地域排除","Open weights ≠ open pipeline. Licenses have regional exclusions."),
 ("09","done-vs-verified","eng","garden","“已完成”不等于“已验证”","“Done” Is Not “Verified”","六个结论不能互相替代；失败证据也是证据","Six conclusions, none interchangeable. Failure is evidence too."),
 ("10","knowledge-base-rules","eng","garden","给知识库立规矩：什么算数，什么不算","Rules for the Knowledge Base","正式规则三来源；AI 推断一律进候选区","Formal rules have three sources. AI inference stays in candidates."),
 ("11","ai-codes-humans-judge","eng","garden","AI 写代码越快，人越要负责判断","The Faster AI Codes, the More Humans Must Judge","开发人员真正参与的七件事；SDD 不保证 Token 更少","Seven things developers actually do. SDD doesn't promise fewer tokens."),
 ("12","agent-memory-layers","agent","garden","Agent 的记忆怎么做分层","Layered Memory for Agents","六层分别管理；遗忘是淡出不是删除","Six layers, managed separately. Forgetting fades, not deletes."),
 ("13","calling-ai-apis","infra","garden","调 AI 接口，不能只看“通没通”","Calling AI APIs: Beyond “It Works”","8 个语义阶段；传输存活≠语义进展","Eight semantic stages. Connection alive ≠ progress made."),
 ("14","public-not-crawlable","biz","garden","公开能看，不等于能爬","Public ≠ Crawlable","红黄绿三级准入；反爬绕过永久禁止","Red/yellow/green access tiers. Anti-scrape bypass permanently banned."),
 ("15","ui-claims-proof","eng","garden","界面只讲能证明的话","UI Should Only Claim What's Proven","“任务完成≠资产确认”；不虚构统一接口","“Task done ≠ asset confirmed.” Never invent a unified API."),
 ("16","ai-app-security","infra","garden","AI 应用的安全审计：内容过滤只是最后一环","AI App Security: Filtering Is the Last Step","提示词快照是高敏证据；fail-open/fail-closed 取舍","Prompt snapshots are sensitive evidence. Fail-open vs fail-closed tradeoffs."),
 ("17","discover-execute-confirm","agent","garden","AI 做事：发现、执行、确认是三件事","Discover, Execute, Confirm: Three Separate Things","前一阶段完成不默认授权后一阶段","Finishing one phase never authorizes the next."),
 ("18","model-said-success","agent","garden","模型说“成功了”，不等于真成功了","The Model Said “Success” — Prove It","决策与执行拆开；成功结论绑定外部证据","Split deciding from doing. Success claims need external evidence."),
 ("19","h5-base","biz","garden","H5 底座：比脚手架多一层，比业务少一层","H5 Base: Thicker Than a Scaffold","带轻业务骨架的底座；路由 meta 承载语义","A base with a light business skeleton. Route meta carries semantics."),
 ("20","writing-skills","agent","garden","Skill 怎么写才有人用","Writing Skills People Actually Use","一 Skill 一任务；高频复用才沉淀","One skill, one task. Distill only what gets reused."),
 ("21","ai-remembers-too-much","agent","log","AI 记得太多：一次记忆误记复盘","When AI Remembers Too Much","14 条候选 11 条误记，模型却给 0.99 置信度","11 of 14 recalled wrong, model confidence 0.99."),
 ("22","nine-minutes-first-token","infra","log","首字等了 9 分钟：一次网关超时复盘","Nine Minutes for the First Token","95% 耗时在首有效输出前；预算 90s/180s/换号 1 次","95% of time before first semantic output. Budgets: 90s/180s/1 swap."),
 ("23","cache-billing-trap","infra","log","缓存计费的坑：三笔账必须互斥","The Cache Billing Trap","修复前按 2.25x 收费；纵向闭环测试缺失","Billed at 2.25x before the fix. The vertical test loop was missing."),
 ("24","webrtc-white-screen","infra","log","WebRTC 白屏：先别急着上 TURN","WebRTC White Screen: Don't Rush to TURN","根因是 NAT 后公网地址发布，不是必须上 TURN","Root cause: public address behind NAT, not a missing TURN."),
 ("25","team-space-leak","eng","log","团队空间看到了别人的项目：一次越权复盘","When Team Spaces Leaked Projects","空 organizationId 历史数据回退；多租户隔离教训","Empty org-id fallback on legacy data. A multi-tenant lesson."),
 ("26","tinykit-decisions","solo","build","TinyKit：一个工具站的决策链","TinyKit: Anatomy of a Decision Chain","痛点调研→31 工具→API→MCP","Pain research → 31 tools → API → MCP."),
 ("27","video-pipeline-v2-v4","solo","build","AI 视频管线：v2 到 v4 的迭代","Video Pipeline: v2 to v4","三次评审返工；字幕/边距/缓存的生产坑","Three review rounds. Subtitles, margins, cache — production pitfalls."),
 ("28","gumroad-launch","solo","build","Gumroad 上架记：三个数字产品","Gumroad Launch Notes","$9/$29/$39 定价；PayPal 收款；中国卖家坑","$9/$29/$39 pricing, PayPal payout, traps for CN sellers."),
 ("29","mcp-a2a","agent","garden","Agent 的两条连线：MCP 接工具，A2A 连 Agent","Two Protocols for Agents: MCP for Tools, A2A for Agents","Skill、MCP、A2A 各管一层；按连接形态选协议","Skill, MCP, A2A each own a layer; choose the protocol by connection shape."),
 ("30","probe-vs-path","infra","log","“探测通过”的端点，未必是线上走的端点","The Endpoint You Probed Is Not the Path Production Takes","本地门禁比上游更严；探测端点与线上链路同构","A local gate stricter than upstream; probe the path production takes."),
 ("31","api-contract-discipline","eng","garden","没确认的接口契约，前端别先固化","Don't Hardcode Unconfirmed API Contracts","契约三来源；定义缺失先确认再实现","Three contract sources; confirm before coding formal logic."),
 ("32","online-update-502","infra","log","一键\"在线更新\"，点掉了一台线上服务","One Click on \"Online Update\" Took Down Production","迁移编号语义冲突：fork 的本地重编号，上游二进制看不懂","Migration-number collision: the upstream binary couldn't read the fork's renumbering."),
 ("33","permission-intersection","eng","garden","多空间权限：交集，不是并集","Multi-Space Permissions: Intersection, Not Union","空间、组织、项目三层求交集；按钮状态只是体验，服务端门禁才是边界","Intersect space, org, and project roles; buttons are UX, server-side gates are the boundary."),
 ("34","git-object-store-rebuild","infra","log","Git 对象库坏了：别修仓库，从远端重建","When Git's Object Store Breaks: Don't Repair, Rebuild from Remote","本地对象缺失先护住工作区，再从远端补回 pack","Missing local objects? Protect the worktree first, then fetch the pack from remote."),
 ("35","user-said-data-gone","infra","log","用户说\"数据都没了\"：一次把缓存当替罪羊的复盘","When the User Says \"Data Is Gone\": A Cache Scapegoat Postmortem","两次\"数据都没了\"：一次真缓存，一次脚本中途抛错；node --check 查不出运行时顺序错","Two \"data is gone\" incidents: one real cache mismatch, one mid-script throw; node --check can't catch runtime ordering bugs."),
 ("36","agent-side-effect-gates","agent","garden","模型只管提计划：Agent 副作用的三道门","The Model Only Proposes Plans: Three Gates for Agent Side Effects","计划、补路、执行、副作用是四个阶段；副作用必须声明、授权、可恢复","Planning, path completion, execution, and side effects are four stages; side effects must be declared, authorized, and recoverable."),
 ("37","ocr-deps-incident","infra","log","pip install 成功了，不等于能推理","Pip Install Succeeded. Inference Still Broke.","安装、导入、pip check、真实推理是四个证据；没写出来的版本，不是你的配置","Install, import, pip check, and real inference are four separate proofs; a version you never pinned is not your configuration."),
 ("38","available-not-a-pass","agent","garden","「可用」是市场状态，不是通行证","\"Available\" Is a Market Status, Not a Pass","目录升级≠你的安装副本更新；“可用”不等于“你能用”","A catalog upgrade is not your install. \"Available\" is not \"usable by you\"."),
 ("39","evidence-gap-audit","eng","garden","「结构检查全绿，证据缺口还在」","A Green Lint Can't Erase Evidence Gaps","结构检查全绿是内部一致，证据齐备才是外部真实；缺口要列成清单逐项闭环","A green lint is internal consistency; closed evidence is external truth. List the gaps, close them one by one."),
 ("40","model-done-local-no","agent","garden","模型给完了，本地再说不行","The Model Finished. Local Said No.","完整返回、校验通过、归属有效、计费对账是四件事；本地拒绝另记原因，不借模型背锅","A full return, passed checks, valid ownership, settled billing — four separate facts. Log local rejections with their own cause."),
 ("41","framework-migration-review","eng","garden","换框架之前，先回答五个问题","Before Switching Frameworks, Answer Five Questions","换框架解不了的三类问题；评审先看能不能退役旧职责","Three problems a framework swap can't fix; review whether it can retire the old duties."),
 ("42","client-distribution-isolation","infra","garden","一个客户端，两种身份：隔离在发行时做，不在运行时判","One Client, Two Identities: Isolate at Distribution Time, Not at Runtime","同一套代码发两个版本：身份、数据、更新各归各，运行时不做版本分支","One codebase, two distributions: identity, data, and updates each stay separate, with no runtime version branching."),
("43","upstream-wont-merge-patch","eng","garden","上游不收的补丁，自己养：一个思考标签解析补丁的生命周期","When Upstream Won't Take Your Patch, You Maintain It Yourself: The Lifecycle of a Thinking-Tag Parser Patch","上游不收补丁不是终点，而是养护的起点：移植、验证、过期都要自己管","Upstream rejecting your patch is not the end of the patch: it is the start of its lifecycle, with porting, verification, and expiry all on you."),
 ("44","timeout-misreported-as-protocol","eng","log","报错说协议错，未必是协议错","The Error Said \"Protocol.\" It Was a Timeout.","超时被 catch-all 归成协议错，界面让人原地重试；定位先问错误在哪一层被归类","A timeout got catch-all-mapped to a protocol error, and the UI told the user to retry the input. When an error points the wrong way, ask where it was classified."),
("45","tcp-cwnd-first-token-slow","infra","log","首字慢，未必是模型慢","A Slow First Token Doesn't Mean a Slow Model","26 万 token 上下文切换模型后首字 47–81 秒：Docker netns 里 TCP CUBIC 拥塞窗口被压到 3 个 MSS；开 BBR、踢掉旧长连接后 55 秒→10 秒","After a model switch, first token took 47–81s on a 260k-token context: the Docker netns still ran TCP CUBIC with its congestion window pressed to 3 MSS; BBR plus killing stale connections brought 55s down to 10s."),
("46","update-fake-green-light","infra","log","「有新版」亮着，下载却是 404","\"Update Available\" On, 404 on Download","三层掩盖：SPA 兜底吞了清单、联调 mock 顶替生产地址、备份文件进了配置生效目录；发布后只从公网验证","Three layers of masking: an SPA fallback swallowing the manifest, a dev mock standing in for production, backups inside the live config dir — verify releases from the public internet only."),
("47","two-lines-shared-repo-split","infra","build","靠分支名分辨的两条线，早晚会混","Two Lines Told Apart by Branch Names Alone Will Mix Sooner or Later","两条线共用一个仓库、靠分支名人工分辨，分叉后误用风险只增不减；分仓的标准是目录结构本身能看出来是两条线","Two diverging lines sharing one repository, told apart only by branch names, accumulate misapplication risk; the bar for splitting is that the directory structure itself shows two lines."),
("48","empty-pool-503","infra","log","「有两个渠道」不等于真有两个","\"Two Channels\" Doesn't Mean Two Are Actually Bound","用户以为分组里有两个上游渠道，实际只绑定了一个，还被手动暂停了四天；候选集为空（pool=0）与\"全被排除\"是两回事，日志里 excluded=0 是关键诊断位","The user believed a group held two upstream channels; only one was ever bound, and it had been manually paused for four days. An empty candidate set (pool=0) is not the same as \"all excluded\" — excluded=0 in the log is the key diagnostic bit."),
("49","prove-old-build-lacks-feature","eng","log","发布前，先证明旧包没有新功能","Before Release, Prove the Old Build Lacks the Feature","三条独立证据证明旧包没有新功能；蓝绿候选验证完才切流；没验的写进边界清单","Three independent proofs that the old build lacks the feature; verify the blue-green candidate before switching; list the unverified in the boundary checklist."),
("50","low-integrity-install-exit","infra","log","「是管理员」不等于「有管理员权限」","\"Admin Account\" Doesn't Mean \"Admin Privileges\"","安装包选\"为所有用户安装\"后向导直接消失、无 UAC 提示：文件继承了父目录的低完整性标签，Windows 取用户与文件完整性较低者启动进程；排障先看 icacls 的 Mandatory Label，不看账号名","Choosing \"install for all users\" made the wizard vanish with no UAC prompt: the installer had inherited a low integrity label from its parent directory, and Windows starts processes at the lower of user and file integrity — check icacls Mandatory Label, not the account name."),
("51","cors-preflight-403","infra","log","预检 403：跨域放行要分三段查","A 403 on Preflight: Check CORS in Three Separate Stages","预检、鉴权、健康检查各查各的；白名单缺口只在预检段现形","Preflight, auth, and health checks are three separate checks; a missing allowlist only shows up in the preflight stage."),
("52","auxiliary-request-counts","infra","log","一条消息，两条账单：辅助请求也是请求","One Message, Two Usage Records: Auxiliary Requests Count Too","新会话发一句问候，网关出现两条用量记录：主回复与自动标题各算一条，顺序还不固定。","A greeting in a new session produced two gateway usage records: the main reply and the auto-generated title each count, in no fixed order."),
("53","two-version-retention","infra","garden","只留两版：正式与候选清单必须分开","Keep Two Releases: Keep the Official List Separate from Candidates","按平台只保留当前版与上一版；候选包只供验收，不进正式清单、不算上一版。","Per platform, keep only the current and previous official releases; candidates are for acceptance only, never the official list or the fallback."),
("54","internal-signing-trust","infra","garden","内部签名不是绕过：先把信任管起来","Internal Signing Is Not a Bypass: Manage Trust First","没有官方证书时，自签名能走通更新，但信任、备份与私钥交接必须先立规矩。","Without an official certificate, self-signing can carry updates, but trust, backup, and key handover need rules first."),
("55","restore-whole-session-state","agent","log","恢复一个会话，要恢复它的全部状态","Restoring a Session Means Restoring Its Whole State","主会话归档后只恢复了成员、没取消归档，用户视角等于没恢复；问候判断先分清系统事件与用户发言，恢复触发点收敛到用户明确动作。","An archived main session got its member back but not its unarchive flag — from the user's view, nothing was restored. Classify system events before judging greetings, and narrow restore triggers to explicit user actions."),
("56","mode-round-trip-stale-state","agent","log","模式切了回来，界面还停在上一站","The Mode Switched Back, but the UI Stayed Behind","底部入口只在首次渲染读一次侧栏模式，切回列表后文案与点击闭包仍停留在团队模式；共享模式要订阅，不要快照。","The bottom entry read the sidebar mode only on first render, so after switching back to the list its label and click handler still belonged to team mode — shared mode must be subscribed, not snapshotted."),
("57","per-platform-release-notes","infra","log","一份发布说明，两个平台：顶层字段必然串台","One Release Note Field, Two Platforms: The Top Level Will Mix Them Up","Windows 与 macOS 各自发版，却共用清单顶层一条发布说明，下载页必然把一方的说明贴到另一方；说明必须下沉到平台条目，缺说明就让发布失败。","Windows and macOS shipped independently but shared one top-level release note, so the download page inevitably showed one platform's notes beside the other; notes must live on the platform entry, and a missing note must fail the release."),
 ("58","spec-before-integration","eng","garden","规范先行，组合后定：插件规范完成不等于整合完成","Spec First, Combination Later: A Finished Plugin Spec Is Not a Finished Integration","十个插件包的地图、指南、验收表齐了，只是第一阶段；主包组合、既有迁移、保护例外评审通过并真正发布，才算完成。","A map, guide, and checklist for ten plugin packages is only stage one; the combination, migration, and protection exceptions must pass review and actually ship before it counts as done."),
 ("59","delete-in-use-empty-folder","eng","log","删除报“被占用”，内容其实已经没了","A Delete That Reported \"In Use\" Had Already Emptied the Folder","删除前先备份，删后先查占用者；报“被占用”时内容往往已经没了，别再重试删除。","Back up before deleting, and check the holder after; when deletion reports \"in use\", the contents are usually already gone: restore, don't retry."),
 ("60","preflight-before-build","infra","log","一次发布 100 分钟，真正构建只占 12 分钟","A 100-Minute Release, Only 12 Minutes of Building","把环境问题和脚本缺陷的发现环节放进构建循环，每修一处就要重建一次；开工前一次性体检、证据清单只维护一处，才能把发布压回约 15 分钟。","When environment and script defects are discovered inside the build loop, every fix costs a full rebuild; a single preflight pass and one source of truth for the evidence set bring the release back to about 15 minutes."),
 ("61","stale-src-overwrote-dist","infra","log","线上跑的是构建产物，不是源码：一次静默回退 26 个提交","What Runs in Production Is the Build Artifact, Not the Source","服务器残留源码比线上产物落后 26 个提交，用它重建等于静默回退；启动正常、路由却少了 7 条，验线上要看产物特征不看源码。","A leftover server source tree lagged the production artifact by 26 commits, so rebuilding from it was a silent rollback: clean startup, 7 routes missing. Verify production by artifact fingerprints, not by source."),
 ("62","macos-helper-name-mismatch","infra","log","改了一个空格，应用打不开了：macOS 助手名必须与包名逐字一致","One Space Removed, the App Won't Launch: macOS Helper Names Must Match Exactly","显示名去掉一个空格，助手包名对不上，应用启动即崩溃；改名必须同源，冒烟必须走真实启动。","A display name lost one space, the helper bundle name no longer matched, and the app died on launch: names must share one source, and smoke tests must take the real launch path."),
 ("63","committed-not-released","eng","garden","已提交、已发布、已验证，是三件事","Committed, Released, Verified: Three Different Things","源码进了仓库，不等于进了安装包；安装包上了线，不等于真实路径跑通过","Code in the repo is not code in the install; a release online is not a path verified in production."),
 ("64","stream-interrupted-retry","infra","log","流断了能不能重试，取决于错误怎么写","Whether a Broken Stream Retries Depends on How the Error Is Worded","网关的报错文案没进客户端的重试白名单，同一类流中断换个文案命运完全不同；错误分类是跨层契约。","The gateway's error wording missed the client's retry allowlist, so the same stream break met a different fate under a different wording; error classification is a cross-layer contract."),
 ("65","backup-the-right-database","infra","log","备份前，先确认你在备哪个库","Before Backing Up, Confirm Which Database You're Backing Up","一次上游大版本升级里，备份脚本用了容器的默认库名，只备出 522KB 的空库；升级能不能发，要看一本验收台账，而不是看构建绿没绿。","During one upstream major-version upgrade, the backup script used the container's default database name and produced a 522 KB empty backup; whether an upgrade can ship depends on an acceptance ledger, not on a green build."),
 ("66","package-present-not-loaded","infra","log","「包在」不等于「已加载」：一次升级后插件静默缺席","\"Package Present\" Is Not \"Loaded\": A Plugin That Silently Vanished After an Upgrade","升级同步了新包，却保留了旧的加载声明，子组件静默缺席；资格检查只验包存在不验运行状态，包、声明、运行状态要分开验。","The upgrade synced the new package but kept the old loading declarations, so the sub-component silently vanished; checks that only verify package presence cannot catch it — package, declaration, and runtime state need separate checks."),
 ("67","slot-takeover-inherits-the-cost","agent","garden","接管一个槽位，就是接管它的全部代价","Taking Over a Slot Means Taking Over Its Full Cost","遮蔽内置组件时，它带来的能力也一起消失：分组、归档、新建入口都得由接管方自己补齐。","Shadowing a built-in component also removes everything it brought: grouping, archiving, and creation entries must be rebuilt by the takeover."),
 ("68","plugin-domain-by-semantics","eng","garden","分组按语义，不按方便：一次插件分域修掉的静默失效","Group by Semantics, Not by Convenience: One Misplaced Plugin Silently Disabled a Whole Domain","插件放进哪个域，要看它是干什么的；放错一个，升级时整域跟着消失。","A plugin belongs in the domain its job describes; put it in the wrong one and an upgrade can silently drop the whole domain."),
 ("69","browser-cold-start","eng","log","可选功能别挡主路：一次浏览器冷启动复盘","An Optional Feature Must Not Block the Main Path: A Browser Cold-Start Postmortem","可选功能初始化失败，只能降级自己，不能拖住主流程；两种浏览器模式各有登录态与边界，故障不自动切换。","When an optional feature fails to initialize, it may only degrade itself, never the main flow; the two browser modes have their own login states and boundaries, with no automatic fallback."),
 ("70","dispose-race-credential-guard","eng","log","上游把销毁改成异步，凭据防护悄悄失效","When Upstream Made Disposal Async, the Credential Guard Silently Broke","防护依赖的是上游的销毁时序，不是自己的代码；上游把同步改成异步，迟到写入就落了地。","The guard depended on upstream disposal timing, not on its own code; when upstream went async, the late write landed."),
 ("71","fresh-passes-upgrade-fails","eng","log","全新安装全过，升级全炸：升级路径是另一条测试线","Fresh Install Passes, Upgrade Explodes: The Upgrade Path Is a Second Test Line","四个问题只在升级路径上炸，全新安装一个没测出来；升级后的状态要与全新安装逐项比对、差异为零才算通过。","Four problems exploded only on the upgrade path, and a fresh install caught none; post-upgrade state must match a fresh install item by item, with zero difference, to pass."),
 ("72","autonomous-research-empty-loops","agent","log","82 轮自主研究，81 轮没有新东西","82 Autonomous Research Rounds, 81 With Nothing New","自主研究 24 小时跑了 82 轮，81 轮没有新知识：无新增结果被写回成继续探索的意图，系统自己给自己派活；任务已完成、运行记录还显示在跑，状态收口也要单独验。","Autonomous research ran 82 rounds in 24 hours and 81 produced no new knowledge: a no-new-result outcome was written back as an intention to keep exploring, so the system kept assigning itself work, and a finished job whose run record still showed running means state reconciliation needs its own check."),
 ("73","false-completion-three-letters","agent","log","只改了 3 封，任务就被标成已完成","Only 3 Letters Fixed, Yet the Job Was Marked Complete","只改了 3 封就标已完成：锁过期、空结果当成功、幂等键堵死重试；失败会重试，假完成不会。","Three letters fixed, job marked complete: an expired lock, an empty result counted as success, and an idempotency key blocking retry. Failures retry; false completions don't."),
 ("74","knowledge-without-version","agent","log","写主表不建投影：47 条知识没有版本","Wrote the Row, Skipped the Projection: 47 Knowledge Entries Without a Version","新增条目只写主表、不建知识版本，详情页全是 404；兼容迁移只能补历史，不能当写入路径。","New entries wrote the main table but never created a knowledge version, so every detail page 404'd. A backfill migration patches history; it is not a write path."),
 ("75","low-label-blocked-build","eng","log","构建报权限被拒，标签却在仓库根","Build Denied on Permissions, but the Label Sat on the Repo Root","发布构建两次稳定失败在 esbuild 写临时文件，报错指向临时目录，逐层核验才发现仓库根带了 Low 完整性标签；标签覆盖为 Medium 后 1089 个模块 33 秒通过。","A release build failed twice while esbuild wrote temp files; the error pointed at the temp directory, but layer-by-layer checks found a Low integrity label on the repo root — raising it to Medium passed 1,089 modules in 33 seconds."),
 ("76","mock-passed-not-proven","eng","garden","Mock 测通了，不等于真链路通了","The Mock Passed. The Real Chain Didn't.","Mock 回归只证明页面和已模拟的请求结构；真实支付、签署与跨系统一致性，必须由真实业务链路验收。","A Mock regression proves the page and the simulated request shape; real payment, signing and cross-system consistency can only be proven by the real business chain."),
 ("77","recover-means-requeue","agent","log","改回排队，不等于重新入队","Set Back to Queued Is Not Re-Enqueued","Worker 恢复只改了库里的状态，没把任务重新放回队列；两边状态分叉后，一条僵尸任务永久堵住了调度。","Recovery rewrote the store's status but never re-enqueued the job; with the two stores diverged, one zombie job blocked the scheduler forever."),
 ("78","page-count-is-not-total","eng","log","左侧显示 50，实际有 106：别把当页条数当总数","50 Shown, 106 Real: Page Count Is Not the Total","左侧把第一页返回的 50 条当成了总数，实际有 106 条；总数只认服务端 total，不认本地数组长度。","The sidebar counted one page's 50 items as the total; the real total was 106. Totals come from the server, not the local array."),
 ("79","generated-is-not-approved","agent","garden","「已生成」不等于「已审批」","\"Generated\" Is Not \"Approved\"","已生成不等于已审批，可见不等于可编辑：内容从生成到发布要过四个彼此独立的区域，状态只能由规则推进，不能借用另一个状态的名义。","Generated is not approved, and visible is not editable: content passes through four separate zones on its way to publication, and a status may only advance by its own rule, never by borrowing another status's name."),
 ("80","rbac-mapping-drift-403","eng","log","菜单权限给了，接口还是 403","The Menu Granted Access. The API Still Said 403.","后台加了新路由，权限映射表没跟上：有权限的账号被 403 拦住，没挂权限中间件的支付接口却敞着；路由与映射表是两份事实来源，新增路由必须同步登记，未知接口默认拒绝。","New admin routes shipped while the permission map stood still: authorized accounts hit 403, while the payment endpoints had no RBAC at all. Routes and the permission map are two sources of truth; register new routes in both, and deny unknown paths by default."),
 ("81","four-ways-to-make-a-rule-stick","agent","garden","规则想常驻，有四种办法","Four Ways to Make a Rule Stick","常驻指令、Skill、记忆与定时是四种固化机制，各有边界：全局规则放指令文件，分步流程放 Skill，跨会话事实放记忆；放错位置的代价，是每次请求都付预算、同一条规则在多处漂移。","Standing instructions, Skills, memory, and schedules are four different ways to make a rule stick, each with its own boundary: global rules belong in instruction files, step-by-step flows in Skills, cross-session facts in memory; put one in the wrong place and every request pays the budget while the same rule drifts across copies."),
 ("82","protocol-frames-not-output","infra","log","协议帧写出去了，不等于输出开始了","Protocol Frames Are Not Output","上游说过载，网关却按普通失败返回：瞬时错误没认全，空结构事件又提前堵死了换号；切号的边界要按真实语义输出划，不按写没写过协议帧划。","Upstream said overloaded, yet the gateway returned a plain failure: transient errors weren't fully recognized, and empty structural events had already blocked the swap. Draw the failover line at real semantic output, not at bytes written."),
 ("83","update-available-not-downloadable","infra","log","显示有新版，不等于能下载到新版","Update Available Is Not Downloadable","设置显示有新版，下载却打不开：生产根本没部署更新清单，本机 Mock 又用假版本号撑起了提示；三层各自合理，合起来把故障藏了起来，验证要看清单、安装包、404 三条产物证据。","Settings showed a new version, but nothing could be downloaded: production never deployed the update manifest, while a local mock propped up the prompt with a fake version. Three reasonable layers hid the failure together; verify the manifest, the installer, and the 404."),
 ("84","migration-checksum-crlf","infra","log","SQL 一字未改，校验和却变了","The SQL Never Changed, but the Checksum Did","校验和校验的是字节不是语义：行尾一换，同一份迁移就成了“被篡改”的文件；修它只能逐文件逐哈希窄兼容，绝不能把校验关掉。","A checksum checks bytes, not meaning: a line-ending change turns the same migration into a 'tampered' file; fix it with a per-file, per-hash allowlist, never by switching the check off."),
 ("85","first-auto-cutover-rollback","infra","log","构建成功了，切流却失败了","The Build Succeeded. The Cutover Failed.","第二次自动构建直连验收全过，切流后公网版本检查却失败，40 毫秒内回切原槽才没断服务；切流的裁判是公网版本不是构建状态，回得来才是切得动的前提。","The second automated build passed every direct check, but the public version check after cutover failed; a rollback within about 40 milliseconds kept the service up. The cutover is judged by the public version, not the build status — being able to roll back is what makes cutting over safe."),
 ("86","slot-right-version-stale","infra","log","槽位对了，版本却滞后了","The Slot Was Right. The Version Was Stale.","网关回源与槽位记录都指向蓝槽，容器镜像却比分支头旧了几小时，部署目录里还有分支上没有的源码；槽位只管流量去哪，版本要对三处证据才算数。","The gateway backends and the slot record both pointed at the blue slot, yet the container image lagged the branch head by hours and the deployment directory held source the branch lacked. The slot only decides where traffic goes; the version takes three pieces of evidence to settle."),
 ("87","frontend-cutover-moves-api","infra","log","前端切过去了，API 也跟着换了","The Frontend Moved, and the API Moved With It","网关把页面、静态资源和 API 转发到同一个端口，前端切流会连带改变 API 版本；先把新前端接到活动 API 上再换槽，发布前后核对 API 版本与容器身份。","The gateway forwards pages, static assets, and the API to the same port, so cutting over the frontend also changes the API version; connect the new frontend to the live API first, then swap the slot, and verify the API version and container identity before and after."),
 ("88","process-alive-not-working","infra","log","进程还在跑，不等于还在干活","Still Running Is Not Still Working","两次构建卡在同一步、症状完全相同，根因却一个在校验文件直连、一个在子进程继承了代理；卡住先采样 CPU、文件增长与连接字节，再决定是等还是杀。","Two builds stalled at the same step with identical symptoms, but one was an uncached checksum fetch and the other a child process inheriting the proxy; sample CPU, file growth, and connection bytes before deciding to wait or kill."),
 ("89","low-label-returns","eng","log","修好了一个月，同一个标签又回来了","Fixed a Month Ago. The Same Label Came Back.","同一个构建故障一个月内复发，修复两次都成功，但给仓库根设标签的人至今没找到；没找到设置者，修复只是借来的时间。","The same build failure recurred within a month and the same fix worked both times, but whoever set the label on the repo root was never found; without the setter, a fix is only borrowed time."),
 ("90","catalog-is-not-capability","infra","log","目录说它会，不等于它真会","The Catalog Says It Can. That Proves Nothing.","模型能力目录由模板默认值、离线注册表、白名单与上游同步四处拼凑，任何一处缺口都会让目录失真；目录只能作参考，不能当作真实能力的证明。","A model capability catalog is stitched together from template defaults, an offline registry, whitelists, and upstream sync; a gap in any one of them distorts the catalog, so a catalog entry is a reference, never proof of real capability."),
 ("91","version-dialect-false-update","infra","log","已是最新版，更新提示却消不掉","Already on the Latest Version, Yet the Update Prompt Won't Go Away","清单里的版本号与客户端上报的版本号是两种口径，按语义化版本规则一比，已装最新版也永远判为“有新版”；比较之前，先统一口径。","The manifest's version and the client's reported version are two different dialects; under SemVer rules the comparison always finds an update, even on the latest build. Unify the dialect before comparing."),
 ("92","kb-volume-guardrails","eng","garden","知识库长大了，先给体量设红线","When the Knowledge Base Grows Up, Cap Its Size First","主日志一次归档八千多行旧记录，只留最近一个月；活跃页超过 40 KB 就拆分，检查只告警不阻塞；归档的合格标准是条数守恒，不是删了多少。","The main log shed more than 8,000 lines of old entries in one archiving pass and keeps only the latest month; any active page over 40 KB gets split, and the checker warns without blocking. An archive passes when the entry count is conserved, not when lines are deleted."),
 ("93","adaptive-thinking-400","infra","log","新模型不认旧参数名：一次上游 400 的复盘","The New Model Rejects the Old Parameter Name: An Upstream 400, Traced","新一代模型只接受自适应思考参数，网关的通用转换还在发旧参数名；参数转换要按目标模型查表，不能按请求照抄。","The new model generation accepts only adaptive thinking, but the gateway's generic conversion still sent the old parameter name; parameter conversion must be looked up per target model, never copied from the request."),
 ("94","slow-startup-measure-first","infra","log","慢，先量再猜","Slow? Measure First, Then Guess","同一台机器启动 15 秒到 95 秒都有，分段计时把慢定位在后端到监听的一段；插件、缓存、预热逐个排除，杀毒扫描相关但未证实因果，真正省下约 147 秒的是改安装载荷的搬运方式。","The same machine took anywhere from 15 to 95 seconds to start; segmented timing pinned the slowness to the backend-to-listener stretch. Plugins, cache, and prewarming were ruled out one by one, antivirus scanning correlated without proven causation, and the real saving of about 147 seconds came from changing how the install payload is moved."),
 ("95","edge-limit-below-app-limit","infra","log","请求没进应用就被拒了：一次 413 的分层复盘","Rejected Before Reaching the App: A 413, Traced Layer by Layer","54.45 MiB 的请求在边缘代理就被 413 拦下，应用层的 256 MiB 上限从未生效；根因是边缘配置漂移，而改了文件不等于生效了。","A 54.45 MiB request was stopped with a 413 at the edge proxy while the app's 256 MiB limit never applied; the cause was edge configuration drift, and editing a file is not applying it."),
 ("96","tool-upgraded-config-moved","infra","log","工具升了级，配置却还留在旧地方","The Tool Upgraded. The Config Stayed Behind.","包管理器升到 11 版后不再读旧位置的覆盖配置，冻结安装被锁文件拒绝；先问配置现在写在哪，而不是先怀疑锁文件坏了。","After the package manager upgraded to v11, it stopped reading overrides from their old location and frozen install was rejected by the lockfile; ask where the config lives now before suspecting a corrupt lockfile."),
 ("97","identity-three-checks","eng","log","系统认不出你，先核对身份的三要素","When the System Doesn't Recognize You, Check the Three Identity Facts","签发地址一换，旧台账就认不出主人了：身份由签发方、租户、员工三要素组成，排障先逐项核对。","A changed issuer broke recognition of an old ledger: identity is issuer, tenant, and employee — check all three before fixing anything."),
 ("98","same-version-two-binaries","eng","log","同一版本号，两个产物：先对提交号","Same Version, Two Binaries: Match the Commit First","双端共用一个版本标签，构建前先核对远端标签解析到的提交号与发布分支一致，产物里再留一份提交号备查；版本号相同不等于来源相同。","Two clients share one version tag: verify the remote tag resolves to the release-branch commit before building, and stamp the commit into each artifact — the same version number is not the same source."),
 ("99","recall-baseline-before-tuning","eng","garden","召回率先量再调：一次知识库评测基线","Measure Recall Before Tuning It: A Knowledge-Base Evaluation Baseline","19 道带标准证据的题首轮实测：Recall@1 为 55.3%，Recall@5 为 73.7%；标准证据定位到切片、等价来源合并成证据组、执行错误单列，先量出基线再谈调参。","A first run of 19 questions with standard evidence: Recall@1 at 55.3%, Recall@5 at 73.7%. Locate evidence in chunks, merge equivalent sources into groups, list execution errors apart — measure the baseline before tuning."),
 ("100","polling-should-not-reissue-tickets","eng","log","轮询别顺手换票：一次 429 的复盘","Polling Should Not Reissue Tickets: A 429, Traced","同步到第 4 篇返回 429，失败的不是写入是等待：轮询刷新授权快照的标志漏进了票据缓存，每轮轮询都重新换票，20 次/5 分钟的额度被等待吃掉；校验照旧、票据复用、并发合并、被拒才续签。","Sync hit a 429 on the fourth document — the write had not failed, the wait had: the flag refreshing the authorization snapshot leaked into the ticket cache, so every poll re-exchanged a ticket and waiting consumed the 20-per-5-minutes quota. Keep the checks, reuse the ticket, merge concurrent exchanges, renew only on rejection."),
 ("101","truncated-before-filtered","eng","log","先截断再筛选，翻到末页也看不见","Truncated Before Filtered: The Last Page Still Hides Documents","中间层最多扫描 1000 条才筛选、插件最多加载 500 条就建目录：总数只统计截断后的子集，证明不了完整，操作范围也跟着一起错。","The middle layer scanned at most 1,000 records before filtering and the plugin loaded at most 500 before building the folder tree: totals counted only the truncated subset, proving consistency, not completeness — and operation scope inherited the error."),
 ("102","one-question-one-session-owner","agent","garden","一个问题只该有一个会话主人","One Question, One Session Owner","插件内问答已经写出来了，还是决定不用：提问只做入口、会话归宿主、选库范围绑会话不绑全局，避免维护两套问答界面。","The in-plugin Q&A was already built, and still got dropped: the plugin keeps only the entry point, the host owns the session, and library scope binds to the session, not globally — no second Q&A interface to maintain."),
 ("103","one-file-three-sizes","eng","garden","同一个文件，三种大小","One File, Three Sizes","配额先定义口径再谈数字：原始字节能被源头复算，18 篇共 283,645 字节逐项对上、重跑不变，用量跟着归属走、权限跟着人走。","Define the metering basis before the number: raw bytes can be recomputed from the source — 18 documents, 283,645 bytes, matched item by item and unchanged on rerun; usage follows ownership, permissions follow the person."),
 ("104","two-client-ids-one-403","eng","log","两个都叫 client，403 就出在这里","Two Identifiers Called \"client\", One 403","单库管理 403 不是没权限，是网关委托代码与生产允许名单对不上：委托代码与换票标识都叫 client 却不是一回事，逐库复核与显式拒绝保留，未知显示 —、真空才显示 0。","The per-library 403 was not missing permission but a gateway delegation code that did not match the production allowlist: the delegation code and the token-exchange identifier are both called client yet are not the same thing — keep per-library rechecks and explicit denial, show — for unknown and 0 only for truly empty."),
 ("105","proactivity-inject-vs-speak","agent","garden","主动性先分清：更新上下文，不等于开口说话","Proactivity, Split in Two: Updating Context Is Not Speaking Up","主动性第一步不是加定时器，是拆开静默更新与主动开口：注入管知道、排队追加管说话、后台任务隔离会话只投结果；主动性与审计共用一套事件挂载点，先账本后开口。","Proactivity does not start with timers but with splitting silent updates from speaking up: injection is for knowing, queued follow-up is for speaking, background tasks return only results from isolated sessions; proactivity and audit share one set of event mount points — ledger first, speaking later."),
 ("106","news-is-a-stream-not-a-library","eng","garden","资讯是流，不是库","News Is a Stream, Not a Library","每日资讯不整批进知识库：资讯层按天存档、按流分发，只有提炼物晋级沉淀层，判断标准是三个月后还有人查吗；流负责到达，库负责留存。","Daily news does not enter the knowledge base wholesale: the news layer is archived by day and distributed as a stream, only distilled material is promoted, and the test is whether anyone will look it up in three months — streams deliver, libraries retain."),
 ("107","light-ontology-first","eng","garden","本体论先做轻的：你可能已经在做了","Light Ontology First: You May Already Be Doing It","本体论管含义不管存储：类型、结构化字段、标识注册表就是轻本体，名字撞车是它的标尺；跨库互通与关系问答成为真实需求前，不上重型框架和图存储。","Ontology governs meaning, not storage: types, structured fields, and an identifier registry are light ontology, and name collisions are its gauge — no heavy framework or graph storage until cross-library interconnection and relational questions become real needs."),
 ("108","add-everything-then-subtract","solo","log","功能全都加之后，先做减法","Add Everything, Then Subtract","AI 小镇一夜三期扩建、每次都选全都加，直到两次被说乱：加法是探针、验证想要什么，减法只分层不删功能、验证第一眼清不清爽，数值不平衡先留给账本观察。","An AI town expanded three times in one night, every menu answered with add them all, until messy was reported twice: addition is a probe for what you want, subtraction layers without deleting, and unbalanced numbers are left to the ledger first."),
 ("109","folder-permissions-by-action","eng","garden","看目录、建目录、挪文档，是三种权限","Listing, Creating, Moving: Three Different Folder Permissions","共享目录按动作分权限：列目录要读、新建改名要管理、批量移动要写；省略筛选查全库、空串只查根，空目录归控制面、文档路径归原生仓储，异步解析的旧对象保存不能覆盖刚发生的移动。","Shared folders split permissions by action: listing takes read, creating and renaming take manage, bulk moving takes write; an omitted filter searches the whole library while an empty string means root only, empty folders belong to the control plane and document paths to native storage, and an async parser saving a stale object must not overwrite a move that just happened."),
 ("110","uniform-rules-fake-people","solo","log","统一储蓄最省事，也最不像人","Uniform Saving Is the Easiest Rule, and the Least Human","取消小镇统一自动储蓄：存花按性格、心情、梦想和家底分化，系统只守不饿死底线；享乐型花费是节俭型四五倍、节俭型自愿存入是享乐型六倍以上，下限统一、路径分化。","Uniform auto-saving removed from the AI town: saving and spending now follow personality, mood, dreams, and means, with only a don't-starve floor kept — pleasure-seeking residents spend four to five times the frugal, who save over six times as much; uniform floor, differentiated paths."),
 ("111","filler-changes-costume","eng","garden","凑数会换马甲：简报的类别也要设上限","Filler Changes Costume: Cap the Categories, Not Just the Items","简报二次收紧：近七天 25 条里暴雷类占 7 条、直接资讯几乎没有；堵住罚单类，凑数换个类别顶上来。修法是类别上限、核心保底、允许明说本期没有，首期 4 条中直接资讯 2 条、罚单与暴雷类均为零。","A briefing tightened twice: 7 of 25 items in a week were blow-ups and almost none hit the core business — block bank fines and filler returns as another category. The fix is category caps, a core floor, and permission to say none; the first issue ran 4 items with 2 direct and zero fines or blow-ups."),
 ("112","file-order-changes-amount","eng","log","文件名换个顺序，金额就变了","Swap Two Filenames, and the Amount Changes","同目录两份重叠流水只交换文件名，流入汇总从 12,000 元变 14,000 元；同票号异金额的未税汇总也跟随先读值。先到先得冒充去重：重复、重叠、同键异值是三件事，验收要加换序测试，提示须跟到结论层。","Two overlapping statements in one folder, filenames swapped, moved the inflow total from 12,000 to 14,000 yuan; a same-invoice-number conflict also followed the first-read value. First-come was impersonating deduplication: duplicates, overlap, and same-key conflicts are three different things — add a permutation test, and carry notices to the conclusion layer."),
 ("113","read-only-locks-writes","agent","garden","「只读」锁的是写，不是读","Read-Only Locks Writes, Not Reads","审查本机 Agent 接入群聊的适配器：代码干净，但 read-only 只拒写不限制读、网络不在沙箱内，环境变量全量继承、桌面操作能绕文件沙箱。真正边界是三问：谁能 @、绑了什么目录和会话、能不能操作桌面，装好后用四句验收。","Reviewing an adapter that connects a local agent to group chat: the code is clean, but read-only refuses writes without restricting reads, the network sits outside the sandbox, environment variables are fully inherited, and desktop operation bypasses the file sandbox. The real boundary is three questions — who can @ it, what directory and session it binds, and whether it can operate the desktop — verified with four acceptance questions."),
 ("114","human-as-gateway","infra","garden","配额靠人盯，人就成了网关","When Quotas Depend on a Person Watching, That Person Becomes the Gateway","用量截图里一人一天约 10 亿 token、全池一周约 100 亿，工具调用与开发混用一 key 触发限流，异常全路由到名义维护者一人身上。规则进系统五条：key 拆分、硬上限、用量按人同步、429 告警发给用量的人、谁加配额谁解释用量。","Usage screenshots showed roughly a billion tokens a day for one person and ten billion a week for the pool, tool calls and development sharing one key into rate limits, every anomaly routed to the nominal maintainer. Five rules into the system: split keys, hard caps, per-person usage sync, 429 alerts to the consumer, whoever raises a quota explains it."),
 ("115","skill-script-to-rules","agent","garden","脚本能跑，不等于方法能传","A Script That Runs Is Not a Method That Transfers","信审同事用电子表格加自写财报 Skill 已能做大部分分析，但公式脚本导入工作台时只读了说明、未注册为工具，口径埋在代码里不可审、版本不可管、底稿不可复现。解法：口径抽成声明式规则、版本化分发、底稿钉版本、更新确认留痕，工作台只管底稿、证据、权限、串联；个人经验进提示层，正式判定进规则层。","A credit-review colleague already did most financial analysis with a spreadsheet plus her own skill, but on import into the workbench only the docs were read and the formula scripts never registered as tools; conventions buried in code are unreviewable, versions unmanageable, workpapers irreproducible. The fix: extract conventions into declarative rules, distribute by version, pin workpapers to versions, confirm updates with traces, and let the workbench own only workpapers, evidence, permissions, and orchestration; personal experience goes to the prompt layer, formal judgments to the rule layer."),
 ("116","same-name-is-a-clue","eng","garden","同名只是线索，不是身份","A Shared Name Is a Clue, Not an Identity","流水户名与工商版图按名字对上，只能提示值得看：归一只做空白与括号，摘要、简称不推断身份，待核关系不纳入，主体优先于企业优先于人员、每笔钱只计一次；未见本方流水不证明资料缺失，发票命中也不能直接核销。线索、候选、认定三层分开。","Matching statement account names against the ownership map only hints where to look: normalize whitespace and brackets only, never infer identity from memos or abbreviations, keep unverified relationships out, subject before company before person, each payment counted once; not seeing an account proves no missing documents, and an invoice hit never writes itself off. Clue, candidate, and determination stay in separate layers."),
 ("117","terminal-mount-not-takeover","agent","garden","能挂终端，不等于接管产品","Mounting a Terminal Is Not Taking Over the Product","编排工具能挂任意终端命令行，只证明能启动进程：桌面 Agent 无自有命令行入口时只能挂到底座裸内核，记忆画像、知识库选库、审批卡都带不过去，身份、审批、审计整层消失；默认免审批是工具替你做的产品决策。先补带身份审计的无界面入口，再谈编排。","An orchestration tool that mounts any terminal command line only proves it can start a process: with no command-line entrance of its own, a desktop agent exposes only the bare base kernel, leaving memory and profile, knowledge-base scope, and approval cards behind, and identity, approval, and audit vanish as a layer; default no-approval is a product decision made for you. Build a headless entrance carrying identity and audit first, then orchestrate."),
 ("118","coverage-or-verification","eng","garden","买的是覆盖，还是校验","Are You Buying Coverage, or Verification?","流水分析供应商把两件事捆在一张报价单里：覆盖是认识多少种银行格式，校验是读出的数字自不自洽。覆盖是库存，按实际分布估值，用不上的长尾不付租金；校验是恒等式：余额连续性、利息、统计三条自己做扎实，口径握在自己手里。伪造识别是供应商真护城河，写下复审触发条件，自研就是有边界的阶段性选择。","Statement-analysis vendors bundle two things into one quote: coverage is how many bank formats they recognize, verification is whether the numbers they read agree with each other. Coverage is inventory — value it by your actual distribution and do not pay rent on a long tail you never use; verification is identities — balance continuity, interest, and statistical checks built solid in-house, conventions in your own hands. Forgery detection is the vendor's real moat, so write down the review trigger and building becomes a bounded, staged choice."),
 ("119","agreement-is-not-adoption","agent","garden","同意方向，不等于采纳细节","Agreeing With the Direction Is Not Adopting the Details","个人库自动整理最容易把同意方向写成采纳细节：先分清一句话是提问、举例、假设、建议还是决定，助手自拟的分析与案例默认排除；是否保存与内容忠实是两道题，22 个场景触发全对，上一版仍漏掉未定事项、把举例写成事实。依据不足就跳过，宁可不记。","Auto-capture for a personal library most easily turns agreement with a direction into adoption of details: first classify a sentence as question, example, hypothesis, suggestion, or decision, and exclude the assistant own analysis and cases by default; whether to save and whether it is faithful are two questions: 22 scenarios triggered perfectly while the previous version still dropped an unresolved item and promoted an example into a fact. Insufficient grounds means skip; rather not record."),
 ("120","resume-is-not-rerun","eng","garden","续查不是重跑：恢复的是范围，不是记忆","Resuming Is Not Rerunning: Restore the Scope, Not the Memory","一批按次计费的企业信息查询因额度不足中断，恢复时不能让模型凭记忆接着查：待查清单按原会话、原勾选范围和额度不足回执重建，人核对后手动发送；已查项凭同源回执按对象、方法和分页游标跳过，无记录也算已付费结论；被取消轮次的回执只防重复调用、不自动入稿；原会话缺失时不许凭模型叙述推定进度。","A batch of pay-per-query company lookups interrupted by exhausted quota must not resume from the model memory: rebuild the pending list from the original session, original selection, and the insufficient-quota receipt, let a person verify and send it manually; skip finished items on same-source receipts matched by object, method, and pagination cursor, with no-records counting as a paid conclusion; receipts from a cancelled round only prevent duplicate calls and never auto-file; if the original session is gone, never infer progress from model narration."),
]

# 只有这里列出的 id 才会生成页面（发布门控）
LIVE = {"01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "45", "46", "47", "48", "49", "50", "51", "52", "53", "54", "55", "56", "57", "58", "59", "60", "61", "62", "63", "64", "65", "66", "67", "68", "69", "70", "71", "72", "73", "74", "75", "76", "77", "78", "79", "80", "81", "82", "83", "84", "85", "86", "87", "88", "89", "90", "91", "92", "93", "94", "95", "96", "97", "98", "99", "100", "101", "102", "103", "104", "105", "106", "107", "108", "109", "110", "111", "112", "113", "114", "115", "116", "117", "118", "119", "120"}
# 发布日期（首页"最新"排序用）
DATES = {"01": "2026-10-02", "02": "2026-10-02", "03": "2026-10-02", "04": "2026-10-02", "05": "2026-10-02", "06": "2026-10-02", "07": "2026-10-02", "08": "2026-10-02", "09": "2026-10-02", "10": "2026-10-02", "11": "2026-10-02", "12": "2026-10-02", "13": "2026-10-02", "14": "2026-10-02", "15": "2026-10-02", "16": "2026-10-02", "17": "2026-10-02", "18": "2026-10-02", "19": "2026-10-02", "20": "2026-10-02", "21": "2026-10-02", "22": "2026-10-02", "23": "2026-10-02", "24": "2026-10-02", "25": "2026-10-02", "26": "2026-10-02", "27": "2026-10-02", "28": "2026-10-02", "29": "2026-10-03", "30": "2026-10-04", "31": "2026-10-05", "32": "2026-10-06", "33": "2026-10-07", "34": "2026-10-08", "35": "2026-10-09", "36": "2026-10-10", "37": "2026-10-11", "38": "2026-10-12", "39": "2026-10-13", "40": "2026-10-14", "41": "2026-10-15", "42": "2026-10-16", "43": "2026-10-17", "44": "2026-10-18", "45": "2026-10-19", "46": "2026-10-20", "47": "2026-10-21", "48": "2026-10-22", "49": "2026-10-23", "50": "2026-10-24", "51": "2026-10-25", "52": "2026-10-26", "53": "2026-10-27", "54": "2026-10-28", "55": "2026-10-29", "56": "2026-10-30", "57": "2026-10-31", "58": "2026-11-01", "59": "2026-11-02", "60": "2026-11-03", "61": "2026-11-04", "62": "2026-11-05", "63": "2026-11-06", "64": "2026-11-07", "65": "2026-11-08", "66": "2026-11-09", "67": "2026-11-10", "68": "2026-11-11", "69": "2026-11-12", "70": "2026-11-13", "71": "2026-11-14", "72": "2026-11-15", "73": "2026-11-16", "74": "2026-11-17", "75": "2026-11-18", "76": "2026-11-19", "77": "2026-11-20", "78": "2026-11-21", "79": "2026-11-22", "80": "2026-11-23", "81": "2026-11-24", "82": "2026-11-25", "83": "2026-11-26", "84": "2026-11-27", "85": "2026-11-28", "86": "2026-11-29", "87": "2026-11-30", "88": "2026-12-01", "89": "2026-12-02", "90": "2026-12-03", "91": "2026-12-04", "92": "2026-12-05", "93": "2026-12-06", "94": "2026-12-07", "95": "2026-12-08", "96": "2026-12-09", "97": "2026-12-10", "98": "2026-12-11", "99": "2026-12-12", "100": "2026-12-13", "101": "2026-12-14", "102": "2026-12-15", "103": "2026-12-16", "104": "2026-12-17", "105": "2026-12-18", "106": "2026-12-19", "107": "2026-12-20", "108": "2026-12-21", "109": "2026-12-22", "110": "2026-12-23", "111": "2026-12-24", "112": "2026-12-25", "113": "2026-12-26", "114": "2026-12-27", "115": "2026-12-28", "116": "2026-12-29", "117": "2026-12-30", "118": "2026-12-31", "119": "2027-01-01", "120": "2027-01-02"}

# 首页精选（2026-11-08 用户拍板 10 篇；顺序即展示顺序；换精选只改这里）
FEATURED = ["113", "97", "95", "63", "105", "106", "99", "79", "92", "114"]

COLLECTIONS = {
 "infra": ("AI 基础设施", "AI Infrastructure"),
 "agent": ("Agent 与数字人", "Agents & Digital Humans"),
 "biz": ("多端业务", "Multi-platform"),
 "eng": ("工程工具", "Engineering"),
 "solo": ("个人建造", "Solo Builds"),
}
COLUMNS = {
 "build": ("建造复盘", "Build Notes"),
 "garden": ("知识花园", "Garden"),
 "log": ("实验日志", "Lab Log"),
}

def inline(s):
    s = html.escape(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s

def md_to_html(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1; continue
        if s.startswith("```"):
            lang = s[3:].strip()
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1  # 跳过结束围栏
            code = html.escape("\n".join(buf))
            cls = f' class="language-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{code}</code></pre>")
            continue
        if s.startswith("# "):
            i += 1; continue
        if s.startswith("## "):
            out.append(f"<h2>{inline(s[3:])}</h2>"); i += 1; continue
        if s == "---":
            out.append("<hr>"); i += 1; continue
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip()); i += 1
            if "wiki/" in " ".join(buf) or "状态" in " ".join(buf):
                continue
            out.append("<blockquote>" + "<br>".join(inline(b) for b in buf) + "</blockquote>")
            continue
        if s.startswith("- "):
            buf = []
            while i < n and lines[i].strip().startswith("- "):
                buf.append(lines[i].strip()[2:]); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ul>")
            continue
        if re.match(r"^\d+[.)]\s", s):
            buf = []
            while i < n and re.match(r"^\d+[.)]\s", lines[i].strip()):
                buf.append(re.sub(r"^\d+[.)]\s", "", lines[i].strip())); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ol>")
            continue
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            body = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in body[0]) + "</tr></thead><tbody>"
            for r in body[1:]:
                t += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
            out.append(t + "</tbody></table>")
            continue
        buf = [s]; i += 1
        while i < n and lines[i].strip() and not lines[i].strip().startswith(("#", ">", "-", "|", "---")) and not re.match(r"^\d+[.)]\s", lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        out.append("<p>" + " ".join(inline(b) for b in buf) + "</p>")
    return "\n".join(out)

def site_css():
    # 统一样式唯一来源: assets/site.css（首页与 writing 页共用）
    return open(f"{ROOT}/assets/site.css", encoding="utf-8").read()

PAGE_TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_zh} — rotor</title>
<meta name="description" content="{desc_zh}">
<link rel="canonical" href="{canon}">
<script type="application/ld+json">{jsonld}</script>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="cursor-dot" id="cdot"></div>
<div class="cursor-trail" id="ctrail1"></div>
<div class="cursor-trail" id="ctrail2"></div>
<div class="cursor-trail" id="ctrail3"></div>
<div class="cursor-ring" id="cring"></div>
<nav class="art-nav">
  <a class="logo" href="/">rotor<sup>®</sup></a>
  <div class="mid">
    <a class="lnk" href="/#writing" data-i18n="back">← 写作</a>
    <div class="lang"><button id="btn-zh" class="on">中文</button><button id="btn-en">EN</button></div>
  </div>
</nav>
<article class="art-wrap">
  <div class="reader-top" id="reader-meta"><span class="col-tag">{col_zh}</span><span class="col-tag">{column_zh}</span></div>
  <div class="reader-body" id="reader-body"><h1>{title_zh_esc}</h1>{body_zh}</div>
  <div class="prev-next" id="prev-next"></div>
</article>
<div class="art-foot"><span>© 2026 rotor®</span><span><a href="https://github.com/xiaojiang19960811/rotor-site" target="_blank" rel="noopener" style="color:var(--muted)">GitHub 开源</a></span><span id="busuanzi_container_site_pv" style="display:none">PV&nbsp;<span id="busuanzi_value_site_pv"></span></span><span id="busuanzi_container_site_uv" style="display:none">UV&nbsp;<span id="busuanzi_value_site_uv"></span></span><span data-i18n="license">CC BY-NC-ND · 转载请注明出处</span></div>
<script>
const LANG0 = localStorage.getItem('rotor-lang') || 'zh';
let LANG = LANG0;
const DATA = {data_json};
const STR = {{
  zh: {{back:"← 写作", license:"CC BY-NC-ND · 转载请注明出处", prev:"← 上一篇", next:"下一篇 →", col:"{col_zh}", column:"{column_zh}", soon:"即将发布 · 敬请期待"}},
  en: {{back:"← Writing", license:"CC BY-NC-ND · attribution required", prev:"← Prev", next:"Next →", col:"{col_en}", column:"{column_en}", soon:"Coming soon"}}
}};
function esc(s){{ const d=document.createElement('div'); d.textContent=s; return d.innerHTML; }}
let firstRender = true; /* 首屏中文由服务端直出,首次中文渲染时跳过正文注入 */
function render(){{
  const t = STR[LANG], a = DATA;
  document.documentElement.lang = LANG==='zh' ? 'zh-CN' : 'en';
  document.getElementById('btn-zh').classList.toggle('on', LANG==='zh');
  document.getElementById('btn-en').classList.toggle('on', LANG==='en');
  document.querySelectorAll('[data-i18n]').forEach(el=>{{
    const k = el.getAttribute('data-i18n'); if(t[k]!==undefined) el.innerHTML = t[k];
  }});
  document.title = esc(a.t[LANG]) + ' — rotor';
  if(!firstRender || LANG!=='zh'){{
    document.getElementById('reader-meta').innerHTML =
      '<span class="col-tag">'+esc(t.col)+'</span><span class="col-tag">'+esc(t.column)+'</span>';
    document.getElementById('reader-body').innerHTML =
      '<h1>'+esc(a.t[LANG])+'</h1>' + a.body[LANG];
  }}
  firstRender = false;
  const pn = document.getElementById('prev-next');
  let h = '';
  if(a.prev) h += '<a href="'+a.prev.url+'"><span>'+t.prev+'</span>'+esc(a.prev.t[LANG])+'</a>';
  if(a.next) h += '<a class="nx" href="'+a.next.url+'"><span>'+t.next+'</span>'+esc(a.next.t[LANG])+'</a>';
  pn.innerHTML = h;
  pn.style.display = h ? 'flex' : 'none';
}}
document.getElementById('btn-zh').onclick = ()=>{{ LANG='zh'; localStorage.setItem('rotor-lang','zh'); render(); }};
document.getElementById('btn-en').onclick = ()=>{{ LANG='en'; localStorage.setItem('rotor-lang','en'); render(); }};
render();
</script>
<script src="/assets/cursor.js" defer></script>
<script async src="//busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js"></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "6190442ea18c4decaf7f82dde003bc6b"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""

LIST_TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Writing — rotor</title>
<meta name="description" content="{desc_zh}">
<link rel="canonical" href="https://www.rotor1996.top/writing/">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="cursor-dot" id="cdot"></div>
<div class="cursor-trail" id="ctrail1"></div>
<div class="cursor-trail" id="ctrail2"></div>
<div class="cursor-trail" id="ctrail3"></div>
<div class="cursor-ring" id="cring"></div>
<nav class="art-nav">
  <a class="logo" href="/">rotor<sup>&reg;</sup></a>
  <div class="mid">
    <a class="lnk" href="/" data-i18n="back">&larr; rotor</a>
    <div class="lang"><button id="btn-zh" class="on">中文</button><button id="btn-en">EN</button></div>
  </div>
</nav>
<header class="list-head">
  <h1>Wr<span class="stroke">i</span>ting</h1>
  <p data-i18n="sub">{sub_zh}</p>
  <div class="filters" id="filters"></div>
</header>
<main class="list-wrap"><div id="col-list">{list_ssr}</div></main>
<div class="list-foot"><span>&copy; 2026 rotor&reg;</span><span><a href="https://github.com/xiaojiang19960811/rotor-site" target="_blank" rel="noopener" style="color:var(--muted)">GitHub 开源</a></span><span id="busuanzi_container_site_pv" style="display:none">PV&nbsp;<span id="busuanzi_value_site_pv"></span></span><span id="busuanzi_container_site_uv" style="display:none">UV&nbsp;<span id="busuanzi_value_site_uv"></span></span><span data-i18n="license">CC BY-NC-ND &middot; 转载请注明出处</span></div>
<script>
let LANG = localStorage.getItem('rotor-lang') || 'zh';
const ARTICLES = {articles_json};
const COLS = {cols_json};
const STR = {{
  zh: {{back:"&larr; rotor", sub:"{sub_zh}", license:"CC BY-NC-ND · 转载请注明出处", all:"全部", soon:"即将发布", read:"阅读 &rarr;"}},
  en: {{back:"&larr; rotor", sub:"{sub_en}", license:"CC BY-NC-ND · attribution required", all:"All", soon:"Coming soon", read:"Read &rarr;"}}
}};
let columnFilter = '';
function esc(s){{ const d=document.createElement('div'); d.textContent=s; return d.innerHTML; }}
function render(){{
  const t = STR[LANG];
  document.documentElement.lang = LANG==='zh' ? 'zh-CN' : 'en';
  document.getElementById('btn-zh').classList.toggle('on', LANG==='zh');
  document.getElementById('btn-en').classList.toggle('on', LANG==='en');
  document.querySelectorAll('[data-i18n]').forEach(el=>{{
    const k = el.getAttribute('data-i18n'); if(t[k]!==undefined) el.innerHTML = t[k];
  }});
  const columns = [{{k:'', n:t.all}}, {{k:'build', n: LANG==='zh'?'建造复盘':'Build Notes'}}, {{k:'garden', n: LANG==='zh'?'知识花园':'Garden'}}, {{k:'log', n: LANG==='zh'?'实验日志':'Lab Log'}}];
  document.getElementById('filters').innerHTML = columns.map(c=>
    '<button class="f-chip'+(columnFilter===c.k?' on':'')+'" data-col="'+c.k+'">'+esc(c.n)+'</button>').join('');
  document.querySelectorAll('.f-chip').forEach(b=> b.onclick = ()=>{{ columnFilter = b.dataset.col; render(); }});
  const host = document.getElementById('col-list');
  host.innerHTML = '';
  COLS.forEach(c=>{{
    let arts = ARTICLES.filter(a=>a.col===c.key && (!columnFilter || a.column===columnFilter));
    if(!arts.length) return;
    const block = document.createElement('div');
    block.className = 'col-block';
    block.id = 'col-' + c.key;
    block.innerHTML = '<div class="col-head"><h3>'+esc(c.name[LANG])+
      '<span class="cnt">'+arts.length+'P</span></h3><p>'+esc(c.desc[LANG])+'</p></div>';
    arts.forEach(a=>{{
      const row = document.createElement('div');
      row.className = 'art-row' + (a.live ? '' : ' locked');
      const CN = {{build:"建造复盘",garden:"知识花园",log:"实验日志"}};
      const ENL = {{build:"Build Notes",garden:"Garden",log:"Lab Log"}};
      row.innerHTML =
        '<span class="art-num">'+a.id+'</span>'+
        '<div class="art-main"><div class="art-title">'+esc(a.t[LANG])+'</div>'+
        '<div class="art-desc">'+esc(a.d[LANG])+'</div></div>'+
        '<div class="art-meta"><span class="col-tag">'+esc((LANG==='zh'?CN:ENL)[a.column]||a.column)+'</span>'+
        (a.live && a.url ? '<span class="art-arrow">&rarr;</span>' : '<span class="soon">'+esc(t.soon)+'</span>')+'</div>';
      if(a.live && a.url) row.onclick = ()=>{{ location.href = a.url; }};
      block.appendChild(row);
    }});
    host.appendChild(block);
  }});
  const h = location.hash;
  if(h && h.startsWith('#col-')){{
    const el = document.querySelector(h);
    if(el) setTimeout(()=>el.scrollIntoView({{block:'start'}}), 80);
  }}
}}
document.getElementById('btn-zh').onclick = ()=>{{ LANG='zh'; localStorage.setItem('rotor-lang','zh'); render(); }};
document.getElementById('btn-en').onclick = ()=>{{ LANG='en'; localStorage.setItem('rotor-lang','en'); render(); }};
render();
</script>
<script src="/assets/cursor.js" defer></script>
<script async src="//busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js"></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "6190442ea18c4decaf7f82dde003bc6b"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


COL_ZH = {"build": "建造复盘", "garden": "知识花园", "log": "实验日志"}

def ssr_list_html(arts):
    """列表页首屏直出(中文默认):爬虫无需执行 JS 即可看到全部文章链接。"""
    cols = [
        ("infra", "AI 基础设施", "网关 · 观测 · 计费 · 发布"),
        ("agent", "Agent 与数字人", "记忆 · 人格 · 执行边界"),
        ("biz", "多端业务", "资讯 · H5 · 组织代码"),
        ("eng", "工程工具", "验证 · 规范 · 决策记录"),
        ("solo", "个人建造", "独立项目的复盘"),
    ]
    out = []
    for key, name, desc in cols:
        lst = [a for a in arts if a["col"] == key]
        if not lst:
            continue
        out.append(
            f'<div class="col-block" id="col-{key}">'
            f'<div class="col-head"><h3>{html.escape(name)}'
            f'<span class="cnt">{len(lst)}P</span></h3>'
            f'<p>{html.escape(desc)}</p></div>'
        )
        for a in lst:
            inner = (
                f'<span class="art-num">{a["id"]}</span>'
                f'<div class="art-main"><div class="art-title">{html.escape(a["t"]["zh"])}</div>'
                f'<div class="art-desc">{html.escape(a["d"]["zh"])}</div></div>'
                f'<div class="art-meta"><span class="col-tag">{COL_ZH[a["column"]]}</span>'
                + ('<span class="art-arrow">&rarr;</span>' if a["live"] else '<span class="soon">即将发布</span>')
                + '</div>'
            )
            if a["live"] and a.get("url"):
                out.append(f'<a class="art-row" href="{a["url"]}">{inner}</a>')
            else:
                out.append(f'<div class="art-row locked">{inner}</div>')
        out.append('</div>')
    return "".join(out)

def main():
    arts = []
    for aid, slug, col, column, tcn, ten, dcn, den in ARTS:
        live = aid in LIVE
        entry = {"id": aid, "slug": slug, "col": col, "column": column,
                 "t": {"zh": tcn, "en": ten}, "d": {"zh": dcn, "en": den},
                 "live": live}
        if live:
            entry["url"] = f"/writing/{aid}-{slug}"
            zh_p = f"{DRAFTS}/{aid}-{slug}.md"
            en_p = f"{DRAFTS}/{aid}-{slug}.en.md"
            assert os.path.exists(zh_p), f"missing {zh_p}"
            assert os.path.exists(en_p), f"missing {en_p}"
            entry["body"] = {"zh": md_to_html(zh_p), "en": md_to_html(en_p)}
        arts.append(entry)

    # 上一篇/下一篇：同合集内已发布的相邻文章
    live_by_col = {}
    for a in arts:
        if a["live"]:
            live_by_col.setdefault(a["col"], []).append(a)
    for col, lst in live_by_col.items():
        lst.sort(key=lambda x: x["id"])
        for i, a in enumerate(lst):
            if i > 0:
                p = lst[i-1]
                a["prev"] = {"url": p["url"], "t": p["t"]}
            if i < len(lst) - 1:
                nx = lst[i+1]
                a["next"] = {"url": nx["url"], "t": nx["t"]}

    # 1) articles.js（给首页用，含"即将发布"标记，不含正文；首页"最新"自行按 live 过滤）
    for a in arts:
        if a["live"]:
            a["date"] = DATES.get(a["id"], "")
    slim = [{k: v for k, v in a.items() if k != "body"} for a in arts]
    open("/tmp/articles.js", "w", encoding="utf-8").write(
        "const ARTICLES = " + json.dumps(slim, ensure_ascii=False) + ";")
    print("articles.js:", len(slim), "articles")

    # 1b) articles-home.js（只给首页用：最新 3 篇 + 待发布 + 精选 + 计数；首页不再内联全量 65 篇）
    live_sorted = sorted([a for a in slim if a["live"]],
                         key=lambda x: x.get("date", ""), reverse=True)
    home_arts = live_sorted[:3] + [a for a in slim if not a["live"]]
    home_featured = [a for aid in FEATURED for a in slim
                     if a["id"] == aid and a["live"]]
    assert len(home_featured) == len(FEATURED), "FEATURED 有未发布或不存在的 id"
    col_counts = {}
    for a in slim:
        col_counts[a["col"]] = col_counts.get(a["col"], 0) + 1
    home_js = ("const ARTICLES = " + json.dumps(home_arts, ensure_ascii=False) + ";\n"
               "const COL_COUNTS = " + json.dumps(col_counts, ensure_ascii=False) + ";\n"
               "const ARTICLES_TOTAL = " + str(len(slim)) + ";\n"
               "const FEATURED = " + json.dumps(home_featured, ensure_ascii=False) + ";")
    open("/tmp/articles-home.js", "w", encoding="utf-8").write(home_js)
    print("articles-home.js:", len(home_arts), "articles +",
          len(home_featured), "featured")

    # 2) 文章二级页面（已发布 + 已写稿未发布的都生成）
    site_css()  # 校验 assets/site.css 可读（样式已外链，不再内联）
    for a in arts:
        if not a["live"]:
            continue
        col_zh, col_en = COLLECTIONS[a["col"]]
        column_zh, column_en = COLUMNS[a["column"]]
        payload = {"t": a["t"], "body": a["body"]}
        for k in ("prev", "next"):
            if k in a:
                payload[k] = a[k]
        page = PAGE_TMPL.format(
            title_zh=a["t"]["zh"], desc_zh=a["d"]["zh"],
            data_json=json.dumps(payload, ensure_ascii=False),
            col_zh=col_zh, col_en=col_en, column_zh=column_zh, column_en=column_en,
            title_zh_esc=html.escape(a["t"]["zh"]), body_zh=a["body"]["zh"],
            canon=f"https://www.rotor1996.top/writing/{a['id']}-{a['slug']}",
            jsonld=json.dumps({
                "@context": "https://schema.org", "@type": "Article",
                "headline": a["t"]["zh"], "description": a["d"]["zh"],
                "inLanguage": "zh-CN",
                "author": {"@type": "Person", "name": "rotor"},
                "datePublished": DATES.get(a["id"], ""),
                "mainEntityOfPage": f"https://www.rotor1996.top/writing/{a['id']}-{a['slug']}",
            }, ensure_ascii=False))
        assert "</script" not in a["body"]["zh"] and "</script" not in a["body"]["en"]
        fn = f"{OUTDIR}/{a['id']}-{a['slug']}.html"
        open(fn, "w", encoding="utf-8").write(page)
        print("page:", fn, len(page), "bytes")

    # 3) 列表页 /writing/
    cols_json = json.dumps([
        {"key": k, "name": {"zh": v[0], "en": v[1]},
         "desc": {"zh": d[0], "en": d[1]}}
        for k, v, d in [
            ("infra", COLLECTIONS["infra"], ("网关 · 观测 · 计费 · 发布", "Gateway · observability · billing · releases")),
            ("agent", COLLECTIONS["agent"], ("记忆 · 人格 · 执行边界", "Memory · persona · execution boundaries")),
            ("biz", COLLECTIONS["biz"], ("资讯 · H5 · 组织代码", "Newsletters · H5 · code organization")),
            ("eng", COLLECTIONS["eng"], ("验证 · 规范 · 决策记录", "Verification · conventions · ADRs")),
            ("solo", COLLECTIONS["solo"], ("独立项目的复盘", "Indie project retrospectives")),
        ]], ensure_ascii=False)
    list_ssr = ssr_list_html(arts)
    list_page = LIST_TMPL.format(
        desc_zh="rotor 的写作存档：建造复盘、知识花园、实验日志。",
        sub_zh="从知识库里长出来的文章：只写有来源的东西，不编故事。",
        sub_en="Articles grown from the knowledge base: sourced claims only, no fiction.",
        articles_json=json.dumps(slim, ensure_ascii=False),
        cols_json=cols_json, list_ssr=list_ssr)
    open(f"{OUTDIR}/index.html", "w", encoding="utf-8").write(list_page)
    print("list page:", f"{OUTDIR}/index.html", len(list_page), "bytes")

    # 4) sitemap.xml（中文默认,lastmod 取发布日期）
    base = "https://www.rotor1996.top"
    sm_urls = [("", max(DATES.values())), ("writing/", max(DATES.values()))]
    for a in arts:
        if a["live"]:
            sm_urls.append((f"writing/{a['id']}-{a['slug']}", DATES.get(a["id"], "")))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, lastmod in sm_urls:
        sm.append(f"<url><loc>{base}/{path}</loc><lastmod>{lastmod}</lastmod></url>")
    sm.append("</urlset>")
    open(f"{ROOT}/sitemap.xml", "w", encoding="utf-8").write("\n".join(sm))
    print("sitemap:", f"{ROOT}/sitemap.xml", len(sm_urls), "urls")

    # 5) rss.xml（订阅入口；只收已发布，按日期倒序）
    rss_items = []
    for a in sorted([x for x in arts if x["live"]],
                    key=lambda x: DATES.get(x["id"], ""), reverse=True):
        dt = datetime.strptime(DATES.get(a["id"], "2026-10-02"), "%Y-%m-%d")
        pub = formatdate(dt.replace(tzinfo=timezone.utc).timestamp(), usegmt=True)
        link = f"{base}/writing/{a['id']}-{a['slug']}"
        rss_items.append(
            "  <item>\n"
            f"    <title>{html.escape(a['t']['zh'])}</title>\n"
            f"    <link>{link}</link>\n"
            f"    <guid>{link}</guid>\n"
            f"    <pubDate>{pub}</pubDate>\n"
            f"    <description>{html.escape(a['d']['zh'])}</description>\n"
            "  </item>")
    rss = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0">',
           '<channel>',
           '  <title>rotor</title>',
           f'  <link>{base}/</link>',
           '  <description>rotor 的写作存档：建造复盘、知识花园、实验日志。</description>',
           '  <language>zh-CN</language>'] + rss_items + [
           '</channel>', '</rss>']
    open(f"{ROOT}/rss.xml", "w", encoding="utf-8").write("\n".join(rss))
    print("rss:", f"{ROOT}/rss.xml", len(rss_items), "items")

if __name__ == "__main__":
    main()
