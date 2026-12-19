# Worksheet 2.B：MINV 控制表测试

测试对象是[当前控制表的独立副本](minv-reviewed.md)，来自 2026-11-01 对话。只规范寄存器选择符号、补齐未使用的 Next State 为 `*`、移除空白占位行；没有修改有效控制值或 don’t-care。原始作业文件未覆盖。

## 怎样运行

在仓库根目录执行，无须安装额外依赖：

```bash
# 默认测试集：小范围组合、无符号边界、随机数组及等待时间
python3 scripts/cs152-local/check_hw01_minv.py

# 数组 [7,3,9]，每次访存等待两拍，查看逐拍执行
python3 scripts/cs152-local/check_hw01_minv.py --trace 7 3 9 --wait 2

# 更换独立表格；需要 State/PseudoCode 及全部控制列
python3 scripts/cs152-local/check_hw01_minv.py --table work/hw01/minv-reviewed.md

# MINV 的针对性检查，以及共享执行器的 MODULOM 回归
python3 -m unittest discover -s scripts/cs152-local -p 'test_hw01_*.py' -v
```

脚本入口：[check_hw01_minv.py](../../scripts/cs152-local/check_hw01_minv.py)。它复用 [handout 执行器](../../scripts/cs152-local/check_hw01_microcode.py)，读取控制字段来选择总线源、计算 ALU/zero、决定下一微地址，并在模拟时钟沿统一装入寄存器。PseudoCode 不参与执行；期望值独立由 Python `min()` 计算。

依据：[hw01.pdf 第 11–12 页](../../course/originals/sp23/homework/hw01.pdf)与 [handout 第 2–6、9 页](../../course/originals/sp23/handouts/hw01-handout.pdf)。

## 2026-11-01 结果

默认种子 152，**5,448 组 MINV 用例全部通过**：

- 2,340 组小范围组合：取值 `{0,1,0x7fffffff,0x80000000,0xffffffff}`，长度 1–4 的全部数组，各搭配三种 don’t-care/等待设置。
- 108 组边界用例：单元素、重复最小值、递增/递减、全零，以及低地址、跨 `0x80000000` 和高地址的数组。
- 3,000 组随机用例：长度 1–64，各次访存独立设置 0–8 拍等待，随机合法寄存器编号和 don’t-care。

检查内容：rd 最终等于无符号最小值，rs1 到达结束地址，其他 GPR 保持，取指后 PC 保持为下一指令地址，内存不变，数据读取覆盖全部元素且不越界，最后返回 FETCH0。当前程序重复读取首元素被允许，并在 trace 中记录。

**19 项 MINV 针对性检查通过**。其中包含故意改错 EZ/NZ、SLTU/SLT、步长、跳转目标、ldA、ldMA、访存等待、IR 和写回目标，确认检查能发现错误；也分别尝试地址比较中的 ldA/ldB、元素比较中的 ldB 为 0/1，验证这些 don’t-care 的使用。共享执行器的原 16 项 MODULOM 回归与 5,036 组 MODULOM 用例也通过。

`[7,3,9]` 的[逐拍输出](minv-trace-7-3-9.txt)显示：

- 有效最小值从 7 更新到 3，最后 rd=3。
- rs1 从 `0x2000` 走到 `0x200c`；数据读取地址为 `0x2000,0x2000,0x2004,0x2008`。
- 从 FETCH0 开始到再次返回 FETCH0，共 **47 个模拟周期**，包含五次访存（一次取指、四次数据读取）各等待两拍。
- trace 中 A/B/MA 是该周期时钟沿之前的值，`Reg[...]<-...` 表示本周期末写入。等待期间使能有效的目标仍会装入；无效读取数据不默认设为零。

## 测试范围与已确认的反例

通过用例使用不同的非零 rs1/rs2/rd，非空、4 B 对齐、地址不回绕的数组，并沿用当前伪代码的半开区间 `[Reg[rs1], Reg[rs2])`。前提是 rs1 可以推进，rd 不覆盖两个指针。

以下命令用于复现限制，预期返回失败：

```bash
python3 scripts/cs152-local/check_hw01_minv.py --trace 7 3 9 --wait 0 --alias rd=rs1
python3 scripts/cs152-local/check_hw01_minv.py --trace 7 3 9 --wait 0 --alias rd=rs2
python3 scripts/cs152-local/check_hw01_minv.py --trace 7 3 9 --wait 0 --alias rs1=x0
```

- `rd=rs1`：初始化最小值为 7，覆盖指针，随后尝试读取地址 `0x7`。
- `rd=rs2`：结束地址被 7 覆盖，提前退出，错误得到 7 而不是 3。
- `rs1=x0`：无法写回推进后的地址，达到模拟步数上限仍未退出。

题干没有明确排除目的/源寄存器重合，因此这些是当前实现的边界，不应把通过结果扩大为支持所有寄存器组合。

## 模型能证明到哪一步

每次测试为每个 ROM 表项的 `*` 选定一次合法值，重复访问时保持固定。除随机取值外，也检查全 0/全 1 控制位；未驱动总线和未完成读取使用无效随机值。等待期间要求请求、MA 和 store 数据保持，读值在响应完成拍有效。

这是 handout 行为模型，未运行 Sodor RTL，也未验证新增 opcode 的真实译码；D 直接分派到 MINV0。结果说明这张表通过了所列输入和控制组合，不能代替所有 32 位数组及所有 `*` 组合的形式化证明，也不解决 Pure ROM 的反馈/采样问题。尚未进行题目要求的最少周期优化。
