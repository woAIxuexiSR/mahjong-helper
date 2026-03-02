# 麻将安全牌悬浮助手

这是一个用于练习 agent 使用的 Windows 桌面小工具项目，整体由 Codex agent 全程实现。  
工具面向日麻实战辅助，你可以在不同对手视角下，点击牌面亮灭来手动标记“该牌是否安全（听不到）”。

## 功能

- 无边框置顶悬浮窗口（紧凑固定尺寸）
- 支持 `ESC` 快捷关闭
- 支持空白区域拖动窗口
- 半透明界面（70% - 100% 可调）
- 上方 4 个牌种 Tab：`万` / `筒` / `索` / `字牌`
- 左侧 3 个对手侧栏按钮：`上家` / `对家` / `下家`
- 牌面布局：数牌 `3x3`，字牌 `4+3`（第二行居中）
- 点击牌面切换状态：亮 = 未标记，灭 = 安全
- 支持 A/B 双状态（确认/推测）切换，A 改动会同步到 B
- 切换对手时，状态自动切回 A
- 右侧主牌区会随 A/B 状态切换配色
- 底部第一行右侧显示：`铳率：xx%` 与 A/B 切换
- 底部第二行右侧显示：`透明度` 滑条与 `重置全部`
- 牌图缺失时自动回退为文本按钮

## 目录结构

```text
app/
  main.py
  constants.py
  model.py
  ui/
    main_window.py
    tile_button.py
assets/
  tiles/
tests/
  test_model.py
requirements.txt
```

## 项目状态

项目当前视为已完成版本，后续默认不再继续迭代。

## 环境

- Windows
- Python 3.11+
- 推荐 Conda 环境：`mahjong`

## 安装依赖

```powershell
pip install -r requirements.txt
```

## 运行

```powershell
python -m app.main
```

## 测试

```powershell
D:\software\miniconda3\envs\mahjong\python.exe -m pytest -q tests
```

## 打包 EXE

```powershell
python -m PyInstaller --clean --noconfirm --noconsole --onefile --name mahjong_helper --add-data "assets;assets" app/main.py
```

说明：打包步骤默认由用户手动执行。

## 牌图资源

放到 `assets/tiles/`，命名示例：

- 数牌：`1m.png ... 9m.png`、`1p.png ... 9p.png`、`1s.png ... 9s.png`
- 字牌：`1z.png 2z.png 3z.png 4z.png 5z.png 6z.png 7z.png`（依次对应东南西北白发中）

## 铳率计算规则

- 统计数牌筋组：`14`、`47`、`25`、`58`、`36`、`69`，三种花色共 `18` 组
- 任一筋组两端只要有一张被标记为安全（熄灭），该筋组视为安全
- 设剩余不安全筋组为 `x`，则显示：`铳率 = 1/x * 100%`
