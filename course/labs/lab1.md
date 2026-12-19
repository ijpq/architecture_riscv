# Lab1：运行流水线处理器，比较周期数

配合 [Spring 2023 Lab1 原题](../originals/sp23/labs/lab1.pdf)使用。相关知识是 L01–L05 和 HW1 中的流水线、数据依赖、旁路与分支。

**原题先用单阶段处理器运行 towers，再用 vvadd 学习指令 trace 分析。** 之前导读让你先运行三阶段 towers，只是本地入门示例；它不能代替原题的单阶段统计，也不应直接跳到 `mix.c`。

下面按原题顺序给出本地操作。所有命令均从 `/home/tangke/cs152` 执行。

| 原题章节 | 要做什么 | 本文位置 |
|---|---|---|
| 3.3.1–3.3.3 | 构建单阶段处理器、运行 towers，尝试其他配置 | 第 1–2 节 |
| 3.3.4 | 导出波形辅助硬件调试；原题明确为可选 | 第 3 节 |
| 3.4 | 从 vvadd 开始，统计七个 benchmark 的动态指令组成 | 第 4 节 |
| 3.5 | 用指令比例分析假设机器的 CPI 和性能 | 第 5 节 |
| 3.6 | 比较五阶段处理器开启/关闭旁路的结果 | 第 6 节 |
| 3.7 | 扩展 tracer，统计非零偏移的 load/store，评价设计 | 第 7 节 |
| 4.1–4.5 | 选择一道开放题；mix.c 只属于其中的 4.1 | 第 8 节 |
| 5 | 记录实验反馈 | 报告收尾 |

## 1. 先运行一个已有程序

### 第一步：编译测试程序

```bash
scripts/cs152-local/cs152 benchmarks lab1
```

这会编译 8 个已有测试程序，以及课程自定义程序 `mix`。生成的 RISC-V 可执行文件放在 `.local/benchmarks/lab1/`。其中 `towers.riscv` 是接下来要运行的程序；`.dump` 文件则是供阅读的反汇编文本。

看到 `EXIT 0` 和最后的 `Rebuilt editable RV32 benchmarks`，表示编译成功。旧 C 程序可能产生 warning，不能只因出现 warning 就判断失败。

### 第二步：构建单阶段处理器模拟器

```bash
scripts/cs152-local/cs152 build lab1 --config Sodor1StageConfig
```

`Sodor1StageConfig` 指定单阶段处理器。这一步构建的是运行测试程序的模拟器，不是再次编译 `towers`。如果显示 `Nothing to be done` 并以 `EXIT 0` 退出，可以继续下一步。

### 第三步：让模拟器执行 towers

```bash
scripts/cs152-local/cs152 run lab1 .local/benchmarks/lab1/towers.riscv --config Sodor1StageConfig
```

`run` 必须同时知道“哪个处理器”和“执行哪个程序”。所以不能只写 `run lab1`；报错中缺少的 `binary` 就是上面的程序路径。

运行正常结束后，关注：

- `mcycle`：程序报告的周期计数。
- `minstret`：程序报告的已退休指令计数，也就是已完成的指令数。
- 控制台给出的日志路径：保留它，后面比较配置时要用。

计算 CPI 时，要确保周期数与指令数统计的是同一段执行区间。主机运行模拟器花的秒数，不是处理器运行程序的时间。

如果已经按旧导读跑过三阶段 towers，那次运行仍然有效；现在补跑单阶段即可。不必先把所有环境检查跑齐。

## 2. 换处理器，运行同一个程序

先预测：单阶段、三阶段、五阶段执行相同程序，数据依赖和分支可能怎样影响周期数？然后运行：

```bash
scripts/cs152-local/cs152 build lab1 --config Sodor3StageConfig
scripts/cs152-local/cs152 run lab1 .local/benchmarks/lab1/towers.riscv --config Sodor3StageConfig

scripts/cs152-local/cs152 build lab1 --config Sodor5StageConfig
scripts/cs152-local/cs152 run lab1 .local/benchmarks/lab1/towers.riscv --config Sodor5StageConfig
```

把三种配置的周期数、指令数和日志整理到一起。比较时使用同一个可执行文件，避免把“编译出的程序变了”误认为“流水线造成了变化”。

