# AGENTS.md

## 项目背景

- 项目名称：麻将安全牌悬浮助手
- 主要平台：Windows
- 主要技术：Python + PySide6

## 环境

- 默认 Conda 环境：`mahjong`
- Python 路径（如需绝对路径）：`D:\software\miniconda3\envs\mahjong\python.exe`

## 偏好工作流

- 先快速读取目录与关键文件（`README.md`）
- 执行前先说明要做什么
- 代码改动后优先跑：`D:\software\miniconda3\envs\mahjong\python.exe -m pytest -q tests`
- 打包命令：`python -m PyInstaller --clean --noconfirm --noconsole --onefile --name mahjong_helper --add-data "assets;assets" app/main.py`
- 构建执行策略：默认由用户手动执行打包命令，代理不主动触发构建

## 当前实现要点（便于协作对齐）

- 支持 A/B 双状态切换：`A`（确认）与 `B`（推测）
- 同步规则：A 的牌状态改动会同步到 B；B 的牌状态改动仅影响 B
- 切换上/对/下家时，模式自动回到 A
- 当前仅保留 `重置全部`，并按 A/B 同步重置
- 右侧主牌区（含网格）配色会随 A/B 状态联动
- 左侧对手切换为紧凑竖向侧栏按钮，不再使用旧版宽侧栏 Tab
- 底部信息区分两行：上行为 `铳率 + A/B`，下行为 `透明度 + 重置全部`
- 字牌资源命名使用 `1z~7z`（东南西北白发中）
- 右下角显示文案为：`铳率：xx%`

## 协作偏好

- 回答语言：中文
- 若缺依赖：先给安装命令，由用户手动执行
- 保持现有目录结构，不随意重构
- 先解决可运行和可交付，再做增强

## 安全与范围

- 未经用户明确要求，不删除核心源码目录
- 不做破坏性 git 操作
- 清理文件时优先清理临时文件与打包中间产物
