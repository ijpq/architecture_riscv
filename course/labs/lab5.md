# Lab5：让多个核共同完成计算

原题：[Spring 2023 Lab5](../originals/sp23/labs/lab5.pdf)。相关材料：L21–L23、HW5。本机使用 2021/2022 课程源码。

先分清缓存一致性（coherence）、内存一致性模型（consistency）与程序同步。缓存协议保证的事情，不能替代程序中的锁或其他同步。

**原题指定部分从双核 MSI 开始，然后换 MI，最后优化 vvadd。** 单核、MESI 可以补充比较，但不是原题主线；之前导读把环境测试顺序当成了学习顺序。

| 原题章节 | 任务 | 本文位置 |
|---|---|---|
| 2.3 | 多线程环境、同步和裸机编程注意事项 | 第 1 节及原题 |
| 3.3 | MSI 双核运行 naive vvadd | 第 2 节 |
| 3.4 | MI 双核运行同一程序 | 第 2 节 |
| 3.5 | 优化 vvadd，在两种协议下验证 | 第 3 节 |
| 4 | 优化多线程矩阵乘，在两种协议下验证 | 第 4 节，开放部分 |
| 3.5.2 | 功能调试与双核 trace | 第 5 节 |
| 5 | 反馈 | 学习收尾 |

## 1. 先确认程序中的参与线程数

本实验的程序需要在编译时指定参与的 hart 数。hart 指硬件线程；这里的配置按一个或两个 hart 使用。程序和模拟器必须匹配，否则程序可能一直等待并不存在的另一个参与者。

在仓库根目录编译双核程序：

```bash
scripts/cs152-local/cs152 benchmarks lab5 --harts 2
```

生成的文件在 `.local/benchmarks/lab5-p2/`。若以后选择做单核对照，要用 `--harts 1` 重编，使用 `p1` 目录与 `Lab5RocketConfig`。工具检查程序中的 `NHARTS`，不要把双核程序直接交给单核配置。

原题 2.3 还要求理解每个 hart 的栈、共享内存和同步接口。先阅读 `edu_cs152/lab5/lab/common/` 与程序的 main 文件，再改并行代码；不要假设有普通 Linux 线程库或无限栈空间。`printf` 调试要协调输出，不能让交错的输出误导判断。

## 2. 先测 naive vvadd：MSI → MI（原题 3.3–3.4）

先使用 MSI：

```bash
scripts/cs152-local/cs152 build lab5 --config Lab5MSIDualRocketConfig
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-vvadd-naive.riscv --config Lab5MSIDualRocketConfig
```

再用 MI 运行同一个双核程序：

```bash
scripts/cs152-local/cs152 build lab5 --config Lab5MIDualRocketConfig
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-vvadd-naive.riscv --config Lab5MIDualRocketConfig
```

`vvadd` 做向量加法。阅读 `edu_cs152/lab5/lab/mt-vvadd-naive/` 的三个部分：`dataset.h` 给输入和预期结果，`mt-vvadd_main.c` 负责运行和校验，`mt-vvadd_naive.c` 是待分析的算法。先检查计算结果，再记录 `vvadd_naive` 输出的 cycles、cycles/iter、CPI。

分别保存 MSI 和 MI 的 naive 结果，作为优化前对照。原题给出的示例周期不是本机必然得到的答案；数据、编译器和源码版本都应记录。

## 3. 优化 vvadd，并在两种协议下运行（原题 3.5）

编辑 `edu_cs152/lab5/lab/mt-vvadd-opt/mt-vvadd_opt.c` 的 `vvadd_opt()`。先看清工作怎样分配，再改变代码。

读程序时先标出：

- 每个 hart 负责哪些元素或矩阵区域？
- 哪些数据共享？每个输出位置由谁写入？
- 哪些地方必须等其他 hart 完成？
- 输入大小不能均分时，最后一部分由谁处理？

仓库中的 `opt` 文件保留了你以前的修改，不一定是空白模板，也不能据此认定正确。先保存现有差异，再一次只改一项。改程序后重新执行对应 `--harts` 的 `benchmarks`，再运行检查。

