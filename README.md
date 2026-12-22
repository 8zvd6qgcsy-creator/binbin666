# Codex Lean

<p>
  <a href="https://github.com/8zvd6qgcsy-creator/binbin666/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/8zvd6qgcsy-creator/binbin666/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776AB">
</p>

减少 Codex 编程任务中的重复读取和大段工具输出。包含一个简短技能和一个纯 Python 本地日志摘要工具，无网络服务、API Key 或第三方 Python 依赖。

## 能做什么

- 缩小搜索与文件读取范围，按需补全上下文。
- 复用仍然有效的证据；文件或环境变化后重新检查。
- 完整日志留在本地，上下文只接收带行号、错误附近内容、首尾和省略标记的摘要。
- 保留用户选择的模型、推理设置、任务范围与必要测试。

**不保证固定节省比例，也不保证每个任务的速度或质量完全不变。** 插件不能修改账户额度或计费规则。输出字节减少不是实际 token 或套餐额度减少；小任务直接执行可能更省。

## 使用

插件入口：`.codex-plugin/plugin.json`；技能入口：`skills/lean-work/SKILL.md`。

可先将 `skills/lean-work` 文件夹复制到目标项目的 `.agents/skills/` 中，在新任务中使用：

```text
$lean-work 修复这个项目的问题，减少重复读取和冗长日志，保持必要验证。
```

这是技能安装方式。完整插件包需通过你的 Codex 插件安装入口导入；当前交付不自动修改个人插件市场或账户设置。
技能机制参考：[OpenAI 官方文档](https://learn.chatgpt.com/docs/build-skills)。

### 日志工具

需要 Python 3.9 或更新版本。在本目录执行：

```sh
python3 skills/lean-work/scripts/log_digest.py /absolute/path/to/build.log
python3 skills/lean-work/scripts/log_digest.py /absolute/path/to/build.log --max-lines 80 --width 300
python3 -m unittest discover -s tests -v
```

先用正常执行工具运行构建/测试，保存完整日志和真实退出码，然后摘要已完成的日志。摘要工具退出码只说明读取是否成功，不代表测试成功。

工具按顺序选择首部、有限的关键词附近行和尾部。关键词并不覆盖所有诊断；遗漏或截断时必须回读原文件。输出包括 SHA-256、输入字节数、展示行数和省略位置。不改写原文件，不上传日志，不自动脱敏。处理内存与最长单行长度有关；极端长单行仍可能消耗较多内存。

## 目录结构

```text
.
├── .codex-plugin/plugin.json                 # Codex 插件清单
├── skills/lean-work/
│   ├── SKILL.md                              # 技能说明
│   └── scripts/log_digest.py                 # 本地日志摘要工具
├── tests/
│   ├── test_log_digest.py                    # 日志摘要核心单元测试
│   └── test_manifest.py                      # 插件清单与 CLI 集成测试
├── .github/workflows/ci.yml                  # GitHub Actions 多版本 CI
├── CHANGELOG.md
└── README.md
```

## 验证与评估

测试覆盖中部错误、错误上下文、尾部退出信息、大量错误的输出上限、空文件、Unicode/非法字节、超长行、源文件完整性、读取失败、插件清单完整性与 CLI 参数行为。每次 Push 和 PR 都会在 Python 3.9–3.12 上自动运行全量测试。

真实收益应在同一模型、同一设置、相同仓库初始状态和相同验收标准下，对比多次任务的实际用量、耗时与结果。不要以单个合成日志的压缩率宣称整体节省。

## 示例

**场景一：修一个反复出现的构建失败。** 在新任务中调用技能，让它先缩小搜索范围、只读相关文件，并把构建日志交给日志摘要工具，而不是把整份日志塞进上下文：

```text
$lean-work 修复这个项目的构建失败，减少重复读取和冗长日志，保持必要验证。
```

**场景二：摘要一份很长的测试日志。** 先正常运行测试并保存完整日志与退出码，再生成带行号、错误上下文和省略标记的摘要：

```sh
python3 skills/lean-work/scripts/log_digest.py /absolute/path/to/test.log --max-lines 80 --width 30
```

摘要只用于定位问题；需要确认细节时仍应回读原始日志。小任务直接执行可能更省，见上文的边界说明。

## License

MIT，见 [LICENSE](LICENSE)。


---

## 项目简介

Codex Lean 解决的是 AI 编程任务里一个很实际的问题：agent 反复读取同一批文件、把整段构建日志塞进上下文，既浪费 token 又拖慢任务。本项目由两部分组成——一个简短的 Codex 技能（lean-work），约束 agent 缩小搜索与读取范围、复用仍有效的证据；和一个纯 Python 本地日志摘要工具（log_digest.py），把完整日志留在本地，只把带行号、错误附近内容、首尾与省略标记的摘要交给上下文。同时明确不牺牲验证：用户选择的模型、推理设置、任务范围与必要测试都保留。

## 功能特点

- **缩小读取范围**：先搜索定位、按需补全上下文，而不是整文件反复读。
- **复用有效证据**：文件或环境没变化时不重复检查，变化后再重新验证。
- **日志摘要**：完整日志留本地，上下文只接收带行号与错误上下文的摘要（`--max-lines` / `--width` 可调）。
- **保留必要验证**：省的是重复与冗长，不省测试与任务范围。
- **零依赖**：无网络服务、无 API Key、无第三方 Python 依赖，Python 3.9+ 即可运行日志工具。

## 技术栈

- Codex 技能机制（`skills/lean-work/SKILL.md`）+ 插件清单（`.codex-plugin/plugin.json`）
- Python 3.9+ 标准库（`skills/lean-work/scripts/log_digest.py` 日志摘要工具）
- `tests/` 下用 `unittest` 做测试：`python3 -m unittest discover -s tests -v`

## 目录结构

```text
binbin666/
├── .codex-plugin/
│   └── plugin.json          # Codex 插件入口
├── skills/
│   └── lean-work/
│       ├── SKILL.md         # lean-work 技能定义
│       └── scripts/
│           └── log_digest.py  # 本地日志摘要工具
├── tests/                   # unittest 测试
├── CHANGELOG.md             # 更新日志
├── LICENSE
└── README.md                # 本说明
```
