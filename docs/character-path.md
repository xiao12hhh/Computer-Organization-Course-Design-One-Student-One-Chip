# 终端上的一个井号

从项目根目录运行以下命令，需要 Python 3、Pillow、Logisim-evolution 以及支持静态链接的 GCC/G++。将路径换成本机的可执行文件。测试只读取项目中的图片、串口记录和源文件，无需游戏 ROM。

```powershell
python tools/check_character_path.py --exe "D:\Logisim\logisim-evolution.exe"
```

[本次核对结果](evidence/character-path.json) 来自运行后生成的 `build/char-path/checks.json`。脚本使用断言检查结果，运行时请保留 Python 的断言功能。

## 一个字节的两种去向

- Logisim 中，依次执行 `lui x1,0x1`、`addi x2,x0,35`、`sb x2,0(x1)` 和 `lbu x3,0(x1)`。在初始状态和每条指令执行后对照 Python 模型核对 PC 和寄存器，最终 x3 为 0x23。
- 串口小测试执行前三条指令，将第一条改成 `lui x1,0x10000`。C 参考模型在 0x10000000 写入一个字节，调用从 NPC 源文件提取的 pmem_write，捕获到的输出为一个井号。此例单独检查指令语义和设备回调。RTL 程序的运行记录见[第 15–16 周](weeks15-16.md)。

## 图形与字符核对

[图形窗口](evidence/week16-nemu.png) 中的游戏区域从 (144,60) 开始，按原图的两倍显示。按原图每隔 4 列和 8 行取样，窗口坐标为 (144+8x,60+16y)。第 6 行第 11 列对应原图 (40,40)，RGB 为 (255,196,183)。按整数运算得到亮度 212，查表索引 7，选中井号。

将取样结果和[第 40 帧串口文本](evidence/week16-npc-frame.txt)逐位核对，保存的 1,919 个位置一致。第 29 行只保留 63 个字符，末列取样预测为空格，未计入实测。两张标题画面来自不同的执行环境。本次复核只覆盖留存的画面，不能推断其他帧或运行速度。