这里测得的是模拟周期。没有各配置的真实时钟周期或合成时序数据，不能只用周期数断言哪种处理器实际运行得更快。

原题还列出 `Sodor2StageConfig` 和 `SodorUCodeConfig`，但本地核心环境检查只覆盖单/三/五阶段，不把未测试配置写成已验证。原题 3.6 注脚也明确：两阶段、三阶段不直接用于这份实验的指定分析。

## 3. 可选：导出波形调试（原题 3.3.4）

波形显示硬件信号随时间怎样变化，例如 PC、寄存器值、stall 和写使能。怀疑 RTL 的某根连线或某一拍控制有问题时，可以用它定位。**原题明确说明：完成 Lab1 不要求使用波形，可以先跳到下一节。**

这几个输出的用途不同：

| 文件 | 内容 | 查看方式 |
|---|---|---|
| `.log` | 程序输出，如 mcycle、minstret | 文本编辑器 |
| `.out` | 逐周期指令 trace：PC、指令、退休等信息 | 文本编辑器或 `tracer.py` |
| `.vcd` | 硬件信号波形 | GTKWave 等波形查看器 |
| `.dump` | 可执行文件的静态反汇编 | 文本编辑器；不表示指令实际执行过几次 |

普通 `cs152 run lab1 ...` 不开启逐周期 trace，也没有波形选项。下面使用原工程的 `make run-binary-debug`；它会构建带波形支持的 debug 模拟器，并运行 towers：

```bash
source scripts/cs152-local/env.sh
make -C "$CS152_ROOT/chipyard-cs152-sp23/sims/verilator" -j8 \
  CONFIG=Sodor1StageConfig \
  SBT_BIN="$CS152_ROOT/scripts/cs152-local/sbt" \
  SBT="$CS152_ROOT/scripts/cs152-local/sbt" \
  'VERILATOR=verilator --cc --exe --timing -Wno-fatal --max-num-width 1048576' \
  EXTRA_SIM_CXXFLAGS=-std=c++17 EXTRA_SIM_CC_FLAGS=-std=c++17 \
  run-binary-debug BINARY="$CS152_BUILT_BMARKS/towers.riscv"
```

这里 `source` 为直接调用 make 准备工具路径，`-C` 指定工程目录；sbt、Verilator 和 C++ 参数沿用本地构建兼容设置。`CS152_BUILT_BMARKS` 指向本地重编的程序目录。

默认波形位置为：

```text
chipyard-cs152-sp23/sims/verilator/output/chipyard.TestHarness.Sodor1StageConfig/towers.vcd
```

安装了 GTKWave 且有图形界面时，可以打开：

```bash
gtkwave chipyard-cs152-sp23/sims/verilator/output/chipyard.TestHarness.Sodor1StageConfig/towers.vcd
```

首次 debug 构建需要时间，波形文件也可能很大。以上命令根据本地 Makefile 的 `run-binary-debug` 规则整理；本次导读修订没有实际构建 debug 模拟器或验证 GTKWave。

## 4. 用 vvadd 学会指令 trace 分析（原题 3.4）

**这是运行 towers 后的下一项指定任务，不是先写 mix.c。** `vvadd` 是向量加法测试程序；这一步统计它实际执行的指令里，算术、访存、分支/跳转等各占多少。

要得到 `.out`，使用带 `+verbose` 的原工程 `run-binary` 目标。它不要求开启波形，也不需要 debug 模拟器：

```bash
source scripts/cs152-local/env.sh
make -C "$CS152_ROOT/chipyard-cs152-sp23/sims/verilator" -j8 \
  CONFIG=Sodor1StageConfig \
  SBT_BIN="$CS152_ROOT/scripts/cs152-local/sbt" \
  SBT="$CS152_ROOT/scripts/cs152-local/sbt" \
  'VERILATOR=verilator --cc --exe --timing -Wno-fatal --max-num-width 1048576' \
  EXTRA_SIM_CXXFLAGS=-std=c++17 EXTRA_SIM_CC_FLAGS=-std=c++17 \
  run-binary BINARY="$CS152_BUILT_BMARKS/vvadd.riscv"
```

先看 trace 中几行，再交给分析脚本：

