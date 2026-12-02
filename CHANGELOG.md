# Changelog

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [Unreleased]

### 修复

- **告警优先级与尾部重叠预算**：将 `HIGH_SIGNAL`（`error` / `fail` / `exception` / `traceback` / `fatal` / `panic` / `segfault` / `abort`）与普通信号分级，避免前置大量 `WARNING` 挤掉后续关键错误；消除候选行与尾部行重叠导致的配额浪费。
- **OSC 转义清理**：扩展 `ANSI` 正则，同时剥离 OSC 终端控制序列（如超链接与标题序列）。
- **文件描述符校验**：在打开的文件句柄上使用 `os.fstat(stream.fileno())` 校验读取前后一致性，避免路径替换竞态。

### 优化

- **行清洗性能**：为纯 ASCII 行提供编译期正则快速路径，避免对超大日志逐字符运行 Python 生成器循环。

### 测试

- 在 `tests/test_log_digest.py` 新增 4 条测试（总计 11 条），覆盖 OSC 转义清理、高优错误不被警告淹没、尾部重叠配额保护以及目录入参拒绝。
