# PaperRefine 维护说明

## 单一来源

根目录 `SKILL.md` 和 `references/` 是核心 Skill 的唯一源文件。不要直接修改 `plugins/paper-refine/skills/paper-refine/` 中的镜像。

修改核心文件后运行：

```bash
python scripts/sync_plugin.py
python scripts/sync_plugin.py --check
```

`--check` 不写文件；发现镜像漂移时返回非零状态，CI 使用该模式。

## 本地开发

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/sync_plugin.py --check
.venv/bin/python scripts/validate_repo.py
.venv/bin/python scripts/grade_forward_eval.py
.venv/bin/python -m pytest -v
```

行为变化必须先加入失败测试。Skill 触发范围修改时更新 `tests/trigger_cases.json`；事实保护规则变化时更新 `tests/fixtures/preservation_cases.json` 和对应示例。

## 版本同步

发布版本同时存在于：

- `VERSION`
- `plugins/paper-refine/.codex-plugin/plugin.json`
- `plugins/paper-refine/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- README version badge
- `CHANGELOG.md`

仓库验证器会拒绝版本漂移。

## Skill 修改检查表

- frontmatter 只包含 `name` 和 `description`
- `name` 保持 `paper-refine`
- description 同时说明正向触发与 `Not for` 边界
- 核心正文保持精简，详细知识进入一层 `references/`
- 不新增无法验证的期刊接收或 AI 检测承诺
- 不把禁词表、固定句长或单一期刊拼写设为普适规则
- 修改镜像后运行同步检查和全部测试

## Plugin 修改检查表

- Codex 与 Claude Code 清单指向同一个插件目录
- 不添加未实现的 MCP、hooks、apps、agents 或 settings
- Codex starter prompts 不超过 3 条，每条不超过 128 个字符
- 使用官方 Plugin Creator 校验器检查 Codex 清单
- 用临时目录完成插件自包含冒烟测试

## 发布流程

1. 更新 `VERSION`、三个清单位置、README badge 和 `CHANGELOG.md`。
2. 运行 `python scripts/sync_plugin.py`。
3. 运行验证器与全部 pytest。
4. 在临时目录测试 Codex Skill 和 Claude Plugin 路径。
5. 提交并推送 `main`，等待该提交的 GitHub Actions 成功。
6. 创建并推送附注版本标签，等待 `v*` tag CI 成功。
7. 只有两个 CI 门禁都通过后才创建 GitHub Release。

## 评估边界

静态测试能验证触发 fixture、内容保护契约、文件结构和插件一致性，但不能证明每次模型输出都相同。动态评估必须记录模型、日期、输入、加载的 Skill 和实际输出；网络或模型通道不可用时应明确报告，不得补写推测结果。

关键证据边界发生变化时，优先用不同模型或独立审查者复核高风险用例。判断不一致时必须保留分歧及各自依据，不得简单平均或只保留更乐观的结论。模型分层与外部复核属于仓库评估流程，不写进可移植 Skill 的运行承诺。

重新运行 Claude Code 前向用例会产生模型调用，必须显式执行 `python scripts/run_claude_forward_eval.py --confirm-cost`。普通测试和 CI 只运行免费、确定性的 `python scripts/grade_forward_eval.py`。

设计与行为基线见[评估记录](evaluation.md)。
