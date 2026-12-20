---
name: workspace-ops
description: 工作区迭代优化（#workspace-optimize / #工作区优化）任务总入口与生命周期单一真源：定期维护菜单与两步交互、按内容路由到对应 skill（审视工作流 / 阶段回顾 / 学习外部工作区 / 知识库加固 / 维护仓库 / skill 市场巡检）、能力域与知识根扩展治理（准入判据 + 接入五步 + 拔插配套）、两态状态机与 reopen 协议、产物约定。立项后先读本 skill 再路由；业务工作不走本标签。
updated-at: 2026-12-20
triggers:
  - "#workspace-optimize"
  - "#工作区优化"
  - 工作区迭代优化
states: [进行中, 已完成]
---

# workspace-ops

> 本文是 `#workspace-optimize`（工作区迭代优化）任务的**总入口 skill**：承载本标签执行约定（维护菜单、两步交互、路由表、产物约定）与 Lifecycle（状态机 + reopen 协议），是单一真源；WORKFLOW §1.3 只保留路由句。
> 术语：**工作区 ⊃ 工作流**——本标签是**工作区自身迭代优化总入口**（核心子域 = 工作流层：标签状态、执行流 skill、门禁；运营子域 = 维护类、知识库类、对比类、回顾类工作）。

## When（何时触发）

- 消息开头标签 `#workspace-optimize` / `#工作区优化` **立项后**，按内容路由到对应 skill 执行（见路由表）。
- 单字词启动器 `workspace-optimize` / `工作区优化`（消息仅为该词，无 `#`、无后续内容）→ 弹维护菜单（**不立项**），见下方「维护菜单与两步交互」。
- **边界**：业务工作（你们产品的功能 / 线上问题）一律走 `#feat`/`#case`/`#research`，不进本标签。

## Lifecycle（状态机 + reopen 协议）

- **状态集**：`{进行中, 已完成}` 两态（frontmatter `states:` 即机器校验登记处，`workspace-check.py` 从该处读取）。
- **路径**：`进行中 → 已完成`（收尾）；等裁决 = `next` 承载、等外部 = `blocker` 承载（无「阻塞」态，机制见 [WORKFLOW §2.6](../../../WORKFLOW.md) 状态机不变量）。
- **reopen 回边 `已完成 → 进行中`**（本标签特有：治理任务多轮增评是设计内行为）：
  - **判据**：同任务还有活没干完 = reopen；不同主题 / 新机制想法 = 新任务或 BACKLOG。
  - **协议** = [WORKFLOW §2.6](../../../WORKFLOW.md) 通用 reopen 协议（活跃区硬截止 / 翻回留痕收场 / 新会话增补 / `sprint-version` 不变）；本标签特有：`review:` 留痕按轮次追加。
- **门禁分层**：
  - 本标签特有（本 skill 自持）：README/CURRENT 齐备 + `review: passed` 完成确认留痕（操作者确认后写，完成判定权见 WORKFLOW §2.6 完成前闸门）。
  - 跨类型基线（见 WORKFLOW §2.6/§7）：完成前闸门 + §7 收尾清单 + 沉淀询问 + workspace-check `errors=0` 事前门禁 + 留痕。

## 维护菜单与两步交互（单字词启动器规范）

`workspace-optimize` 单字词 → 第一步呈现菜单（内置项）+ 自定义输入；**选中内置维护项后**第二步按项弹**专属辅助说明**输入（必填项留空会重问；自定义输入直接立项、不进第二步）：

| 维护项 | 状态 | 第二步追问 | 必填 |
| ------ | ---- | --------- | ---- |
| 审视工作流 | **内置** | 聚焦（如「BACKLOG 消化」「某 skill 压测」；留空=全面） | 否 |
| 阶段回顾 | **内置** | 重点/锚点（留空=按 `retrospectives/README.md` 自动） | 否 |
| 学习外部工作区 | **内置** | 学习对象本地路径（= 只读授权；同事库/开源参照先按 `position/` 登记）+ 聚焦维度（留空=全面）；流程见 [colleague-kb-synthesis](../colleague-kb-synthesis/SKILL.md) | 是（对象路径） |
| 知识库加固 | **内置** | 已结 CASE/需求素材 + 结论查询入口（地址/系统）；流程见 [notes-reinforcement](../notes-reinforcement/SKILL.md) | 是（素材+入口） |
| 维护仓库 | **内置** | 范围（如「同步 src/」「clone 新仓库」「仓库对账」，留空=对账先行）；流程见 [repo-maintenance](../repo-maintenance/SKILL.md)（五阶段各自独立授权；配套脚本未落地时按其【模板占位】说明执行） | 否 |
| skill 市场巡检 | **内置** | 巡检范围（默认三源全跑：缺口定向检索 + 作者池追踪 + 仓库生态榜单，同锚附带内看「skill 库进化扫描」；可指定单源/加关键词，或只跑内看） | 否 |

