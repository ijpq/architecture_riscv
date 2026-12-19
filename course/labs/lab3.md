# Lab3：分支预测与推测执行

原题：[Spring 2023 Lab3](../originals/sp23/labs/lab3.pdf)。相关材料：L11–L16、HW3。本机使用 2022 课程的 BOOM 乱序处理器。

先区分两个问题：**方向预测**回答分支是否跳转，**目标预测**回答跳到哪里。阅读实验时还会用到寄存器重命名、ROB（重排序缓冲区）和推测执行。

**原题先做 BOOM 性能瓶颈分析，再从预测器与 Spectre 两道开放题中选一题。** 之前导读的 `boom-runtime` 只是环境自检，不能代替正式 benchmark 和原题的参数对照表。

| 原题章节 | 任务 | 本文位置 |
|---|---|---|
| 3.3 | 从最小配置出发，逐步增加 PRF、ROB、分支预测，比较七个程序 | 第 2 节 |
| 4.1 | 设计和评价自己的分支预测器 | 第 3 节 |
| 4.1.3 | 可选波形调试 | 第 3 节末尾 |
| 4.2 | 在指定课程环境中复现 Spectre | 第 4 节 |
| 5 | 实验反馈 | 报告收尾 |

原题服务器安装路径替换成本地 `edu_cs152/lab3`，无需删除前一个 Lab。

## 1. 可选：先确认处理器能运行并输出统计

在仓库根目录执行：

```bash
scripts/cs152-local/cs152 benchmarks lab3
scripts/cs152-local/cs152 build lab3 --config CS152SmallBoomConfig
scripts/cs152-local/cs152 run lab3 .local/checks/boom-runtime.riscv --config CS152SmallBoomConfig --preload
```

前两步分别编译测试程序、构建模拟器。第三步运行的是环境自检程序，不是需要你完成的预测器作业。

应看到 `CS152_BOOM_RUNTIME_PASS`，并有大于零的周期数和退休指令数。若只是找不到模拟器，先检查对应配置的 `build` 是否成功。

还可选择 `CS152BaselineBoomConfig` 和 `CS152SWPredBoomConfig`。切换配置时，先构建该配置，再运行；不要只改运行命令中的名字。

## 2. 指定任务：逐步改进 BOOM（原题 3.3）

编辑 `edu_cs152/lab3/generators/boom/src/main/scala/common/config-mixins.scala`，找到 `WithNCS152BaselineBooms`。原题按下面顺序测量，**每一行保留上一行已经增加的功能**：

| 设计点 | 整数物理寄存器数 PRF | ROB 项数 | 分支预测 |
|---|---|---|---|
| 最小配置 | 33 | 4 | 关闭 |
| 增加 PRF | 64 | 4 | 关闭 |
| 再增加 ROB | 64 | 16 | 关闭 |
| 再开启预测 | 64 | 16 | 按题设启用预测，RAS 为 8 项 |

对应参数是 `numIntPhysRegisters`、`numRobEntries`、`enableBranchPrediction`、`numRasEntries`，顶层配置是 `CS152BaselineBoomConfig`。这里 PRF 的变化不改变 ISA 的架构寄存器数量。不要把三次改进分别测成“其余全部恢复最小值”的独立实验。

原题最后一行称为 BTB/BHT/8-entry RAS；本地 2022 配置还组合了 `WithTAGELBPD`。记录实际预测器组成和参数，不能只改开关就声称与 sp23 模型完全一致。

每个设计点重建模拟器，然后运行：

```text
dhrystone、median、multiply、qsort、spmv、towers、vvadd
```

这些是 RV64 benchmark，不能直接拿 Lab1 重编的 RV32 程序替代。当前工具链带有这些程序，例如先运行一个：

```bash
source scripts/cs152-local/env.sh
scripts/cs152-local/cs152 build lab3 --config CS152BaselineBoomConfig
scripts/cs152-local/cs152 run lab3 \
  "$RISCV/riscv64-unknown-elf/share/riscv-tests/benchmarks/towers.riscv" \
  --config CS152BaselineBoomConfig --preload
```

把程序名替换为其他六个。`benchmarks lab3` 编译的是课程 open2 和本地自检程序，不等于重新编译上述整套工具链 benchmark。

读取各程序的周期、退休指令数，计算相同统计区间的 CPI。每次改参数前另存日志和配置；配置名不变时，新运行会覆盖旧日志。原题表中 Rocket 的 CPI 是指定参考数据，不能把本地不同二进制或不同模型的差值全归因于乱序执行。

### 怎样取得原题要求的预测统计

普通 `cs152 run` 不开启 `+verbose`。原题使用工程的 `make run-binary`，把详细输出保存成 `.out`，在其中查看预测统计。当前本地 make 会自动经过 `generators/boom/util/branch-processor.py`，在文件尾部汇总分支/JALR 的错误预测次数与比例；错误率与准确率不要混用。它不是 Lab1 的 Sodor trace，不使用 Lab1 的 `tracer.py`。

本地对应的单程序命令如下，仍需先核对选中的硬件参数：

