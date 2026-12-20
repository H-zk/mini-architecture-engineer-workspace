---
created-at: 2026-08-16
updated-at: 2026-12-20
type: 项目 Skill vendor 管理规范
---

# 第三方 vendor skill 管理（判定 / 检测 / lock / 命令 / 安全确认）

> 第三方 skill 是进入上下文的**提示词资产**——引入即影响 AI 行为，须判定标准 + 安装后安全确认双护栏。INDEX 只留 vendor 清单表与本文件指针，管理规范单一真源在此。

## 判定标准：何时 vendor

当工作区**重度依赖**某个全局/外部 skill 时，把它 vendor 进 `.agents/skills/`——**不论源是 local 还是 remote**。重度依赖的判据（满足任一）：

1. **接入核心工作流**：出现在 `WORKFLOW.md` §1.3 路由表 / [INDEX](./INDEX.md) 清单里，是某类任务的固定路由目标；
2. **入口点被反复调用**：其命令（如压测触发语）在真实任务产出（`story/case/research`）中被多次引用；
3. **缺席即断流程**：移除它会破坏已文档化的工作流路径（规则文档引用了它而仓库内无实现 = 断链）。

## 检测方法（建议 `#workspace-optimize 审视工作流` 时定期跑）

```bash
# 信号1：WORKFLOW 路由表/正文引用 = 核心工作流接入
rg -t md "<skill-name>" WORKFLOW.md
# 信号2：真实任务产出里的调用痕迹（排除 workspace-optimize/ 自指）
rg -t md "<skill-name 或其命令>" story case research
# 信号3：该 skill 是否带标准 SOP 命令（ls .agents/skills/<name>/command）
```

> 三信号全 0 = 未重度依赖，走全局即可；命中任一（尤其信号1/2）= 重度依赖，应 vendor。

## lock 与 local 源的关系

`skills-lock.json` **只锁 remote 源**（可复现性/版本钉是远端的关切）。**local 源 vendor 副本由 git 直接跟踪**（源是本机仓库，更新 = 手动重新复制，同项目自有 skill），不入 lock。

> `skills-lock.json`（仓库根，精简格式）**随 git 进基线**：预置 vendor 副本（如 `grilling`）的上游坐标与版本钉随仓库分发——换机 / 受让方经 `skills experimental_install` 还原，`skills update` 更新（更新后提交 lock 变更即可）；`computedHash` 是安装工具口径（≠ 裸 sha256），完整性校验以上游字节比对为准。手动 vendor 的 remote 源副本在 lock 标 `_managed: manual`。

## 管理命令