```bash
less chipyard-cs152-sp23/sims/verilator/output/chipyard.TestHarness.Sodor1StageConfig/vvadd.out
python3 chipyard-cs152-sp23/generators/riscv-sodor/scripts/tracer.py \
  chipyard-cs152-sp23/sims/verilator/output/chipyard.TestHarness.Sodor1StageConfig/vvadd.out
```

`less` 按 `q` 退出。tracer 应输出 `Stats`、CPI、指令数及 `Instruction Breakdown`。若提示没有找到指令，检查是否误传了普通运行日志、`.dump`，或没有开启 trace。

随后把上述 `BINARY` 和 `.out` 文件名中的 `vvadd` 换成其他 benchmark，收集原题指定的七个程序：

```text
dhrystone、median、multiply、qsort、rsort、towers、vvadd
```

本地还编译了 `spmv`，但它不在原题 3.4 的这份七程序清单中。

将各类指令比例整理成表格或柱状图，再回答原题关于算术密集、内存访问和分支预测影响的提问。注意这是**动态执行次数**：循环中的一条指令执行一百次，就会计数一百次，不能只在 `.dump` 中数行。

本地 `tracer.py` 已保留早期非零偏移统计等修改，不是全新空白模板。使用前阅读它的统计范围：当前脚本从退休 PC 到达 `0x80000000` 开始累计；程序打印的计数器可能只统计另一个测量区间，两组数不能直接混算。原题展示的具体数字也不要求与本地重新编译的程序完全相同。

本次导读修订实际运行了单阶段 `vvadd` 并用现有 tracer 分析，确认能生成上述分类统计。脚本在较新 Python 下可能提示正则表达式的 `SyntaxWarning`，本次仍正常输出统计；这不等于已经审核了旧脚本中所有自定义分类的正确性。

## 5. 用指令比例分析假设机器（原题 3.5）

这一节使用上一节的分类结果做计算，不是要求你立即修改处理器。原题假定访存、整数算术和其他指令有不同的平均 CPI，要求计算各 benchmark 的总体 CPI，再比较访存加速及周期时间增加后的性能。

先明确每类指令比例，再按题设计算。性能判断同时考虑总周期和每周期时间，不能只看到 CPI 下降就断言更快。

## 6. 五阶段：比较有旁路与无旁路（原题 3.6）

打开：

```text
chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/consts.scala
```

先确认 `USE_FULL_BYPASSING = true`。按第 4 节的方法把 `CONFIG` 改为 `Sodor5StageConfig`，运行七个程序，并分析对应的 `output/chipyard.TestHarness.Sodor5StageConfig/*.out`。

保存结果后，将该参数改为 `false`，重新构建五阶段模拟器并重跑。无旁路时，控制器通过 stall 等待依赖解除；不是允许后续指令继续使用旧值。`true` 的完整旁路也仍可能有 load-use 停顿。

**切换参数前另存日志和统计表**：同配置、同程序的输出文件名不变，新运行会覆盖旧文件。比较 CPI 后，再按题设讨论完整旁路使周期时间增加 25% 时是否仍值得。实验完成后记录当前参数，避免后续实验误用无旁路配置。

## 7. 扩展 tracer，评价寻址方式变化（原题 3.7）

原题提出合并 EX 与 MEM、限制访存寻址方式的假设设计。你需要进一步统计非零偏移的 load/store，分析该设计需要额外执行多少指令，再给出建议。

要研究和修改的是：

```text
chipyard-cs152-sp23/generators/riscv-sodor/scripts/tracer.py
```

先检查已有修改是否满足题意，不覆盖以前的代码。这里可以对保存的 `.out` 重新分析，无需仅因改了统计脚本就重新模拟硬件。要区分“占所有指令的比例”和“占 load/store 的比例”，报告中写清分母。

## 8. 开放题：4.1–4.5 选择一道

原题第 4 部分明确写着 “Select one of the following questions per team”，即下面五题选一题，**不要求做完 4.1 再依次完成 4.2–4.5**。原课程将开放题计为实验成绩的 70%，并看重研究的复杂度和趣味性。自学时可以按兴趣选择，重点是提出问题、取得数据并解释结果。

