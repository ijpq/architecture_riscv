# Lab2：观察访问方式怎样影响缓存

原题：[Spring 2023 Lab2](../originals/sp23/labs/lab2.pdf)。相关材料：L06–L10、HW2。本机运行的是 2022 课程源码，请使用这里的配置名和路径。

**指定任务围绕同一个矩阵转置程序展开；Mystery、预取、替换策略是后面的开放题，选一条深入研究。** 之前导读从转置直接跳到 Mystery，漏掉了中间几项指定任务。以下按原题顺序说明，命令均在仓库根目录执行。

| 原题章节 | 任务 | 本文位置 |
|---|---|---|
| 3.3 | 测量 naive 转置，解释缓存缺失 | 第 1 节 |
| 3.4 | 改成 B×B 分块，比较不同 B | 第 2 节 |
| 3.5 | 保持容量不变，改变 L1D 相联度 | 第 3 节 |
| 3.6 | 恢复原 L1，加入 L2 与第二层分块 | 第 4 节 |
| 4.1 | 用程序测量、推断缓存参数 | 第 5 节，开放题之一 |
| 4.2 | 实现自己的预取器并评价 | 第 6 节，开放题之一 |
| 4.3 | 修改缓存模拟器的替换策略，加入 victim cache | 第 7 节，依赖额外授权材料 |
| 5 | 实验反馈 | 报告收尾 |

原题 3.2 的服务器安装、删除旧 Lab 和重新克隆步骤不适用于这个已恢复的工作区；本机准备方式见[环境文档](../../docs/LOCAL_ENVIRONMENT.md)。

## 1. 先跑通矩阵转置

```bash
# 编译测试程序
scripts/cs152-local/cs152 benchmarks lab2
# 构建处理器模拟器
scripts/cs152-local/cs152 build lab2 --config CS152RocketConfig
# 在模拟器上执行转置程序
scripts/cs152-local/cs152 run lab2 edu_cs152/lab2/lab/directed/transpose.riscv --config CS152RocketConfig --preload
```

`--preload` 让工具把可执行文件转换成模拟内存需要的格式并预先装入，你不需要手工转换。运行后查看结果检查、`cycles` 输出和日志。

先保存未修改版本的结果，作为后续比较的起点。再研究原题中的循环顺序或分块（blocking）：分块是把大矩阵分成小块处理，尝试让正在使用的数据留在缓存中。每次固定矩阵输入，先确认转置结果正确，再解释周期变化。

原题 3.3 使用按行存储的 256×64 输入矩阵及 64×256 输出矩阵，元素是 64 位整数。阅读 `edu_cs152/lab2/lab/directed/transpose.c`，先核对本地数组和循环是否仍为题设，已有修改需单独记录。回答：转置用了多少周期、L1D 缺失率是多少、哪个访存表达式最容易缺失，以及为什么。计算缺失率前确认计数器的事件和分母，不把全部指令数当作数据访问数。

## 2. 改写分块转置（原题 3.4）

在 `transpose.c` 中实现 B×B 分块，尝试几个 B；原题还提示可以交换块内循环顺序。先记录每个 B 的正确性、周期和缺失率，再选择最佳值。要解释为什么最佳 B 不一定只由“4 KiB 能装下多少元素”决定，还需要考虑矩阵各行映射到哪些 cache set。

修改 C 后重编测试程序，再用相同的 `CS152RocketConfig` 和输入运行第 1 节命令。不要同时改缓存硬件，否则无法区分性能变化来自代码还是硬件。

## 3. 保持容量不变，改变相联度（原题 3.5）

编辑：

```text
edu_cs152/lab2/generators/chipyard/src/main/scala/config/CS152Configs.scala
```

当前基础 `CS152RocketConfig` 的 L1D 是 64 sets、1 way、64 B/line，共 4 KiB。按原题依次尝试 2、4、8 ways，同时调整 `WithL1DCacheSets`，使 `sets × ways × 每行字节数` 不变。这里改的是数据缓存；不要把指令缓存参数一起改掉。

每次保存参数后重新 `build lab2 --config CS152RocketConfig`，再运行已分块的转置。保存各次日志，解释相联度提高后周期和缺失率为何变化。配置组合使用 `++`，左边的设置优先于右边；确认修改的是最终生效的参数。

## 4. 加入 L2 与第二层分块（原题 3.6）

先把 L1 恢复为原来的 4 KiB、直接映射配置，再选 `CS152RocketL2Config`。当前本地定义是在基础配置上增加 64 KiB、8-way 的 inclusive L2。

```bash
scripts/cs152-local/cs152 build lab2 --config CS152RocketL2Config
scripts/cs152-local/cs152 run lab2 edu_cs152/lab2/lab/directed/transpose.riscv --config CS152RocketL2Config --preload
```

在转置程序中加入面向 L2 的第二层分块，改程序后重编。记录单层/两层分块以及各自硬件配置，回答额外分块是否有帮助、L2 还有什么局部性可利用。仅运行一次带 L2 的程序不等于完成这题。

## 5. 开放题 4.1：用数组访问测量缓存

可比较 `CS152RocketConfig`、带 L2 的 `CS152RocketL2Config`，以及需要自己推断参数的 `CS152RocketMysteryConfig`。先试一个小数组：

```bash
scripts/cs152-local/cs152 build lab2 --config CS152RocketL2Config
scripts/cs152-local/cs152 run lab2 edu_cs152/lab2/lab/open1/ccbench/caches/caches --config CS152RocketL2Config --preload --arg=1024 --arg=128 --arg=0
```

