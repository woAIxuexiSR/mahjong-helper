# AGENTS.md

## Project Context

- 项目名称：麻将安全牌悬浮助手
- 主要平台：Windows
- 主要技术：Python + PySide6

## Environment

- 默认 Conda 环境：`mahjong`
- Python 路径（如需绝对路径）：`D:\software\miniconda3\envs\mahjong\python.exe`

## Preferred Workflow

- 先快速读取目录与关键文件（`README.md`、`PLAN.md`）
- 执行前先说明要做什么
- 代码改动后优先跑：`python -m pytest -q tests`
- 打包命令：`python -m PyInstaller --clean --noconfirm --noconsole --onefile --name mahjong_helper app/main.py`

## Collaboration Preferences

- 回答语言：中文
- 若缺依赖：先给安装命令，由用户手动执行
- 保持现有目录结构，不随意重构
- 先解决可运行和可交付，再做增强

## Safety / Scope

- 未经用户明确要求，不删除核心源码目录
- 不做破坏性 git 操作
- 清理文件时优先清理临时文件与打包中间产物
