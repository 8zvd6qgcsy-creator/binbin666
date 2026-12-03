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
