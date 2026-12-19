# HW1 微码表的代码检查

本页记录 Worksheet 2.A（MODULOM）；Worksheet 2.B（MINV）的命令、结果与边界见 [MINV 测试说明](MINV.md)。

测试对象：[对话中已修正的表格副本](modulom-reviewed.md)。测试使用独立副本，不自动覆盖或验证 `course/originals/sp23/homework/hw01.md` 中后来修改的答案；检查自己的版本时应显式指定表格。

从仓库根目录运行，无须额外安装依赖：

```bash
# 小范围穷举、32 位边界、随机输入、不同等待时间和 don't-care 取值
python3 scripts/cs152-local/check_hw01_microcode.py

# 逐拍查看 17 % 5，每次访存有两拍 busy=1
python3 scripts/cs152-local/check_hw01_microcode.py --trace 17 5 --wait 2

# 检查修改后的独立表格（列名与示例一致）
python3 scripts/cs152-local/check_hw01_microcode.py --table work/hw01/modulom-reviewed.md

# 故意引入错误，确认模拟器能发现它们
python3 -m unittest discover -s scripts/cs152-local -p 'test_hw01_microcode.py' -v
```

模型依据为 [handout 第 2–6、9 页](../../course/originals/sp23/handouts/hw01-handout.pdf)及[题目第 8 页](../../course/originals/sp23/homework/hw01.pdf)。模拟器读取控制字段，计算总线来源、ALU 结果和 µPC 后继，然后在模拟时钟沿统一装入寄存器；PseudoCode 不参与执行。输出的寄存器值是本拍装入前的值，十六进制显示。

检查包括余数与 Python `%` 一致、GPR 不变、取指后 PC 保持、无额外访存、只写回最终余数、返回 FETCH0、单总线无多源驱动、等待期间地址和写入数据稳定。测试覆盖目的地址与源地址重叠，以及源寄存器重合。

每次运行先为每个 `*` 选择合法值，作为固定 ROM 内容；再次经过同一行时不重新选择。测试使用全 0/全 1 控制位和随机组合，不把 `*` 自动当成 0。无驱动总线、未完成读取的数据取随机值，检验对无效数据的误用。

内存模型假定请求保持到完成，Busy 表示尚未完成；读数据只在完成拍保证有效，写入在完成拍提交。它不验证 Pure ROM 反馈、电气延迟或真实存储器协议。`D` 直接把测试指令分派到 MODULOM0，未实现真实新增 opcode 的硬件译码。Sodor 源码用于对照控制规则，没有修改或运行 RTL。

测试通过是这些输入、等待时间和 `*` 组合下的证据，不是所有 32 位输入的形式化证明。除数限定为非零；题目提供的重复减法算法遇到除数 0 不会结束。极大的商会触发步数上限，不能据此断言表格错误。

## 2026-10-31 验证结果

- 默认种子 152：5,036 组用例通过（2,976 组小范围输入及等待/控制位组合、48 组边界用例、12 组地址/寄存器重合用例、2,000 组随机用例）。
- 16 项模拟器回归检查通过，包括故意使用 SLT、反转微分支条件、误写 GPR/PC、漏设 COPY_A、等待期间改变地址或写入数据、提前返回 FETCH0。
- `--trace 17 5 --wait 2`：余数为 2，从取指到返回 FETCH0 共 25 拍。每次访存设定两拍 Busy；这不是对真实硬件周期数的测量。
