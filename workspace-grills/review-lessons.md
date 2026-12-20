---
created-at: 2026-12-20
updated-at: 2026-12-20
type: review 问题共性台账（活件，一批一节持续追加）
---

# review-lessons — workspace-review 收口共性台账

> 机制真源 = [README.md](./README.md)「review 问题共性台账」节：每次 workspace-review 收口时把该批问题提炼成共性（附实例）追加一节；阶段回顾 / 治理审计消费——反复出现的共性按 WORKFLOW §2.4 经验三级判毕业。

## 2026-12-20 批（v0.3.0 后攒批 91 文件评审）

四线并行深评（顶层文档 / feat 族 / workspace 族 / 工具区）发现的共性：

- **事实变更传播不彻底（最高频，21 处）**：tech 线退役只清扫了主销号面，外围层成片漏改——机检数据结构、生成器常量、工具索引、配置 README、人侧 SOP 启动器；终审复核又逮到修复轮自身同族漏网 5 处（本条共性的自指复现）。「按旧值 + 锚词」全仓再销号一轮必须做满，一轮不够就再来一轮（实例：workspace-check.py temp 分区 task_prefixes、sync-worktree-workspace.py STORY_ROOTS、HUMAN.md 启动器的反引号变体——常规 grep 模式漏网，多变体清查才逮到）。
- **计数硬编码漂移**：文档写死计数与实测口径失配，且同批关联改动不同步（实例：skill-evolution-scan.md 自有 skill 计数 22 vs 实际 21、GUIDE.md 题库「7 道」vs 实际 11 题——题库同日增补后引用面未跟）。判据类数字优先写「以某真源现量为准」，不写死数。
- **updated-at 元数据纪律违例（5 件）**：回退、回拨、漏 bump 三种形态同批并存；「整理 provenance」顺手回拨 updated-at 是高发诱因——回拨前须过 git 历史核对内容变更史（实例：task-panorama.md 回退、position/open-source.md 回拨；反例参照 position/colleague.md 的回拨是合法纠正——历史上确无内容变更）。
- **镜像真源失同步**：本批自己违反自己声明的「只读镜像以 yaml 为准」——改 yaml 不改镜像表（实例：reference/branch-flows.md vs git-flows.yaml 的 gitflow 第三流）。
- **机制声明缺生产方接线**：冷层 README 声明的收口动作在执行流 skill 里零挂点，机制空转（实例：本台账自身——workspace-grills/README.md 声明了追加义务，workspace-review SKILL 却无挂点，本批已接线补齐）。
