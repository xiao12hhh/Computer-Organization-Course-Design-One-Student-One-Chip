# 计算机组成原理课程设计 · 一生一芯

从数字电路、指令执行到设备输入输出，记录一台简化计算机如何运行程序。

本仓库归档 2026 年秋季课程第 1～16 周的实验电路、Verilog/C 实现、测试脚本、运行记录与答辩材料，重点展示第 9～16 周的处理器、调试器和应用运行过程。

**进度更新：2026 年 12 月 1 日。** 已完成第 1～16 周本地参考实现和阶段验证，目前正在亲手复现实验、学习代码原理，准备 12 月底的答辩。具体答辩与验收安排以教师通知为准。

[学习进度](#学习进度) · [各周实验](#各周实验与源码) · [运行演示](#运行演示) · [验证记录](#验证记录) · [报告与答辩](#报告与答辩)

## 项目要解决什么问题

课程围绕“程序怎样在计算机上执行”展开：

1. 用门电路、选择器、寄存器和 ALU 完成运算并保存状态。
2. 由 PC 指定指令位置，经过取指、译码、执行和写回，让处理器逐条运行程序。
3. 用 NEMU 的单步执行、表达式求值和监视点观察状态变化、定位错误。
4. 通过 AM 运行环境及串口、时钟、键盘和显存接口，让程序产生可见输出。
5. 使用测试程序和 LiteNES 应用，检查多条指令与设备组合运行的效果。

工程中有两类处理器实现。**RTL minirv** 使用 Verilog 描述硬件，经 Verilator 仿真，直接支持八条指令和 16 个寄存器。**NEMU** 使用 C 模拟指令执行，已接入 RV32 整数运算与 M 扩展执行核心，使用 32 个寄存器。两者的支持范围和测试记录分别见各阶段文档。

## 学习进度

### 工程与材料

- [x] 配置 Ubuntu、Verilator、NVBoard、GTKWave 和交叉编译环境。
- [x] 归档第 1～8 周基础电路、状态机、sCPU 与两指令 minirv 参考实验。
- [x] 完成第 9～12 周显示、移位、键盘、八指令 minirv 和 NEMU 调试器的本地实现。
- [x] 完成第 13～14 周监视点、RV32 执行核心、AM 与 klib 的本地实现。
- [x] 完成第 15～16 周 RTL minirv、设备接口与 LiteNES 阶段验证。
- [x] 整理报告初稿、约五分钟答辩讲稿及演示资料。
- [ ] 按学校题面和要求完成 OJ／在线验收。
- [ ] 完成个人原理复习、独立修改练习和答辩演练。
- [ ] 根据教师模板完善报告、个人心得与实际答辩记录。

### 当前亲手学习记录

- 已在 Logisim 中搭建异或电路和半加器，观察和位与进位随输入变化。
- 已打开第 11 周 NVBoard CPU 演示，观察求和结果 55，并进行复位和手动单步操作。
- 正在理解 PC、寄存器、加法与循环跳转，并学习区分 LED 中的 PC 位和累计结果位。
- 接下来重点复现第 9～16 周实验，通过“预测结果 → 操作 → 观察 → 解释”补充个人记录。

上述学习情况依据实际操作反馈记录。各阶段的源码、截图、测试证据与历史进展见[学习进度日志](docs/progress.md)。

## 各周实验与源码

### 第 1～8 周 · 数字电路与处理器基础

包括译码器、编码器、全加器、选择器、ALU、求和状态机、简单 sCPU、两指令 minirv，以及 HDLBits 本地练习与 NVBoard 演示。

电路位于 [logisim/](logisim/)，硬件模块位于 [rtl/](rtl/)，练习位于 [hdlbits/](hdlbits/)。运行方法与验证范围见[前八周实验说明](docs/weeks01-08.md)。

### 第 9 周 · 显示、移位、状态机与键盘

实现可切换进制的七段显示、计数器、移位寄存器、桶形移位器、LFSR、连续相同位检测状态机，以及 PS/2 键盘扫描码和 ASCII 显示。

入口电路包括 [radix_display.circ](logisim/radix_display.circ) 与 [radix_counter.circ](logisim/radix_counter.circ)，虚拟板集成位于 [nvboard-labs/](nvboard-labs/)。

### 第 10～11 周 · minirv 与 RTL sCPU

- **Logisim minirv** 支持 `add / addi / lui / lw / lbu / sw / sb / jalr`，包含寄存器、指令 ROM、数据 RAM 和数据通路，并验证官方 `mem/sum` 程序。
- **RTL sCPU** 支持 `add / li / bner0` 和本地输出扩展，通过 Verilator 与 NVBoard 演示 `1+2+…+10=55`，可手动单步观察 PC 和累计结果。

对应源码为 [minirv_full.circ](logisim/minirv_full.circ)、[scpu_io.sv](rtl/scpu_io.sv) 与 [npc/](npc/)。第 9～12 周的操作步骤见[阶段实验说明](docs/weeks09-12.md)。

### 第 12～13 周 · NEMU 调试器与监视点

在课程 NEMU 框架中实现单步执行、寄存器查看、内存查看、表达式求值和监视点。监视点保存表达式旧值，在执行指令后检查变化并暂停。

常用命令包括 `si`、`info r`、`x`、`p`、`w`、`info w` 和 `d`。实现、安装脚本与测试位于 [pa1/](pa1/)。

### 第 14 周 · RV32 执行核心、AM 与 klib

实现整数算术、逻辑、移位、分支跳转、访存与 M 扩展运算，接入 NEMU。配置交叉编译、启动代码与运行环境，补齐字符串、内存和格式化输出函数，使 C 程序能够在模拟器中运行。

源码位于 [pa2/](pa2/)，原理、复现方法和边界说明见[第 13～14 周说明](docs/weeks13-14.md)。

### 第 15～16 周 · RTL minirv、设备与应用

在 [npc/minirv/](npc/minirv/) 中实现八指令 RTL CPU，通过 DPI-C 连接仿真内存、设备与退出处理。完善串口、时钟以及 NEMU 的键盘、显存链路，运行 AM 测试和 LiteNES。

完整的运行与验收范围见[第 15～16 周说明](docs/weeks15-16.md)。

## 应用演示

下图为已记录的 NEMU 图形版运行画面。

![LiteNES 在 RISC-V NEMU 上运行的历史截图](docs/evidence/week16-nemu.png)

LiteNES 模拟 NES 游戏机，读取游戏数据并生成画面。本项目的 RISC-V 处理器执行编译后的 LiteNES 程序，再由 LiteNES 模拟游戏指令。

仓库提供三个演示入口：

- **Week16-Mario-Characters**：LiteNES 经 minirv 编译与转译，在 RTL NPC 上输出字符画。该版本速度较慢，当前没有键盘控制。
- **Week16-Mario-NEMU**：LiteNES 编译为 RISC-V 程序，在 NEMU 上运行，通过模拟键盘和显存交互。
- **Week16-Mario-Fast**：同源 LiteNES 编译为 Ubuntu 原生程序，供流畅试玩。性能记录按 native 路径单独统计，课程 CPU 验证使用前两条路径。

历史测试中，NEMU 图形版从约 5 提高到约 6 个 NES 模拟帧／秒，native 试玩接近正常速度。测试条件、画面哈希比较和模拟帧与绘制帧的区别见[性能分析记录](docs/game-performance.md)。

## 运行演示

以下命令适用于**已经配置并生成所需程序的 Ubuntu 虚拟机**。本机工程目录为 `~/course-week8-work`，环境说明与新环境依赖见[环境记录](docs/environment.md)、[第 13～14 周环境复现](docs/weeks13-14.md)及[第 15～16 周说明](docs/weeks15-16.md)。

### 观察 CPU 求和

```bash
cd ~/course-week8-work
bash tools/run-lab.sh 11
```

关闭 SW0 后，按 L 复位、按 C 单步。数码管第 5 位显示 PC，第 3～2 位显示结果的十六进制，第 1～0 位在执行输出指令后显示十进制结果。LED 11～8 显示 PC，LED 7～0 显示累计和 R2。

### 使用 NEMU 调试器

```bash
cd ~/course-week8-work
source pa2/env.sh
~/course-nemu/build/riscv32-nemu-interpreter
```

进入 `(nemu)` 提示符后，逐行执行：

```text
info r
p $pc
si
p $pc
p 1 + 2 * 3
q
```

先查看 PC，再单步执行一条指令，最后再次查看 PC。寄存器和 PC 的变化取决于当前加载的程序。

### 运行应用

以下命令每次选择一条运行：

```bash
cd ~/course-week8-work
bash tools/run-week16.sh graphics   # NEMU 图形版
bash tools/run-week16.sh char       # RTL 字符版
bash tools/run-week16.sh fast       # Ubuntu 原生试玩版
```

图形版先点击游戏窗口取得焦点，按 I 开始，WASD 控制方向，J/K 控制动作。关闭图形窗口退出，字符版使用 Ctrl+C 退出。

## 验证记录

以下为仓库已有阶段测试的结果，本次 README 整理沿用历史证据：

- **基础电路与 CPU**：组合逻辑向量、求和状态轨迹、Logisim 数据通路及 Verilator 测试已完成，详见[本地测试记录](docs/test-results.md)。
- **表达式与监视点**：覆盖运算优先级、随机表达式、短路求值、非法输入，以及监视点创建、触发、删除、复用和结束状态。
- **RV32 与 klib**：38,602 例指令参考校验、9,080 例库函数对照通过，详情见[第 13～14 周说明](docs/weeks13-14.md)。
- **AM CPU 测试**：36 个程序符合预期，其中 35 个正常结束，`wrong` 作为负例正确报告 BAD TRAP。
- **RTL minirv**：官方 `mem/sum`、36 个 AM CPU 测试和 38 个 RV32I 转译测试完成验证，包含逐指令状态对照。转译测试按八指令处理器的执行范围统计。
- **设备与应用**：串口、时间、键盘和显存测试完成；RTL 字符版完成 40 个 NES 模拟帧，NEMU 图形版完成 120 帧。记录见[第 15～16 周说明](docs/weeks15-16.md)及 [docs/evidence/](docs/evidence/)。

已配置环境中，可按阶段复测：

```bash
cd ~/course-week8-work
make test                       # 基础实验、第 9／11 周和 PA1 单元测试
make test-week13 test-week14     # 监视点、RV32 与 AM
make test-week15                 # RTL minirv
make test-week16                 # 设备与应用，字符游戏测试耗时较长
```

第 10 周 Logisim 官方程序测试单独运行，具体命令见[第 9～12 周说明](docs/weeks09-12.md)。

## 报告与答辩

- [报告与答辩材料入口](reports/README.md)：可编辑 Word 文件、文本源文件及使用说明。
- [课程设计报告正文](reports/course-report.md)：设计过程、实现、验证与问题分析。
- [答辩讲稿与准备](reports/defense-guide.md)：约五分钟讲稿、现场演示、常见追问和独立练习。
- [第 9～12 周补学路线](docs/study-weeks09-12.md)、[第 13～14 周补学清单](docs/study-weeks13-14.md)、[第 15～16 周补学路线](docs/study-weeks15-16.md)。
- [PA1 参考解答](docs/pa1-answers.md)与[PA2 参考解答](docs/pa2-answers.md)。

当前以第 9～16 周为复习重点，逐步补齐指令执行、调试器、设备接口和应用运行的解释能力。报告中的个人心得与答辩记录随实际学习和答辩补充。

## 代码来源与完成范围

本项目使用课程框架及 NEMU、Abstract Machine、am-kernels、NVBoard 等上游项目。电路、代码、测试和资料整理包含 AI 辅助，个人学习进度按亲手操作与理解情况持续记录。固定上游版本和安装方法见各阶段文档。

当前成果为本地参考实现与验证。学校 OJ／HDLBits 在线验收仍待完成，教师另行发布的接口和评分要求需继续核对。RTL 的功能范围为文中所列八条指令，完整特权异常、CSR 和分页等功能尚未实现。

仓库归档源码、文档与必要验证证据；虚拟机、安装包、密钥、编译产物和游戏 ROM 不纳入版本管理。每次有意义的修改和学习记录，经检查后提交，并在同步成功后提供提交记录。
