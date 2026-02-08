# 迭代计划（V1）

## 当前状态

- 已完成 PySide6 图形界面主功能
- 已实现双层 Tab：上方牌种、左侧对手
- 已实现点击牌面亮灭切换（灭=安全）
- 已实现重置当前对手与重置全部
- 已完成模型单元测试（`tests/test_model.py`）
- 已产出可执行文件：`mahjong_helper.exe`

## 当前约束

- 暂不做自动听牌/危险度算法
- 暂不做状态持久化
- 暂不做导出（文本/截图）
- 暂不做全局快捷键

## 下次优先项

1. 加入状态保存与恢复（可选开关）
2. 增加快捷键（程序内）
3. 优化牌图主题与缩放适配
4. 增加“重置确认”避免误触

## 运行与测试

- 运行：`python -m app.main`
- 测试：`python -m pytest -q tests`
- 打包：`python -m PyInstaller --clean --noconfirm --noconsole --onefile --name mahjong_helper app/main.py`