```bash
source scripts/cs152-local/env.sh
make -C "$CS152_ROOT/edu_cs152/lab3/sims/verilator" -j8 \
  CONFIG=CS152BaselineBoomConfig \
  SBT_BIN="$CS152_ROOT/scripts/cs152-local/sbt" \
  SBT="$CS152_ROOT/scripts/cs152-local/sbt" \
  'VERILATOR=verilator --cc --exe --timing -Wno-fatal --max-num-width 1048576' \
  EXTRA_SIM_CXXFLAGS=-std=c++17 EXTRA_SIM_CC_FLAGS=-std=c++17 \
  run-binary \
  BINARY="$RISCV/riscv64-unknown-elf/share/riscv-tests/benchmarks/towers.riscv"
```

输出在该工程的 `output/chipyard.TestHarness.CS152BaselineBoomConfig/`，查看 `towers.log` 与 `towers.out`。这条详细运行命令按本地 Makefile 核对，未在本次文档修订中完成全套 benchmark 验证；如果模型没有输出所需统计，先检查打印配置，不把缺失值填成零或由 CPI 猜准确率。

最后回答：每一项改进缓解了什么瓶颈？单发射 BOOM 是否对每个程序都优于题中 Rocket？启用预测是否总有收益？整理表格，不只运行一次自检就结束。

## 3. 开放题 4.1：设计自己的分支预测器

使用 `CS152SWPredBoomConfig`，不是上一节的最小配置。原题提供 256 项两位饱和计数器作为起点，要求自己改进，比较 IPC、预测准确率和存储状态量。

主要编辑位置：

```text
edu_cs152/lab3/generators/boom/src/main/resources/csrc/predictor_sw.cc
edu_cs152/lab3/generators/boom/src/main/resources/csrc/btb_sw.cc
```

第一份是预测器接口，第二份涉及 BTB（分支目标缓冲区）。不要编辑 `generated-src/` 或 `target/` 中的副本，下一次构建会重新生成它们。

先阅读 `initialize_branch_predictor()`、`predict_branch()`、`update_branch()`。原题说明预测可能发生在后来被取消的路径上，而更新按程序顺序、非推测地进行；函数还可能在同一个周期被调用多次。先弄清接口，再选择算法。

动手前先回答：

- 一项预测记录保存什么？怎样从指令地址找到它？
- 初始预测是什么？什么时候根据实际执行结果更新？
- 不同分支落到同一个表项时，会怎样互相影响？
- 推测执行走错后，哪些状态需要恢复？

先用一段短分支序列手算预测变化，再跑程序对照。修改 C++ 或 Scala 后，重新执行相应配置的 `build`；`doctor` 中的旧运行记录不能替代这一步。

比较方案时固定程序和输入，记录预测准确率、周期和预测表大小。准确率提高不一定意味着总运行时间按同样比例降低，还要看错误预测发生的位置和代价。

用第 2 节的 benchmark 流程，将配置换成 `CS152SWPredBoomConfig`，先保存原预测器结果，再测自己的实现。报告应包含状态位数估算、参数对准确率的影响、好预测/难预测的模式，以及若做成硬件可能遇到的困难。

### 可选：原题 4.1.3 的波形调试

原工程提供 `debug`、`run-binary-debug`，后者把信号波形保存为 `.vcd`，可用 GTKWave 查看。需要时可将第 2 节 make 命令的配置改成 `CS152SWPredBoomConfig`、目标改为 `run-binary-debug`；首次会构建 debug 模拟器。层次路径以实际生成的模块为准，原题的 GUI/服务器路径不直接照搬。本次未实际验证 debug 构建，不将其列为已跑通检查。

## 4. 开放题 4.2：课程中的 Spectre 实验

这题与 4.1 二选一，使用 `CS152SmallBoomConfig`。原题顺序是：读 Spectre 背景 → 理解指定受害系统与 syscall 接口 → 研究缓存时序 → 在 `edu_cs152/lab3/lab/open2/spectre.c` 实现和测试 → 解释结果。完整输入约束、成功标准和报告要求见 4.2.1–4.2.5。

### 开始实现前，可先检查运行接口

下面的程序检查受害程序的合法调用，以及越界请求的拒绝：

```bash
scripts/cs152-local/cs152 run lab3 .local/checks/pk-victim.riscv --config CS152SmallBoomConfig --pk edu_cs152/lab3/lab/open2/pk-spectre
```

这里的 `--pk` 指定提供系统调用等支持的 proxy kernel。它与前面的裸机运行方式不同，不要同时加 `--preload`。

应看到：

```text
CS152_PK_VICTIM_PASS syscall=101 legal-bounds-and-rejection
```

这只说明运行接口检查通过，不表示攻击实验已经完成。课程中的 `spectre.c` 仍由你完成；仅让空 `main` 退出没有验证实验目标。按原题在自己的课程模拟器与指定受害程序中实验，并区分“架构上没有执行成功”和“缓存等微架构状态仍留下痕迹”。

## 学习后留下什么

指定部分保留 3.3 四个设计点的七程序数据与问题回答。开放部分只需深入所选的一题：预测器方向记录状态推演、方案比较和实现；Spectre 方向分别记录接口自检与自己实验的结果，解释架构效果和微架构痕迹的区别。最后补充第 5 部分反馈。

proxy kernel 的来源、构建与排错细节见[环境文档](../../docs/LOCAL_ENVIRONMENT.md#lab-3分支预测与-spectre)。