## 路由表（立项后按内容路由，不写独立执行节）

| 操作类型 | 路由 skill |
| -------- | ---------- |
| 工作流瘦身 / 压测 / 治理审计 | `workspace-grill` |
| 阶段回顾（执行质量复盘，非 skill 流程） | 方法见 [`retrospectives/README.md`](../../../retrospectives/README.md)；回顾启动后的结束批/开始批走 [`sprint-iteration`](../sprint-iteration/SKILL.md)（边界状态机单一真源，`/sprint-check` 判态） |
| 学习外部工作区（同事库/开源参照对比） | [`colleague-kb-synthesis`](../colleague-kb-synthesis/SKILL.md) |
| 知识库加固（已结 CASE/需求反哺 notes） | [`notes-reinforcement`](../notes-reinforcement/SKILL.md) |
| 维护仓库（src/ 同步 / 发现 / clone / 迁移） | [`repo-maintenance`](../repo-maintenance/SKILL.md) |
| 新能力域 / 新知识根接入（准入判定 + 登记面 + 退役） | 本 skill 下方「能力域与知识根扩展治理」节 |
| skill 选型评估（外部 skill 仓单仓定向分析） | [`skill-fit-eval`](../skill-fit-eval/SKILL.md) |
| 外部文章分析（网页正文逐篇对照本区） | [`external-article-analysis`](../external-article-analysis/SKILL.md) |
| skill 市场巡检（生态取数与预筛 → 点名项单仓评估） | 取数三源（缺口定向检索 / 作者池追踪 / 仓库生态榜单）+ 画像四要素预筛，细则见下方「skill 市场巡检取数与预筛细则」；存活候选清单**呈操作者点名** → 点名项走 [`skill-fit-eval`](../skill-fit-eval/SKILL.md) 全流程（含对照试验——阴性判定涉可感知能力须实测）；任务执行中的即时需求检索不进巡检流 |

**skill 市场巡检取数与预筛细则**（路由表上行的展开）：

- 取数 = ① **缺口定向检索**（从 BACKLOG 痛点/高频摩擦抓当轮能力缺口关键词，GitHub / skill 市场站按词直搜——低热度高适配的 skill 藏在检索词里不在榜单里）；
- ② **作者池追踪**（已验证作者仓 = vendor 表 + 用户级已装 + 历轮点名宿主，扫新作 commit/release）；
- ③ **仓库生态榜单**（GitHub 仓库层 top-repos / best-of 类聚合榜单为主源；市场站点 trending 降为快照——市场生态偏商用、开发工作流类存活率低；awesome 类策展清单低频扫一次）；
- **中文生态一手源**：cola skill（colaskill.com/zh/）——中文独占生态，部分 skill 无 GitHub 分发面；实证取数路径 = webReader 直读首页拿 slug → 详情页（`colaskill.com/zh/<slug>/`，带尾斜杠）→ 详情页直挂的 GitHub 链接 → raw SKILL.md 直取（curl 403 反爬勿走）；快照级扫或点名取数，点名项照常走 skill-fit-eval 全流程并溯源正主。
- → **画像四要素预筛**（position 边界 / 高频活动 / 能力底账 / BACKLOG 排除项——防生态热区带偏）。
- **内看 · skill 库进化扫描**：随本巡检同锚跑，也可单独点名触发（「扫一下 skill 健康」）——外看市场找候选、内看自有 skill 库健康，同一锚点两个窗口。只读扫描：发现项转成结构化提案呈操作者裁决，不自动落地。执行细则单一真源 = [`references/skill-evolution-scan.md`](./references/skill-evolution-scan.md)。

## 能力域与知识根扩展治理（新层成员接入单一真源）

> 模板态不预建能力域，也不预建 `notes/`、`exps/` 之外的知识根；工作区长出第一个时按本节接入。本节只管三件事：什么够格立、怎么接进来、怎么退。各域内部流程由域自己的 README 承载。

**能力域** = 面向一个元目的的能力束层，与任务根、知识资产层、定位基准、机制配合工具并存。能力域的定性即插件：自包含 = README 真源 + 产物或数据区 + 工具件 + 入口标签 + 节奏锚，整只拔插。对内还是对外不作域判据，区分落在各域的使用协议层。

**准入五条，全过才立域**：