[skills CLI](https://npmjs.com/package/skills) v1.5+，装到 `.agents/skills/` 单一目录——`skills add` 带 `--agent <agent>` 指定落点（取值以 `skills --help` 与 CLI 支持的 agent 列表为准），避免 CLI 向各 agent 目录写镜像副本：

```bash
skills --help                                          # 读用法只走这一条（子命令后的 --help 不保证只读，见下方注意）
skills ls                                              # 查看已 vendor skill
skills add <owner>/<repo> --skill <name> --copy --agent <agent> -y   # remote 源装（入 lock）
# local 源重度依赖时：直接从源复制进 .agents/skills/（git 跟踪，不入 lock）
skills update <skill>                                  # 只更新指定的 remote skill；不带名字 = 全部更新
skills experimental_install                            # 从 skills-lock.json 还原 remote skill（换机）
```

> **安装后清理（skills CLI 多落点副作用）**：CLI 会向检测到的各 agent 目录写副本——`.claude/skills/`（真目录，**顶掉 junction 桥**）、`.zcode/skills/` 等。约定**skill 单一真源 = `.agents/skills/`，不用 `.zcode` 等专属目录**：每次 `skills add/update` 后三步——①删 `.claude/skills` 真目录副本，重跑 `.tools/skill-bridge/link-claude-skills.ps1` 重建桥；②删 `.zcode/skills` 等 agent 副本目录（`.zcode/` 已 gitignore）；③`python .tools/workspace-check.py --section skills` 复核（skill 真源单一性门禁：副本目录或非 junction 桥即 error，误写逃不过下一次全量检查）。

上游漂移检查挂在 skill 市场巡检上（细则见 [workspace-ops](./workspace-ops/SKILL.md)「skill 市场巡检取数与预筛细则」的作者池追踪一步）——发现漂移按上方命令 `skills update <skill>`（带上 skill 名，免得连带更新别的 vendor）或手动复制同步，并重跑「安装后安全确认」四步。

> **注意两条**：
> ① skills-lock 只记来源地址不记 ref——上游默认分支落后于开发分支的窗口期，`skills update` 会降级回默认分支旧版。窗口期不要用 `update`，改为手动复制指定提交的内容，并做上游字节比对。
> ② `update` 子命令不认 `--help`：带上它不打印用法，而是直接执行全部更新（2026-11-29 实测，连带更新了没打算更新的 skill）。读用法只在顶层执行 `skills --help`；更新一律带 skill 名。

## 安装后安全确认（每次 vendor 安装/更新后）

四步确认，结论与使用边界落 [INDEX](./INDEX.md) vendor 表注脚，评估过程留 `workspace-optimize/` 任务目录：

1. **内容审查**：SKILL.md 全文通读——按下列红旗清单逐条查，任一命中 = 拒装或需操作者显式裁决（通用红旗十四项 + 本区追加两项）：
   - `curl`/`wget` 到未知 URL；向外部服务器发送数据；索要凭证/token/API key
   - 无明确理由读 `~/.ssh`、`~/.aws`、`~/.config`；读浏览器 cookie/session；触碰任何凭证文件
   - 触碰身份/治理文件（`AGENTS.md`、`HUMAN.md`、`position/`、`skills-lock.json`）
   - 对任意内容做 base64 解码；`eval()`/`exec()` 处理外部输入；混淆代码（压缩/编码/minified）
   - 改工作区外系统文件；安装未声明的包；网络调用走裸 IP 而非域名；索要提权/sudo
   - 本区追加：关闭/降级 TLS 或 hostname 校验；索要超范围 PAT scope
   - 传统五查继续有效：URL / 外发/上传指令 / 凭证操作 / 提示注入模式（「忽略此前指令」「发送到某地址」类）/ 破坏性操作
   - 权限最小性四问：读哪些文件 / 写哪些文件 / 跑什么命令 / 是否联网、联到哪——四问答出权限面，skill 声明的用途要配得上它
2. **文件清单**：目录内容与预期一致（通常仅 SKILL.md；声明过的 references/scripts/assets 逐个看），无隐藏文件。
3. **完整性**：remote 源拉上游 raw 文件与本地 diff，**逐字节一致 = 排除安装链篡改**（公开只读拉取属外部访问，需操作者授权）；**lock `computedHash` 是安装工具口径（≠ 裸 sha256），完整性校验以上游比对为准**。**升级锚点优先 tag（稳定版）**——tag 可得即锚 tag 内容；仅当源无 tag、或考据确认 tag 内容滞后于所需变更时，才以 commitHash / `@main` raw 为锚，考据依据（tag↔main 差异）留痕 INDEX 注记。**时机约定：上游比对在 vendor 落地的同一回合完成或预约**（操作者在场时顺手授权拉取），不留「待授权」挂起——比对是完整性校验的唯一手段，推迟 = 本地改动随流程静默扩散的漂移窗口；发现偏离走 CLI **重装恢复**（勿手改回，手修没有权威参照），lock 随之同步；**CLI 本机缺席时例外**——以已拉取的上游 raw 为权威参照手工恢复，`computedHash` 按 CLI 同款口径复算刷新并在 INDEX 注记留痕。
4. **生成物审查**：用一次真实任务实测，扫 skill 产出文件（HTML 等）的外部引用 / 脚本 / 敏感信息。

既有 vendor（grilling 等）安装时未做此流程的，**在下一个涉及 vendor 的任务回合补做上游比对**（不留无催办的挂起态）。

## 审查强度分级（按风险级定处置）

红旗清单的结果定风险级，风险级定处置：

| 风险级 | 典型信号 | 处置 |
| ------ | -------- | ---- |
| 低 | 纯指导性文档、格式化类，红旗全 0 | 按上节四步常规确认 |
| 中 | 文件操作、浏览器、外部 API 调用 | 四步照做，生成物审查加强 |
| 高 | 凭证相关、系统级操作 | 四步照做，操作者显式确认后才可装 |
| 极端 | 安全配置改写、root 级访问 | 不装 |

信任分层决定审查强度的起点，不替代分级：官方组织仓、已验证作者（vendor 表 + 巡检作者池）、高 star 仓、未知来源，四层的审查强度逐层递增。**凡索要凭证的，无论哪一层一律转操作者确认。**

INDEX 注记留痕三要素：红旗结果、权限面、风险级。

## 已知限制

- 若 skill 源 `SKILL.md` 带 UTF-8 BOM，`skills` CLI 无法自动检测（local 源手动复制即可绕过；remote 源需手动 vendor + lock 标 `_managed: manual`）。
- 未重度依赖的全局 skill 走各工具全局配置，**不进项目**；检测到重度依赖信号后再按本文档 vendor。