每个 `--arg` 给被模拟的程序传一个参数。这里依次是：

| 参数 | 含义 |
|---|---|
| `1024` | 数组含 1024 个 int，即 4096 字节 |
| `128` | 请求的迭代次数；程序可能自行调整 |
| `0` | RunType，选择测试的访问方式；其他模式需结合程序源码阅读 |

这个小例子只用于确认程序能运行。要推断容量、缓存行大小和关联度，需要改变数组大小、访问步长等条件，多次测量并解释趋势。Mystery 的目的就是从测量推断参数，不通过反编译课程 jar 直接查看答案。

**每次测量后保存日志。** 同配置、同程序再次运行会覆盖旧日志。可以把不同数据规模的输出追加到该配置的一份扫描日志，再生成图：

```bash
# 将下面的路径换成自己保存的扫描日志
scripts/cs152-local/cs152 plot-caches path/to/cache-scan.log --output .local/plots/cache-scan
```

工具生成 CSV 数据表和 SVG 图；它只画你采集的数据，不会替你推断参数。请使用这个入口，不必运行旧 Python 2 绘图脚本。

## 6. 开放题 4.2：实现自己的预取器

这题不只是比较现成的开关。先读请求、缺失和响应接口，再选择一种实现方式：

| 方式 | 编辑入口 |
|---|---|
| Chisel | `edu_cs152/lab2/generators/rocket-chip/src/main/scala/rocket/L1Prefetcher.scala` 中的 `CustomL1Prefetcher` |
| C++ 模型 | `edu_cs152/lab2/generators/rocket-chip/src/main/resources/csrc/L1Prefetcher.cc` |

C++ 入口包括 `prefetcher_init()` 和 `prefetcher_tick()`。原题特别提醒输出按寄存器时序处理，不能把 valid 简单地组合依赖 ready；实现前读清 4.2.1–4.2.2。

然后在 `CS152Configs.scala` 的 `WithL1Prefetcher` 中选用自己的 `CustomL1Prefetcher` 或 `ModelL1Prefetcher`，重新构建。当前默认的 `ExampleL1Prefetcher` 不是你已经完成的设计。

按原题 4.2.4，先在转置上比较，再运行 benchmark 集合，最后尝试 BFS。用 `CS152RocketNoPrefetchConfig` 作无预取对照，固定同一程序和输入。下面 BFS 是小规模运行检查，不能代替前面的实现和测量：

预取尝试在程序真正需要数据前把它取来。先运行一个小规模 BFS（广度优先搜索）：

```bash
scripts/cs152-local/cs152 build lab2 --config CS152RocketPrefetchConfig
scripts/cs152-local/cs152 run lab2 edu_cs152/lab2/lab/open2/gapbs/bfs --config CS152RocketPrefetchConfig --preload --arg=-g --arg=5 --arg=-n --arg=1 --arg=-v
```

`-g 5` 生成小规模图，`-n 1` 运行一轮，`-v` 检查结果。应看到 `Verification: PASS`。

构建 `CS152RocketNoPrefetchConfig` 后，用相同程序和参数运行，只改变配置。比较周期、需求访问缺失和预取产生的额外访问：预取即使增加命中率，也可能带来额外传输，不能只看一个百分比。报告预取器状态大小、算法、无效预取的代价和各程序的结果。

原题还提供可选波形调试（4.2.5）：使用工程的 debug 模拟器观察预取请求/响应。普通 `cs152 run` 不生成 `.vcd`，也不自动生成原题提到的 `.out` 指令 trace。需要时使用对应工程的 `make run-binary-debug`/`run-binary` 目标并带本地兼容构建参数；Lab1 的命令不能不改路径和配置就直接照搬。本次未验证 Lab2 的 debug 构建。

模拟器较慢，先用小输入。超时表示本次没有得到完整结果，不应拿超时秒数当作处理器性能。

## 7. 开放题 4.3：替换策略与 victim cache

原题要求修改 `lab/open3/riscv-isa-sim/riscv/cachesim.cc` 的缓存模型，研究替换策略并加入 victim cache（暂存被主缓存逐出的缓存行）。它与前面的 RTL 预取器是另一条路线。

该题使用 SPEC CPU2006；本地只保留部分源码、文档与测试数据，缺少完整授权工作负载，CLI 也跳过这条构建/验证路线。**因此当前不能按现有命令完成原题的 SPEC 测量。** 可选 4.1 或 4.2，或先做缓存模型的小程序验证，但后者不能宣称复现了原题结果。

## 怎样读结果，怎样写报告

GAPBS 的计时由模拟处理器的 `rdcycle` 换算，采用 1 GHz 的统一换算比例。因此输出的秒数不是主机等待时间，也不表示真实芯片一定工作在 1 GHz。普通 Spike 不能用于这份实验的缓存性能测量。

保留正确性检查、原始扫描数据、标有单位的图，以及“为什么这些数据支持我的缓存参数推断”。再设计一次可能推翻推断的测量，检查解释是否站得住。

指定部分要保留 3.3–3.6 的回答和对照数据，开放题提交所选题目的实现、实验和解释，并记录第 5 部分反馈。更多计数器、配置与排错说明见[环境文档](../../docs/LOCAL_ENVIRONMENT.md#lab-2缓存mystery-和预取)。本导读按 sp23 原题和本地 2022 配置核对；不代表已替你完成参数扫描或开放题。