1. **元目的**——服务工作区元目的或操作者个人目的，不是业务交付；业务交付走任务根。
2. **自治**——域内 README 是流程真源、有专属产物区，不靠任务目录承载。
3. **周期**——跨迭代反复使用；一次性的工作是任务，不是域。
4. **配套**——至少有一个运转部件（工具件或节奏锚）；纯文档堆不立域。
5. **入口**——有能力域标签快速启动，启动不立项。

**知识层与新根准入**：`notes/` 收业务知识，`exps/` 收工作经验教训。开新知识根须三个条件同时满足：现有根不收的品类、长期资产、被操作者与 AI 消费。沉淀去向按内容本质判，不看产出地——域产物留域内落点，跨域教训进 `exps/`，业务知识进 `notes/`。

**接入五步**（新知识根与能力域同走）：

1. **立项承载**：开一个 `#workspace-optimize` 任务。
2. **定位声明四定**：写清元目的、内容本质、数据纪律、与既有层的边界，并对照上方准入判据。
3. **物化**：建目录与 README；知识根配 INDEX。
4. **登记面按层分流**：知识根 = AGENTS 开头目录清单（「关联的目录」块）一行；能力域 = 另加 AGENTS 术语表标签行与 WORKFLOW §1.3 路由。
5. **机检后补**：需要机器校验的约定等实际运转后再补，不预建。

**配套治理**：

- **拔插四处成套**：能力域清单不设独立文档，真源是四处登记——AGENTS 术语表标签行、AGENTS 开头目录清单插件根行、WORKFLOW §1.3 路由、本 skill 路由表。注册与注销四处同步，缺一处即断入口。
- **入口不走菜单**：维护菜单不收域入口，域入口走 `#标签` 快速启动，菜单不随域膨胀。
- **域迭代双轨**：建设与机制级迭代走 `#workspace-optimize` 任务，日常消费走域标签快速启动。
- **定位基准只卡架构级**：域新增、定性变更、跨域重组时对照 `position/`；域内常规迭代自治。
- **数据纪律**：域级自治加共性红线——个人身份数据不进 committed 层，细则各域 README 自定。
- **退役默认归档**：裁决退役时整只迁入 `archive/plugins/` 冻结，不走迭代末归档批；该目录随首次退役时建。

## 维护节奏与依赖（唯一真源；HUMAN §2 与看板提醒区均为消费位）

- **随意触发**：审视工作流（workspace-grill）——操作者按需发起（实战线每迭代 ≥1 次，唯一 BACKLOG 评估者；template 线无迭代节奏，WORKFLOW §2.7 豁免）。
- **定期锚点（建议级）**：skill 市场巡检——约 14 天一次；也可操作者随时点名触发。
- **硬锚点 = 迭代末**：阶段回顾（独占归档批次 / 成熟度盘点 + 清扫 / 定下迭代 sprint-version + 周期 + 掉落改标 / exps 毕业清单确认 / 待对账打捞 / 打稳定 tag `sprint-<本轮>`〔七门禁，规格见 `sprint-iteration` skill〕）——template 线按需发起、不锚定迭代末（WORKFLOW §2.7 豁免）。
- 软链：colleague-kb-synthesis 跑完建议接一次 workspace-grill（skill 内已内置该提示）。
- 硬依赖（实战线）：新迭代任务立项依赖回顾定 `sprint-version`（回顾没跑、旧迭代任务留活跃区 = 设计内行为）；template 线不标该字段、无此依赖（§2.7 豁免）。

## Outputs（产物约定）

产物按性质落（`reference/` / `exps/` / `HUMAN.md` / `notes/`），任务目录承载过程（`README.md` + `CURRENT.md`）；收尾走 WORKFLOW §7 + §2.4 沉淀门禁——**这是本标签的核心价值：让操作类工作也走立项 + 收尾门禁，根治漏沉淀**。人类操作类沉淀（操作约定 / 维护事项 / 上手流程）提议写入 `HUMAN.md`、授权后才写。

- skill 市场巡检产物 = 存活候选清单（预筛表：候选 × 画像四要素 × 建议点名/排除）+ 点名项的分报。
- skill 库进化扫描产物 = 扫描报告（呈裁提案 + 基线档 + 机检数据表 + 毕业候选提示 + 搁置台账），落巡检任务目录；骨架与提案模板见 [`references/skill-evolution-scan.md`](./references/skill-evolution-scan.md)。

## Verify（DoD）

- README/CURRENT 齐备，CURRENT 符合 WORKFLOW §2.6 模板（`status` ∈ 本 skill `states:`，纯枚举）。
- `python .tools/workspace-check.py --task <当前任务>` 本标签任务无 error（含 states 读取与 per-status 规则）。
- 涉及真源修改的落地类改动，收尾前跑全量 workspace-check 且 `errors=0`。
