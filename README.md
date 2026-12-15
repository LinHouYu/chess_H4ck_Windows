<div align="center">

<img src="logo.png" alt="Chess Assistant Logo" width="140" height="140" style="border-radius: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />

# ♟️ Chess Assistant Overlay (国际象棋透明悬浮辅助)

**基于 Stockfish 顶级引擎驱动 · 原生 Win32 穿透点击 · 轻量透明悬浮窗 · 专为棋艺研讨与算法学习打造**

<p align="center">
  <img src="https://img.shields.io/badge/License-Non--Commercial-red.svg" alt="License: Non-Commercial" />
  <img src="https://img.shields.io/badge/Usage-Educational_Only-orange.svg" alt="Educational Only" />
  <img src="https://img.shields.io/badge/Commercial_Use-Strictly_Prohibited-critical.svg" alt="No Commercial Use" />
  <img src="https://img.shields.io/badge/Platform-Windows_10%2F11-blue.svg" alt="Platform: Windows" />
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB.svg?logo=python&logoColor=white" alt="Python Version" />
  <img src="https://img.shields.io/badge/Engine-Stockfish_16%2F17-black.svg" alt="Stockfish Powered" />
</p>

</div>

> **本仓库是 [NaughtDZ/chess_H4ck_Windows](https://github.com/NaughtDZ/chess_H4ck_Windows)（基于 [LinHouYu/chess_H4ck_Windows](https://github.com/LinHouYu/chess_H4ck_Windows)）的 fork。**
> 在保留原项目全部功能与免责声明的前提下，本 fork 增加了：**荧光描边黑白棋子**、**悬浮窗透明度滑块**、**未选棋子时的攻击风险层**、**选中棋子后的落点收益层**、**沙盒模式四个分析开关与白/黑走棋方切换**、**可调 AI 棋力（自定义 ELO / 无限制）**，并优化了拖拽与窗口缩放时的界面性能。详见下方 [Fork 增强功能](#fork-enhancements)。

---

## ⚠️ 严正免责声明 (Disclaimer)

> [!CAUTION]
> **【禁止商业化 & 仅供学习交流 & 24小时内删除】**
>
> 1. **严禁商业化**：本项目为非盈利性质的开源技术探索项目，**严禁任何个人或组织将本项目源码、二进制打包程序或任何衍生版本用于商业售卖、收费群传播或任何盈利性活动**。
> 2. **仅供学习与研究使用**：本项目仅用于学习 **Python GUI 悬浮窗渲染、Win32 API 跨窗口事件穿透处理、UCI 国际象棋引擎多线程交互以及计算机博弈算法**。
> 3. **严禁用于线上人人对战作弊**：**坚决反对并严厉禁止在任何在线棋类对战平台（包括但不限于 Chess.com、Lichess 等）与真实玩家对弈时使用本项目！** 破坏游戏公平性将严重违背竞技体育精神，并会导致您的平台账号被永久封禁。
> 4. **24 小时内删除**：请在下载、克隆或测试本项目后的 **24 小时内**，自行彻底删除本项目所有相关文件。
> 5. **责任免除**：使用者在下载并运行本程序时即视为完全理解并同意本声明。因使用者违反相关法律法规、第三方平台服务条款或不当使用所造成的任何直接或间接法律纠纷与后果，均由使用者本人承担，本项目开发者不承担任何责任。

---

## 🙏 致谢与鸣谢 (Acknowledgments)

本项目核心算力与评估分析深度依赖于世界顶级开源国际象棋引擎 **Stockfish**。

- 🌟 **[Stockfish Chess Engine](https://stockfishchess.org/)**：
  衷心感谢 Stockfish 开源团队及全球贡献者！感谢其开创性的 **NNUE (Efficiently Updatable Neural Networks) 神经网络架构**、强大的 Alpha-Beta 搜索与极致剪枝算法，为国际象棋爱好者和计算机博弈研究者带来了登峰造极的开源引擎。
- ♟️ **[python-chess](https://github.com/niklasf/python-chess)**：
  感谢优质纯 Python 国际象棋规则库，为 FEN 解析、合规走法校验和局面历史管理提供了坚实基础。
- 📦 **[stockfish-python](https://github.com/zhelyabuzhsky/stockfish)**：
  感谢原项目使用的 Python Stockfish 引擎 UCI 封装库。本 fork 的落点收益层需要按「根着法集合」过滤的多主变分析（`searchmoves` / `root_moves`），因此改用 **python-chess 内置的 UCI 客户端**直接驱动同一个 Stockfish 可执行文件；`requirements.txt` 中已不再需要 `stockfish` 包。

---


<div align="center">

  <p>
    <a href="https://github.com/LinHouYu/chess_H4ck_Windows/tree/main"><img src="https://img.shields.io/badge/Platform-Windows_10%2F11-0078D6?logo=windows&logoColor=white" alt="Platform" /></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Language-Python_3.8%2B-3776AB?logo=python&logoColor=white" alt="Python" /></a>
    <a href="https://stockfishchess.org/"><img src="https://img.shields.io/badge/Engine-Stockfish_AVX2-22C55E?logo=lichess&logoColor=white" alt="Stockfish" /></a>
    <a href="#-许可证与免责协议-license"><img src="https://img.shields.io/badge/License-CC_BY--NC_4.0-E11D48?logo=creative-commons&logoColor=white" alt="License" /></a>
    <a href="#-许可证与免责协议-license"><img src="https://img.shields.io/badge/Usage-Non--Commercial_Only-F59E0B" alt="Non-Commercial" /></a>
  </p>

</div>

---

## 🌐 多平台版本导航 (Cross-Platform)

本项目拥有 **Windows 桌面端** 与 **Android 移动端** 两个独立原生版本：

| 平台版本 | 官方仓库地址 | 核心特色与技术栈 |
| :--- | :--- | :--- |
| 💻 **Windows 桌面版 (当前项目)** | 🔗 **[chess_H4ck_Windows](https://github.com/LinHouYu/chess_H4ck_Windows/tree/main)** | 原生 Win32 穿透自动化、多线程非阻塞深度计算、无级缩放与全键盘快捷键操控（Python + Tkinter + Stockfish） |
| 📱 **Android 移动版** | 🔗 **[chess_H4ck_Android](https://github.com/LinHouYu/chess_H4ck_Android)** | **免无障碍权限**、三层独立悬浮窗、自由拖拽拉伸、**毛玻璃 UI + 象棋 Emoji 唯美飘雪背景**（Kotlin + Stockfish 18） |

---

<a id="fork-enhancements"></a>

## 🆕 Fork 增强功能 (v2)

> 以下功能由本 fork 新增，全部围绕「悬浮窗可读性」「看懂当前局面的攻击与候选着法」以及「拖拽/缩放流畅度」展开。

### 1. 荧光描边棋子 + 暗色镂空棋盘

- 棋盘保持原版那种**暗色、低存在感的镂空风格**（浅格 `#222630` / 深格 `#12151c`），不再铺暖色木纹实底，半透明窗口下仍能透出底层网页。
- 棋子改为**实心填充**：白棋纯白填充（`#ffffff`），黑棋纯黑填充（`#000000`）。
- 描边使用高饱和荧光色：**黑棋 = 荧光蓝 `#00e5ff`**，**白棋 = 荧光粉 `#ff3dda`**；主描边外再叠一层暗色外晕，形成霓虹效果。在暗色棋盘和深色网页上，黑白双方一眼可分。
- 棋子字号缩小到单格约 42%，外晕也同步收窄，棋子完整落在格子内、不会溢出到相邻格。

### 2. 悬浮窗透明度滑块

- 状态栏最下方一行新增 `透明度` 滑块，范围 **25% – 100%**，百分比实时显示。
- 拖动即调用窗口 `-alpha`，棋盘、棋子、状态栏整体同步变化；默认值 88%。
- 任务栏始终可以透过滑块找到最舒适的透明度，不再需要改 `config.py`。

### 3. 攻击风险层（未选择棋子时）

- 轮到任意一方走棋时，只要**没有选中可走的棋子**，棋盘自动显示当前走棋方视角下的攻击风险。
- **数字 = 攻击该格的敌方棋子数量**；颜色从黄到红，颜色越红表示风险越高（按敌方攻击子力 + 该格己方棋子价值计算）。
- 自己的王被将军的格子会直接满红；敌方自己棋子占据的格子不算己方风险。
- 按 `T` 切换走棋方后立即按新的一方重算；按 `F` 翻转视角不影响计算，只改变显示方向。

### 4. 落点收益层（选中棋子后）

- 选中**当前走棋方**的任意棋子后，棋盘切换到收益层，只显示该棋子的合法落点（升变格取最优升变）。
- 每个落点显示引擎对「棋子落到这里之后」的评分，视角为**走棋方**，单位是兵：
  - `+0.35` / `-1.20`：普通评分；
  - `M3` / `-M2`：杀棋（正数 = 走棋方可将死对方）。
- 底色按相对最佳落点的损失分级：**绿 → 黄绿 → 黄 → 橙 → 红**，一眼看出哪一步最好、哪一步是漏着。
- 实现上使用 Stockfish 的 **MultiPV + 根着法限制（`searchmoves` / `root_moves`）**，一次搜索覆盖所选棋子的全部合法着法。搜索预算由 AI 棋力模式固定决定（ELO 限力：候选深度 12 / 1 秒上限、主分析深度 15 / 500 ms；无限制：候选深度 16 / 1 秒上限、主分析深度 30 / 1 秒）。相比「每个落点单独跑一次搜索」，响应快得多。
- 以下情况自动回退：选中的不是当前走棋方、该棋子无合法着法、局面不合法、沙盒中当前走棋方的「风险/收益」开关关闭、Stockfish 未就绪。此时显示攻击风险层或仅关闭叠加层，不会卡住界面。

### 5. 沙盒模式：四个分析开关 + 当前走棋方切换

- 进入沙盒编辑（按 `M`）后，状态栏原来的快捷键提示行会切换为四个开关：
  - `白·提示`、`白·风险/收益`、`黑·提示`、`黑·风险/收益`，默认全部打开。
- 同一行末尾还有 `白走` / `黑走` 两个单选按钮，用来直接指定当前走棋方。沙盒里拖子仍会自动交替白黑，摆好局面后用这个开关把回合改到正确的一方即可。
- 每次切换 `白走` / `黑走` 都会清空当前选子、重新计算 AI 推荐落点，并按新的走棋方重画攻击风险（或之后选中棋子的落点收益）；按 `T` 切换回合时，这两个单选按钮也会同步。
- 开关控制**当前走棋方**的显示；沙盒里用 `T` 切换走棋方即可查看另一方的分析。
- `提示` 控制状态栏中的 AI 推荐走法与棋盘上的绿色/蓝色推荐箭头；`风险/收益` 控制攻击风险层和选中棋子后的落点收益层。
- 普通对战模式不显示、也不使用这些开关，保持原来的回合逻辑不变。

### 6. UI 性能优化

- **棋子绘制**：每个棋子原先要画 17 个 Canvas 文本项（8 向描边 + 外晕），现在改为 3 个叠层字形（外晕、霓虹描边、填充），外观基本不变、Canvas 项数大幅减少。
- **风险/收益标签**：原先每个标签要画 9 个带描边的文本项，现在改为「深色小徽章 + 1 个文本」共 2 项。
- **拖拽棋子**：拖动时只移动已经画好的拖动棋子（`canvas.move`），不再在每次鼠标移动时整盘重绘。
- **窗口缩放**：合并密集的 `<Configure>` 重绘事件（约 16 ms 一次），并移除了原版重复的整盘重绘；重绘期间窗口仍能跟手缩放。
- 本机实测（560×560 棋盘区域、中局 32 个棋子、风险层）：一次完整重绘 **约 31.7 ms → 约 7.5 ms**，Canvas 项数 **852 → 243**；选中棋子的收益层约 **6.2 ms**。具体数值随机器和层状态变化。

### 7. AI 棋力设置（自定义 ELO / 无限制）

- 状态栏新增一行 `AI棋力`：`无限制` 复选框、`ELO` 输入框、`应用` 按钮和当前有效强度提示。默认 **ELO 3500、无限制关闭**。
- **无限制关闭**：使用 Stockfish 的 `UCI_LimitStrength` + `UCI_Elo` 限制棋力。
- **无限制打开**：关闭 `UCI_LimitStrength`，不再用 ELO 限制，按 Stockfish 全强度运行，并使用更深的固定搜索预算。
- Stockfish 18 的 `UCI_Elo` 实际范围是 **1320–3190**（启动时从引擎读取）。界面按需求允许输入 **1320–3500**，默认 3500；关闭无限制且数值超过 3190 时，会按引擎可用的最高限力 **3190** 应用，并在旁边显示 `限力 3190（引擎上限）`。要释放全强度，请勾选 `无限制`。
- 修改后会立即清空旧分析并重新计算当前局面：AI 推荐走法、推荐箭头，以及选中棋子的落点评分都会按新棋力刷新。
- 搜索预算固定，界面上**不提供**深度/时间修改入口（避免过深搜索导致界面卡顿）：

  | 棋力模式 | 主分析 | 落点评分 |
  | :--- | :--- | :--- |
  | 无限制关闭（ELO 限力） | 深度 15 / 500 ms | 深度 12 / 1 秒上限 |
  | 无限制打开（全强度） | 深度 30 / 1 秒 | 深度 16 / 1 秒上限 |

### 预览

| 攻击风险层（未选棋子，数字 = 敌方攻击子数） | 落点收益层（选中 c4 白象，数字 = 走后评分） |
| :---: | :---: |
| ![攻击风险层](docs/v2_risk_layer.png) | ![落点收益层](docs/v2_gain_layer.png) |

| 透明度滑块 60% 演示（叠在模拟底层页面上） |
| :---: |
| ![透明度 60%](docs/v2_transparency_60.png) |

| 沙盒四个分析开关 + 白/黑走棋切换（当前：白走） |
| :---: |
| ![沙盒四个开关](docs/v2_sandbox_switches.png) |

| AI 棋力设置（上：默认 ELO 3500，按引擎上限 3190 限力；下：无限制全强度） |
| :---: |
| ![AI 棋力设置](docs/v2_ai_strength.png) |

> 说明：攻击层是**攻击关系**启发式提示，不等同于完整静态交换评估（SEE）；收益层是有限深度、有限时间下的引擎近似评分，会随搜索深度、线程数和引擎版本变化，仅供学习复盘参考。
>
> 本 fork 保留原项目的非商业 / 学习用途与禁止线上对战作弊声明；新增的增强能力同样不得用于在线人人对战。

---

## ✨ 项目核心特性

- 🪟 **透明置顶悬浮窗 (Frameless Overlay)**：半透明高帧率渲染，完美覆盖在主流网页浏览器或桌面棋盘之上，不遮挡底层视野。
- 🖱️ **原生 Win32 无感穿透自动化**：基于 Windows 原生 `User32` API，无需繁重三方自动化驱动，按键瞬间穿透悬浮窗直接驱动底层窗口完成走子。
- 🧠 **Stockfish 异步深度运算**：多线程后台非阻塞计算，毫秒级响应，实时展示最佳着法（高亮起点/终点与进攻指向箭头）以及当前局势分值/杀棋步数。
- 📐 **无级拖拽定位与自由缩放**：按住顶部状态栏任意拖动；右下角设有专有 `◢` 缩放手柄，轻松适配任何分辨率及不同棋盘大小。
- 🎨 **自由沙盒排局模式 (Sandbox Mode)**：一键切换自由排局模式，支持任意摆子、右键清除棋子，快速复现残局、分析棋谱。
- 🔄 **黑白视角随心翻转**：支持执白/执黑视角随时一键翻转，配合强制回合切换，全面适配任意对弈场景。

---

## 🛠️ 运行环境要求

- **操作系统**：Windows 10 / Windows 11 (64位)
- **Python 版本**：Python 3.8 或更高版本（本 fork 已在 Python 3.14 上验证）
- **硬件支持**：支持 AVX2 指令集的 CPU（主流现代 64 位 CPU 均支持）

---

## 📦 下载现成 Release（免安装 Python）

前往 **[GitHub Releases](https://github.com/NaughtDZ/chess_H4ck_Windows/releases)** 下载最新版本，发布包已经带好运行库和 Stockfish 引擎，普通用户不需要安装 Python：

| 发布资产 | 说明 |
| :--- | :--- |
| **`ChessAssistant.zip`**（推荐） | 解压即用的完整文件夹版：`ChessAssistant.exe`、Python/Tk 运行库、Stockfish 引擎和说明文档。解压后运行 `ChessAssistant.exe`。 |
| **`ChessAssistant_Single.zip`** | 单文件版：只有一个 `ChessAssistant_Single.exe`（运行库与引擎都内嵌）。首次启动需要解压运行库，速度会慢几秒，体积也更大。 |
| **`SHA256SUMS.txt`** | 两个压缩包的 SHA-256 校验值。 |

> 解压后的完整文件夹版请保留 `_internal` 目录和 `ChessAssistant.exe` 在一起，不要只把单个 exe 复制到别处。
> 如果 Windows 提示 SmartScreen 警告，请先核对文件来源和 SHA-256，再选择是否运行。

---

## 🚀 安装与启动教程

### 方法一：从源码直接运行（推荐开发者）

1. **克隆或下载本仓库**：
   ```bash
   git clone https://github.com/NaughtDZ/chess_H4ck_Windows.git
   cd chess_H4ck_Windows
   ```

   （原上游仓库：<https://github.com/LinHouYu/chess_H4ck_Windows>）

2. **准备 Stockfish 可执行文件**：
   仓库中的引擎以 zip 形式分发。首次运行前，请把根目录的
   `stockfish-windows-x86-64-avx2.zip` 解压到项目根目录，确认
   `stockfish-windows-x86-64-avx2.exe` 与 `config.py` 同级（解压出的 exe 已在
   `.gitignore` 中忽略，不需要提交）。

3. **安装依赖库**：
   ```bash
   pip install -r requirements.txt
   ```

   本 fork 只依赖 `chess`（python-chess）与 `pillow`；引擎通过 python-chess 内置的
   UCI 客户端直接驱动，不再需要 `stockfish` 这个 Python 包。

4. **启动程序**：
   - **控制台调试模式（带终端输出日志）**：
     ```bash
     python main.py
     ```
   - **静默后台模式（无黑框控制台）**：
     ```bash
     pythonw main.pyw
   ```
     或者直接双击运行项目根目录下的 **`启动辅助(无黑框).bat`**。

> 推荐使用项目虚拟环境运行：`python -m venv .venv` 后激活，
> 再执行 `pip install -r requirements.txt` 和 `python main.py`。

---

### 方法二：运行打包后的可执行程序 (.exe)

推荐直接下载上面的 Release 包（已经带好运行库和引擎），无需自己打包：

- `ChessAssistant.zip` 解压后双击 `ChessAssistant\ChessAssistant.exe`；
- `ChessAssistant_Single.zip` 解压后双击 `ChessAssistant_Single.exe`。

**自行构建发布包**（开发者）：

```powershell
# 在项目根目录执行
python -m pip install -r requirements-build.txt
.\build_release.ps1 -Version 2.3.1
```

脚本会生成：
- `dist\ChessAssistant\ChessAssistant.exe`（文件夹版，可单独运行）
- `dist\ChessAssistant_Single.exe`（单文件版）
- `release\<版本>\ChessAssistant.zip`、`ChessAssistant_Single.zip` 和 `SHA256SUMS.txt`

如果根目录缺少 `stockfish-windows-x86-64-avx2.exe`，脚本会自动从仓库内的
`stockfish-windows-x86-64-avx2.zip` 解压。资源（`logo.png`、`logo.ico`、Stockfish exe）
会通过 PyInstaller 的 `--add-data` 一起打进发布包，`config.get_resource_path` 在
PyInstaller 冻结环境中会自动从 `sys._MEIPASS` 找到它们。

---

## 📖 详细使用教程

### 1. 窗口对齐与棋盘匹配
1. 打开你需要复盘分析的国际象棋网页（如自建分析板、单机 AI 对局等）。
2. 启动本软件，鼠标左键按住悬浮窗 **顶部黑色状态栏** 拖动，将悬浮棋盘移至目标棋盘正上方。
3. 鼠标左键按住悬浮窗 **右下角缩放手柄（◢ 图标）** 自由拖拽，拉伸至悬浮网格与底层棋盘格子完全重合。

---

### 2. 视角确认与开局设置
- **我方执黑 / 执白**：若目标棋盘黑方在下方，按下键盘 **`F`** 键翻转悬浮棋盘。
- **开局重置**：对局开始前，按下 **`R`** 键将棋盘复位为初始标准对局状态。
- **强制切换回合**：如果需要调整走棋方，按下 **`T`** 键切换当前行动方。

---

### 3. 同步走棋与查看 AI 分析
- **手动同步走子**：鼠标左键按住悬浮窗上的棋子拖动至目标格即可完成走子（悬浮窗与底层均保持同步）。
- **AI 推荐走法提示**：
  - **绿色方格**：AI 推荐移动的起始格子（From）。
  - **蓝色方格**：AI 推荐移动的目标格子（To）。
  - **红色箭头**：推荐走法的战术进攻线路。
- **顶部状态栏信息**：
  - **第一行**：左侧为当前走棋方与视角（如 `♙ 白棋 · 我方/底部`）、模式徽标 `[对局]` / `[沙盒]`；右侧为 AI 最佳走法（如 `AI e2→e4`）和**固定为白方视角**的评估值（`白评: +1.85` 表示白优，`白评: -2.40` 表示黑优，`白评: 杀棋 #3` 表示白方 3 步内必杀）。
  - **第二行（仅沙盒模式）**：`白·提示`、`白·风险/收益`、`黑·提示`、`黑·风险/收益` 四个开关，替代原来的快捷键提示行。
  - **AI棋力行**：`无限制` 复选框、`ELO` 输入框、`应用` 按钮，以及当前有效强度提示（如 `限力 3190（引擎上限）` / `全强度`）。
  - **底部一行**：透明度滑块（25% – 100%），以及当前分析层的文字提示。
  - 原有快捷键提示与最近操作反馈在普通对战模式下显示在第二行。

---

### 4. 一键底层自动化走子 (AI 代走)
- 当轮到我方回合且 AI 已给出最佳走法时，按下键盘 **`→` (右方向键)**。
- 程序将自动隐藏悬浮窗输入焦点，通过 Windows 原生事件穿透至底层窗口，**自动完成鼠标点击与落子**，并在悬浮窗上同步推进局面。

---

### 5. 自由沙盒排局模式 (残局/死局复盘)
- 按下键盘 **`M`** 键进入 **自由沙盒编辑模式**。
- **自由移动**：在沙盒模式下，所有棋子均可任意拖拽摆放（不受走棋规则限制）。
- **删除棋子**：鼠标 **右键点击** 悬浮棋盘上的任意棋子，即可立即将其清除。
- 摆好特定局面后，再次按下 **`M`** 键退出沙盒模式，Stockfish 将立即根据当前残局进行深度运算与拆解！

---

### 6. 攻击风险层与落点收益层（本 fork 新增）

- **先确认走棋方**：按 <kbd>T</kbd> 把当前回合切到实际要走棋的一方；风险层与收益层都跟随当前走棋方。
- **不选棋子 = 攻击风险层**：
  - 棋盘上每个被敌方攻击的空格或己方棋子格都会着色，并在右下角显示**敌方攻击子数量**。
  - 颜色越红越危险（综合敌方攻击子力和该格己方棋子价值）；己方王被将军的格会满红。
  - 该层只计算「当前走棋方受到的风险」；敌方自己棋子占据的格不显示风险。
- **选中棋子 = 落点收益层**：
  - 鼠标左键点击或按住当前走棋方的棋子，所有合法落点会显示**走后评分**（走棋方视角，单位兵）。
  - 评分如 `+0.35`、`-1.20`、`M3`、`-M2`；颜色按相对最佳落点的表现从绿到红分级。
  - 点击另一个己方棋子可切换选中；再点同一格取消选中；点击合法落点（或拖到落点）即走子。
  - 落点评分使用根着法限定的 MultiPV 搜索；搜索预算随 AI 棋力模式固定切换（见第 8 节）。引擎未就绪、局面不合法或对方棋子被选中时，会自动回到风险层。
- **透明度滑块**：在状态栏最下方一行拖动 `透明度` 滑块，范围 25%–100%，实时生效。
- **注意**：叠加层是学习复盘辅助，不是完整静态交换评估（SEE）或无限深度分析；网络对战平台禁止使用，详见免责声明。

---

### 7. 沙盒模式四个分析开关 + 当前走棋方切换（本 fork 新增）

- 按下 <kbd>M</kbd> 进入沙盒模式后，状态栏第二行出现四个复选框，默认全部勾选：
  - `白·提示` / `白·风险/收益` / `黑·提示` / `黑·风险/收益`
- 同一行末尾的 `白走` / `黑走` 单选按钮用于指定**当前走棋方**。沙盒中乱摆棋子时程序仍会按白黑交替推进回合，所以摆好局面后请用这个开关把回合切到实际要走的一方；每次切换都会刷新 AI 推荐、攻击风险以及后续的落点收益。
- 按 <kbd>T</kbd> 切换回合时，这两个单选按钮也会同步显示当前方。
- 这四个开关控制的是**当前走棋方**：白方走棋时使用白方两个开关，黑方走棋时使用黑方两个开关；按 <kbd>T</kbd> 切换走棋方后立即按另一方的开关显示。
- `·提示` 控制状态栏 AI 最佳走法文字和棋盘上的绿色/蓝色推荐箭头；`·风险/收益` 控制攻击风险层和选中棋子后的落点收益层。
- 取消勾选某一方对应开关后，该方走棋时不再显示相应内容；沙盒中的落点评分仍然只在合法局面、且选中当前走棋方棋子时计算。
- 退出沙盒模式（再按 <kbd>M</kbd>）后，这四个开关隐藏，普通对战逻辑恢复原样、不受它们影响。

---

### 8. AI 棋力设置：自定义 ELO / 无限制（本 fork 新增）

- 在状态栏 `AI棋力` 行修改 ELO 后，点击 `应用` 或按回车键即可生效；默认值为 **3500**。
- 勾选 `无限制` 会立即关闭 Stockfish 的 `UCI_LimitStrength`，不再用 ELO 限制棋力，按全强度重新分析；此时 ELO 输入框和 `应用` 按钮会禁用。
- 取消勾选 `无限制` 会恢复 ELO 限力，并使用输入框中当前有效的 ELO 值（若无效则提示范围并保持无限制）。
- Stockfish 18 报告的 `UCI_Elo` 范围为 **1320–3190**。界面允许输入 1320–3500（默认 3500），但关闭 `无限制` 且超过 3190 时会按 3190 限力，状态文字显示 `限力 3190（引擎上限）`。想要完全释放引擎，请勾选 `无限制`。
- 该设置影响 AI 推荐走法、AI 自动代走（→）和落点收益评分；每次更改都会重新分析当前局面。搜索预算固定为：无限制关闭时主分析 15 层 / 500 ms、落点评分 12 层 / 1 秒上限；无限制打开时主分析 30 层 / 1 秒、落点评分 16 层 / 1 秒上限。这些参数不在界面上开放修改。
- 设置只对本次运行生效，重启程序后会回到默认 ELO 3500。

---

## 🧪 测试

在项目根目录执行：

```bash
python -m unittest discover -v
```

覆盖棋盘状态机、FEN 在撤销/重置/换边后的正确性、显式切换走棋方、棋力选项映射（ELO 限力 / 无限制 / 边界裁剪）、固定搜索预算、攻击风险计算、落点分组与评分排序、队列策略、提示可见性、鼠标坐标映射以及 Stockfish 候选评分集成测试（缺少引擎可执行文件时引擎测试会自动跳过）。当前版本共 30 个测试。

---

### 游玩实例



https://github.com/user-attachments/assets/0e01953c-6d98-403c-a026-e3229c8a88ad



---

## ⌨️ 快捷键完整速查表

| 按键 | 功能说明 | 详细描述 |
| :--- | :--- | :--- |
| <kbd>ESC</kbd> | **退出程序** | 优雅释放 Stockfish 引擎后台线程并安全关闭程序 |
| <kbd>→</kbd> *(Right)* | **AI 自动化落子** | 穿透悬浮窗直接驱动底层窗口执行推荐走法 |
| <kbd>←</kbd> *(Left)* | **撤销走步** | 撤销上一步落子记录并回滚到上一局面 |
| <kbd>R</kbd> / <kbd>r</kbd> | **重置棋盘** | 将局面完全重置回标准开局状态 |
| <kbd>M</kbd> / <kbd>m</kbd> | **沙盒编辑模式** | 开启/关闭自由摆子模式（支持右键快速清除棋子） |
| <kbd>F</kbd> / <kbd>f</kbd> | **翻转棋盘** | 切换白方在下 / 黑方在下视角 |
| <kbd>T</kbd> / <kbd>t</kbd> | **切换走棋方** | 强制切换当前行动方（白棋回合 ↔ 黑棋回合） |
| **顶部状态栏拖拽** | **移动窗口** | 鼠标左键按住顶部栏拖动窗口至屏幕任意位置 |
| **右下角 ◢ 拖拽** | **无级缩放** | 按住右下角手柄调整棋盘大小以适配底层窗口 |
| **鼠标右键** | **移除棋子** | 仅在沙盒模式 (<kbd>M</kbd>) 下生效，点击移除该格棋子 |
| **状态栏透明度滑块** | **调节透明度** | 范围 25%–100%，实时生效；默认 88% |
| **AI棋力行** | **调整 AI 棋力** | 输入 ELO 后点应用；勾选无限制则关闭 UCI 棋力限力 |
| **选中 / 取消选中棋子** | **切换分析叠加层** | 未选棋子显示攻击风险层；选中当前走棋方棋子后显示落点收益层 |

---

## 📂 项目结构说明

```text
chess_H4ck/
├── logo.png                          # 项目 Logo 图片
├── logo.ico                          # Windows 窗口与打包图标
├── main.py                           # 控制台启动主入口 (含 DPI 感知设置)
├── main.pyw                          # 静默/无黑框启动主入口
├── config.py                         # 全局配置、主题色彩、尺寸常量与路径解析
├── requirements.txt                  # Python 依赖清单
├── requirements-build.txt            # 发布包构建依赖（PyInstaller）
├── build_release.ps1                 # 一键构建 onedir / onefile 发布包并计算 SHA-256
├── 启动辅助(无黑框).bat               # 便捷双击启动脚本 (Windows)
├── test_chess_assistant.py           # 棋盘/引擎/鼠标单元与集成测试
├── test_analysis.py                  # 攻击风险层与落点收益层纯逻辑测试
├── docs/                             # 本 fork 的功能预览截图
├── core/                             # 核心逻辑层
│   ├── board_state.py                # 棋盘状态机 (基于 python-chess, 支持沙盒与历史回滚)
│   ├── engine.py                     # Stockfish 引擎后台工作者 (UCI 棋力设置、主分析 + MultiPV 根着法评分)
│   ├── analysis.py                   # 攻击风险图、合法落点、候选评分分组/格式化 (纯 Python)
│   └── mouse_controller.py           # Win32 原生事件与穿透点击控制器
└── ui/                               # 用户界面层
    ├── app_window.py                 # 主窗口管理 (置顶、透明度、缩放、按键、沙盒开关、AI 棋力、线程安全事件桥)
    ├── board_canvas.py               # 棋盘画布 (叠层字形棋子、风险/收益徽章、增量拖拽、缩放合并重绘)
    └── status_bar.py                 # 顶部状态栏 (局势评估、最佳着法、AI棋力、透明度滑块、沙盒开关、层提示)
```

---

## ⚖️ 许可证与免责协议 (License)

本项目采用自定义 **Non-Commercial Educational License (非商业教育用途协议)**。

- 允许个人用于学习研究、学术探讨、本地单机残局拆解。
- **严禁用于任何商业营利、付费分发、商业服务集成。**
- **严禁用于任何线上竞技对战平台中的作弊行为。**
- 本项目按 "现状"（AS IS）提供，不提供任何明示或暗示的担保。

<div align="center">
  <sub>Made with ❤️ for Chess & Tech Enthusiasts · Powered by Stockfish Engine</sub>
</div>
