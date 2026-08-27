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
  感谢 Python Stockfish 引擎 UCI 封装库。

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
- **Python 版本**：Python 3.8 或更高版本
- **硬件支持**：支持 AVX2 指令集的 CPU（主流现代 64 位 CPU 均支持）

---

## 🚀 安装与启动教程

### 方法一：从源码直接运行（推荐开发者）

1. **克隆或下载本仓库**：
   ```bash
   git clone https://github.com/LinHouYu/chess_H4ck_Windows.git
   cd chess_H4ck_Windows
   ```

2. **安装依赖库**：
   ```bash
   pip install -r requirements.txt
   ```

3. **启动程序**：
   - **控制台调试模式（带终端输出日志）**：
     ```bash
     python main.py
     ```
   - **静默后台模式（无黑框控制台）**：
     ```bash
     pythonw main.pyw
     ```
     或者直接双击运行项目根目录下的 **`启动辅助(无黑框).bat`**。

---

### 方法二：运行打包后的可执行程序 (.exe)

如果你已经使用 PyInstaller 打包生成了二进制文件，可直接运行：
- 双击运行 `dist/ChessAssistant/ChessAssistant.exe` 即可启动。

> **自行打包命令**：
> ```bash
> pyinstaller ChessAssistant.spec
> ```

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
  - **左侧**：显示当前局势胜率评估值（例如 `+1.85` 表示白优，`-2.40` 表示黑优，`#3` 表示 3 步内必杀）。
  - **中间**：显示当前最佳着法（如 `e2 -> e4`）。
  - **右侧**：当前行动方状态与最近操作提示。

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
├── 启动辅助(无黑框).bat               # 便捷双击启动脚本 (Windows)
├── ChessAssistant.spec               # PyInstaller 打包配置文件
├── core/                             # 核心逻辑层
│   ├── board_state.py                # 棋盘状态机 (基于 python-chess, 支持沙盒与历史回滚)
│   ├── engine.py                     # Stockfish 引擎多线程后台工作者 (异步队列计算)
│   └── mouse_controller.py           # Win32 原生事件与穿透点击控制器
└── ui/                               # 用户界面层
    ├── app_window.py                 # 主窗口管理 (置顶、透明度、缩放、按键事件分发)
    ├── board_canvas.py               # 棋盘画布 (网格渲染、高亮、拖拽、箭头指示器)
    └── status_bar.py                 # 顶部状态栏 (局势评估、最佳着法、快捷键反馈)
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
