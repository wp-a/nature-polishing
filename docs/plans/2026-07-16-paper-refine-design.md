# PaperRefine 仓库级改造设计

日期：2026-07-16

## 1. 产品定位

将仓库与 Skill 从 `nature-polishing` 重命名为 `paper-refine`，展示名称为
`PaperRefine`。

一句话价值主张：

> 把已有论文段落改成逻辑更清楚、主张更稳、表达更自然的投稿级英文，并明确展示改了什么、为什么改。

主要用户是中文科研作者。README、安装说明、示例和默认修改解释均以中文优先，同时保留完整英文文档，方便国际用户检索和使用。

目标运行环境：

- Codex：通过标准 Agent Skill 目录安装并自动触发。
- Claude Code：通过标准 Skill 目录和 Claude Code Plugin 安装。
- 两个平台共享同一份核心 `SKILL.md`、references、examples 和测试语料，避免维护两套行为。

## 2. 范围边界

PaperRefine 只处理已经存在的论文文本，包括：

- 英文学术文本润色与重构
- 中文科研草稿翻译并重写为学术英文
- 摘要、引言、结果、讨论、方法、结论、标题和图注的局部修改
- 段落逻辑、主张强度、证据边界、术语一致性和写作痕迹检查
- Markdown、纯文本和 LaTeX 内容保真处理

明确不包含：

- 从零撰写整篇论文
- 生成或补造实验、数据、统计结果、机制和结论
- 从记忆生成引用或替用户确认优先权声明
- 模拟同行评审、回复审稿人、文献搜索和投稿合规审计
- 承诺论文被期刊或会议接收

这些能力应由其他专用 Skill 承担。聚焦已有稿件可以保持触发准确、输出稳定，并避免与大型论文写作套件正面重叠。

## 3. 竞品调研结论

调研对象包括 Paper Polish Workflow、Nature-Paper-Skills、Academic Writing
Agents、RE-paper-writing、Systems Paper Polisher、CS Academic Writing 和现有
Nature Paper Polishing Skill。

可借鉴的模式：

- 中文首屏、两条命令即可安装
- 先诊断逻辑，再执行改写
- claim-evidence map 和 reverse outline
- 修改前后对照、redline 与可追溯修改说明
- Codex/Claude Code 独立安装说明
- examples、自动验证和 CI

应避免的模式：

- 将十多个命令堆进一个润色产品
- 为每次短文本润色强制多轮提问
- 用禁词表或同义词替换等方式机械“去 AI”
- 把固定句长、固定连接词或英国拼写包装成普适科研写作标准
- 无证据的“顶刊级”“零错误”“降低 AI 检测率”承诺
- 在 frontmatter 中放入平台不兼容的自定义字段

## 4. 核心工作流

PaperRefine 使用一个入口，根据文本长度和用户意图选择快速或深度模式。

### 4.1 快速模式

适合一句到约三个段落。若用户已经提供文本，默认直接执行，不询问非必要信息。

1. 识别章节类型、源语言、目标语言和需保留的格式元素。
2. 提取不可改变项：数字、变量、引用、限定条件、术语和 LaTeX 命令。
3. 修复最影响理解的逻辑、句法、语法和措辞问题。
4. 检查是否新增了原文没有的科学含义。
5. 输出改写结果、主要修改理由和必要风险提示。

### 4.2 深度模式

适合长段落、章节或用户明确要求逻辑重构、全文修改、逐段处理时。

1. `Protect`：建立事实与格式保护清单。
2. `Diagnose`：标出段落职责、逻辑断点、重复和缺失桥接关系。
3. `Calibrate`：检查 claim、evidence、boundary 是否匹配，区分观察、关联、因果、机制和泛化。
4. `Rewrite`：先重组论证，再处理句子表达；保留作者声音和学科术语。
5. `Naturalize`：检查模板化连接、空泛升级词、重复句式和机械节奏，但不使用单词黑名单判定作者身份。
6. `Verify`：逐项核对数字、引用、术语、LaTeX、科学含义和主张强度。

深度模式可先返回诊断和改写计划；只有真正需要作者决定科学含义时才暂停询问。

## 5. 输出契约

默认输出按以下顺序：

1. `Refined text`：可直接使用的英文文本。
2. `Why it is better`：最多 3 至 5 条中文修改解释，说明逻辑、主张或表达变化。
3. `Author checks`：仅列出必须由作者确认的事实、证据、术语或引用问题；无问题时省略。

用户请求详细对照时，增加 change ledger：

| Original | Refined | Reason | Risk |
| --- | --- | --- | --- |
| 原文片段 | 修改后片段 | 中文修改原因 | `safe` / `author-check` |

文件修改模式遵循以下规则：

- 默认不覆盖源文件，生成带 `_refined` 后缀的文件或补丁。
- 只有用户明确要求原地修改时才编辑原文件。
- LaTeX 命令、数学公式、引用键、标签和注释保持原样。
- 对无法安全修改的内容保留原文并标记 `author-check`。