| 题目 | 研究什么 | 是否需要实现硬件修改 |
|---|---|---|
| 4.1 Mix Manufacturing | C 写法怎样影响动态条件分支比例和 CPI | 否，修改 C 程序 |
| 4.2 Bypass Path Analysis | 去掉哪条旁路，对 CPI 的影响最小 | 是，修改旁路和停顿逻辑 |
| 4.3 自定义复杂指令 | 为一条新指令设计编码、微程序和测试 | 是，修改微码处理器 |
| 4.4 Processor Design | 提出流水线改进，用数据论证收益和代价 | 原题明确不要求实现 |
| 4.5 Your Own Idea | 自拟研究问题 | 根据选题确定 |

### 4.1：通过 C 程序提高条件分支比例

用不超过 15 行的 C 代码，尽量提高**条件分支执行次数 ÷ 其余指令执行次数**；无条件跳转不算题目要增加的 branch。

可编辑程序位于：

```text
chipyard-cs152-sp23/generators/riscv-sodor/test/custom-bmarks/mix.c
```

在 `mix.c` 中保留并继续自己的实验代码。**程序能编译、能退出，不代表已经完成实验。** 4.1 禁止内联汇编、调用块外函数和逗号运算符，要求程序终止，并有每行语句等限制，写之前应阅读原题完整要求。按题设使用 `-O0` 编译。

检查同目录生成的 `mix.dump`，看自己的 C 代码编译成了什么。不能用 tracer 合并的 `Branch/Jump` 比例直接代替本题要求的条件分支比例。

修改程序后重新编译，再运行：

```bash
scripts/cs152-local/cs152 benchmarks lab1
scripts/cs152-local/cs152 build lab1 --config Sodor5StageConfig
scripts/cs152-local/cs152 run lab1 .local/benchmarks/lab1/mix.riscv --config Sodor5StageConfig
```

4.1 要在完整旁路的五阶段处理器上统计。上面的 `run` 只用于普通运行；采集指令组成时，使用第 4 节的 trace 命令，将配置改为 `Sodor5StageConfig`、程序改为 `mix.riscv`。

报告中保留尝试过的思路、各版本的条件分支/非分支比例和 CPI、最终 C 代码，以及对应的反汇编片段。反汇编用于解释编译器生成了哪些指令；tracer 用于统计这些指令实际执行多少次。解释 CPI 的变化时，还要考虑跳转是否发生、数据依赖等因素，不能只归因于分支比例。

### 4.2：去掉哪条旁路，性能损失最小？

题设假定五阶段处理器的面积超出预算 3%，去掉一条旁路即可满足预算。你要比较去掉不同旁路后的 CPI，选择影响最小的一条。这里的面积收益是题设前提，不是要求你通过 CPI 推算面积。

从下面两个文件入手：

```text
chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/dpath.scala
chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/cpath.scala
```

建议按以下顺序进行：

1. 保存完整旁路配置的源码、各 benchmark 的结果，作为比较基准。
2. 阅读数据通路中的旁路选择逻辑，明确准备删除的路径把哪个阶段的结果送到哪个操作数输入。
3. 每次只去掉一种候选路径，同时修改相关 stall 逻辑：结果暂时取不到时，消费者必须等待，不能读到旧值。
4. 重新构建 `Sodor5StageConfig`。原题要求修改后的流水线通过全部汇编测试；只跑一个 benchmark 成功不足以证明正确。
5. 用相同的 benchmark 可执行文件和统计口径比较 CPI，另存各配置结果，避免覆盖。说明不同程序为什么受影响程度不同。

这和 3.6 的区别是：3.6 比较完整旁路与全部关闭旁路；4.2 要分析具体路径的价值。报告应给出 CPI 对照、删除哪条路径的结论，并在附录放修改过的 Chisel 代码片段。

### 4.3：设计并实现一条复杂指令

选择一条不同于 MOVN/MOVZ 的新指令，要求微程序中包含 **EZ/NZ 条件微分支，并至少使用一个内存操作数**。这题使用 `SodorUCodeConfig`，需要把 HW1 中的控制信号表落实为可运行的微程序。

主要工作及文件如下，路径均相对于 `chipyard-cs152-sp23/generators/riscv-sodor/`：