```bash
scripts/cs152-local/cs152 benchmarks lab5 --harts 2
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-vvadd-opt.riscv --config Lab5MSIDualRocketConfig
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-vvadd-opt.riscv --config Lab5MIDualRocketConfig
```

填一个“naive/opt × MSI/MI”对照表，先确认四种组合都正确，再解释周期变化。原题提到约达到 naive MSI 的 60% cycles/iter，属于原环境的优化参考，不能将其当成本地通用通过阈值。

原题 3.5.1 提交的是这一个优化 C 文件，不要求指定部分书面报告。自学仍建议保存测试结果；不要把额外修改主程序、缩小数据集等操作混入正式对照。

## 4. 开放部分：优化矩阵乘（原题第 4 节）

这份 Lab 的开放部分是矩阵乘任务，不是像 Lab2/3 一样给多道题任选。先测 `mt-matmul-naive` 在 MSI、MI 下的性能，然后编辑 `edu_cs152/lab5/lab/mt-matmul-opt/mt-matmul_opt.c` 中的 `matmul_opt()`：

```bash
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-matmul-naive.riscv --config Lab5MSIDualRocketConfig
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-matmul-naive.riscv --config Lab5MIDualRocketConfig
# 修改 matmul_opt 后重新编译
scripts/cs152-local/cs152 benchmarks lab5 --harts 2
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-matmul-opt.riscv --config Lab5MSIDualRocketConfig
scripts/cs152-local/cs152 run lab5 .local/benchmarks/lab5-p2/mt-matmul-opt.riscv --config Lab5MIDualRocketConfig
```

按原题检查矩阵大小、工作分配与校验范围。循环变换、寄存器复用、共享数据访问和同步都可能影响结果；一次只改一项，并保留没有变快的尝试。原题分别评价 MI/MSI 的表现，不要只挑更好的一种。

两项优化的原提交入口是 `lab/Makefile` 中 `zip-vvadd`、`zip-matmul`，分别只收集对应的优化 C 文件。本地测试不能冒充官方评分器；原题允许矩阵乘额外提交优化思路说明，具体要求见 4.1。

## 5. 调试、附加对照与限制

若结果不匹配，先用小输入检查边界、每个输出由谁写、同步点是否正确，再恢复原题数据验证。

普通 Spike 可以用于功能检查，不能替代这些 RTL 配置的协议性能测量。一次运行正确也不证明所有线程执行顺序都正确。

原题 3.5.2 使用 `spike -p2` 做功能调试，并通过带 `C0:`、`C1:` 的逐周期 trace 看两个核。当前运行库需要显式 ISA 选项，可参考 `edu_cs152/lab5/lab/Makefile` 的 `RISCV_SIM`；不要把 Spike 打印的周期当作真实双核性能。普通 `cs152 run` 不自动生成原题的 `.riscv.out` trace，需要时另按本地工程的详细输出规则运行，本次未验证该调试路径。

MESI（`Lab5MESIDualRocketConfig`）和单核（`Lab5RocketConfig`）可以作为额外对照，先构建对应模拟器并匹配 hart 数；它们不代替原题的 MSI/MI 结果。

还要区分伪共享和数据竞争：两个核写不同变量，但变量落在同一缓存行中，可能反复触发一致性通信、拖慢运行；这不等于两个核错误地同时更新同一个变量。

## 学习后留下什么

- 一张工作分配图，说明为什么每个输出都能得到正确计算。
- vvadd、matmul 各自的 naive/opt × MSI/MI 周期比较，写清输入和统计范围；单核/MESI 另标为附加对照。
- 一次改变布局或任务分配的尝试，包括没有变快的结果及解释。
- 对串行部分、同步等待、工作量不均与带宽的分析。

上述记录用于自学复查，不额外增加原题的书面提交要求。最后按第 5 部分记录反馈。已有环境测试只覆盖代表性程序，不覆盖所有 `opt` 修改或输入；本次导读修订也没有改动或重新验证你的优化代码。运行库兼容处理、计数器和排错细节见[环境文档](../../docs/LOCAL_ENVIRONMENT.md#lab-5多核与一致性)。