## 6. Skill 信息架构

核心 `SKILL.md` 控制在约 250 行以内，只保留：

- 准确触发描述和排除项
- 快速/深度模式路由
- 核心六阶段工作流
- 输出契约
- 完整性边界与失败处理
- references 加载规则

详细知识下沉到 references：

- `claim-evidence-boundaries.md`：主张类型、证据强度和安全降级规则
- `section-revision-guides.md`：不同论文章节的职责和常见结构问题
- `chinese-to-english.md`：中式论证结构、术语、冠词和信息组织转换
- `natural-academic-prose.md`：模板化写作痕迹和自然节奏检查
- `latex-preservation.md`：命令、公式、引用、标签和环境保护
- `change-ledger.md`：输出格式与风险标记标准

现有 reference 内容将去重、重写和重新归类。避免保留大段可直接套用的短语库，以免输出模板化。

## 7. 仓库结构与双兼容

预期结构：

```text
paper-refine/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .github/workflows/ci.yml
├── skills/paper-refine/
│   ├── SKILL.md
│   └── references/
├── examples/
│   ├── README.md
│   ├── abstract-before-after.md
│   ├── chinese-to-english.md
│   ├── claim-calibration.md
│   └── latex-preservation.md
├── scripts/validate_repo.py
├── tests/
│   ├── fixtures/
│   ├── test_contract.py
│   └── test_validate_repo.py
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── README.en.md
```

为兼容直接从仓库安装，根目录保留一个与核心文件同步的 `SKILL.md`，或通过验证脚本确保根入口与 `skills/paper-refine/SKILL.md` 完全一致。最终选择以安装体验和避免重复维护为准。

## 8. README 与增长设计

中文 README 首屏不介绍“写作原则”，而是展示结果：

1. 名称、中文价值主张、Codex/Claude Code 徽章
2. 一个真实且短小的 Before/After 对比
3. 三种典型输入：英文润色、中文转英文、主张降级
4. Codex 和 Claude Code 安装命令
5. 复制即可运行的中文示例
6. 安全边界和适用范围

不使用无法验证的投稿成功率、AI 检测分数或“Nature 接收级”营销语。增长依靠可复现示例、安装简单和清晰差异化，而不是堆砌功能。

## 9. 测试与验收

### 9.1 结构验证

- frontmatter 只包含兼容字段，`name` 为 `paper-refine`
- 核心目录和引用文件完整
- README 内部链接、安装路径和示例路径有效
- Claude Plugin manifest 可解析且指向正确 Skill
- 根入口与分发入口不存在内容漂移

### 9.2 触发测试

应触发：

- “润色这段英文论文”
- “把这段中文结果翻译成投稿英文”
- “检查这段 Discussion 是否过度推断”
- “让这个摘要更自然，保留所有数字和引用”

不应触发：

- “从零帮我写一篇完整论文”
- “搜索十篇相关文献”
- “回复审稿人第二条意见”
- “把论文做成 PPT”

### 9.3 行为测试

固定语料至少覆盖：

- 数字、比较方向和限定词不被改变
- 相关性不升级为因果性
- 不新增引用、实验或机制
- 中英文术语一致
- LaTeX 引用、公式、标签和特殊字符保持不变
- 高质量原文可保持不改，而不是强行同义改写
- 输出包含修改理由和必要的作者确认项

### 9.4 发布验收

- 验证脚本与测试全部通过
- Codex 临时目录安装冒烟测试通过
- Claude Code Plugin 结构检查通过
- README 中所有复制命令经过实际执行验证
- GitHub 仓库重命名后远程地址、描述和 topics 更新
- 创建首个 `paper-refine` 语义版本和 GitHub Release

## 10. 迁移策略

- GitHub 仓库由 `wp-a/nature-polishing` 重命名为 `wp-a/paper-refine`，保留 GitHub 自动重定向。
- Skill ID 从 `nature-polishing` 改为 `paper-refine`。
- README 给出旧 Skill 的卸载和新 Skill 的安装命令。
- 不保留会继续自动触发的旧别名，以免两个 Skill 同时处理同一请求。
- 在 changelog 中把此次变更标为产品重命名和行为重构。
- PyPI 不属于该项目的发布渠道，不增加无实际价值的包发布流程。

## 11. 成功标准

完成后，首次访问者应能在一分钟内回答：

1. 这个 Skill 能改善什么？
2. 我能看到什么具体效果？
3. Codex 或 Claude Code 怎么安装？
4. 它会不会修改我的科学事实？
5. 我应该输入什么才能立刻试用？

仓库实现成功的最低标准是：双平台可安装、触发边界明确、核心示例可复现、完整性规则可自动检查，且 README 的第一屏直接证明产品价值。