| 步骤 | 要做什么 | 文件 |
|---|---|---|
| 定义语义和编码 | 明确操作数、结果及分支条件，选择未占用的编码；优先检查 ISA 的 custom opcode 空间 | `src/main/scala/common/instructions.scala` |
| 写汇编测试 | 准备寄存器和内存，用 `.word` 编码新指令，并检查结果；参考 MOVN 测试 | `test/custom-tests/yourinst.S`、`movn.S` |
| 设计微程序 | 先画状态和控制信号表，再实现分派及各状态；参考已有 MOVN | `src/main/scala/rv32_ucode/microcode.scala` |
| 验证 | 编译测试、重新构建微码处理器、运行测试，并检查逐周期 trace | `SodorUCodeConfig` 的运行输出 |

测试应覆盖条件微分支的不同结果和指令定义中的边界情况。自定义编码尚未被通用模拟器识别时，不能用它在通用模拟器上的非法指令报错判断微程序实现失败。

原题提供了 `build-custom-test.sh` 和 `make CONFIG=SodorUCodeConfig run-binary` 的课程环境命令；本节没有验证它们在当前本地工具链下的完整运行流程。选做本题时，先核对脚本、工具路径和测试构建规则，再沿用本导读的本地构建参数，不能把五阶段模拟器的运行结果当作微码处理器的验证。

### 4.4：提出自己的流水线改进

为三阶段或五阶段处理器提出一种微架构修改，说明动机、成本和额外开销。**原题明确不要求实现这个处理器设计**，但需要尽量用数据支持判断。

可以按以下问题组织分析：

- 改动了数据通路或控制逻辑的什么部分？必要时画框图。
- 哪些指令受益，哪些指令可能变慢，为什么？
- 这些指令或相关指令序列在 benchmark 中出现多少次？已有统计不够时，扩展 `tracer.py`。
- 在明确的假设下，能减少多少周期？是否可能增加时钟周期、面积或控制复杂度？

将实测统计与假设设计的预测分开。如果没有实现和时序数据，应明确哪些性能结论依赖假定的周期时间。

### 4.5：自拟研究题目

原课程要求先和教师或助教确认研究价值及复杂度。自学时，先写清研究问题、比较基准、准备改动的内容、测量指标和完成标准，再开始实现。不要只把“尝试改一下处理器”作为目标。

无论选择哪道题，只要修改了处理器源码，就要重新构建对应配置，再运行测试。仅修改 C 程序则需重新编译程序；仅修改 tracer 的统计逻辑可以重新分析已有 trace。

## 9. 可选：检查完整的 Lab1 环境

```bash
scripts/cs152-local/cs152 doctor lab1
```

除了工具是否存在，它还检查下面六种组合是否有有效的运行记录：

| 处理器配置 | 测试程序 |
|---|---|
| `Sodor1StageConfig`：单阶段 | `towers`、`mix` |
| `Sodor3StageConfig`：三阶段 | `towers`、`mix` |
| `Sodor5StageConfig`：五阶段 | `towers`、`mix` |

例如你只运行了三阶段的 `towers`，其他组合还没有记录，整套检查就可能显示 `NOT READY`。这不表示刚才的 `towers` 失败。若提示 `changed artifact`，表示程序、模拟器或日志与上次记录不一致，需要重新运行相应组合。

这些记录是工具对预设测试的检查，不是六道作业，也不是对 `mix` 内容的评分。需要一次性检查所有组合时，再运行下面的循环：

```bash
for config in Sodor1StageConfig Sodor3StageConfig Sodor5StageConfig; do
  scripts/cs152-local/cs152 build lab1 --config "$config"
  for program in towers mix; do
    scripts/cs152-local/cs152 run lab1 ".local/benchmarks/lab1/$program.riscv" --config "$config"
  done
done
scripts/cs152-local/cs152 doctor lab1
```

## 报告中留下什么

- 3.4 的指令组成图表及分析，3.5 的假设机器 CPI/性能计算。
- 3.6 的旁路开关对照，3.7 的 tracer 修改与设计评价。
- 自己选择的一道开放题的代码、数据和解释，以及第 5 部分的实验反馈。

时序图与小程序可以帮助解释结果，但不能替代上述原题任务。不要把整份原始日志直接当成报告。

本地源码在 `chipyard-cs152-sp23`。这里重新编译的 8 个参考程序与原课程预编译包不完全相同；现代版本的 `mm` 需要原子扩展，未纳入这组 RV32I 编译。工具链版本、统计细节和环境排错见[环境说明](../../docs/LOCAL_ENVIRONMENT.md#lab-1流水线与可编辑程序)。
