# Lab4：向量编程的本地替代实验

原题：[Spring 2023 Lab4](../originals/sp23/labs/lab4.pdf)。相关材料：L14、L17–L19、HW4。

**本机使用 RVV 1.0 向量指令和 gem5 模拟器。** 原课程使用 RVV 0.10 与定制 timing Spike，依赖的完整工具包目前不可用。因此可以在这里学习向量编程、验证结果和比较本地模型的性能，但不能把测得的周期直接当作原课程机器的答案。

**原题的指定部分是四道向量化练习；spmv 和 rsort 是不计分的开放部分。** 之前导读把六组 TODO 并列，没有说明这个区别。

| 原题章节 | 要读或完成的内容 | 本地位置/后续说明 |
|---|---|---|
| 3.2 | 寄存器调用约定 | 动手前检查 callee-saved 寄存器的保存与恢复 |
| 3.3 | 阅读已有 csaxpy 向量示例 | 第 1 节 |
| 3.4 | cmplxmult：复数向量乘法 | 第 2 节，指定练习 |
| 3.5 | dgemv：矩阵向量乘加 | 第 2 节，指定练习 |
| 3.6 | dgemm：矩阵矩阵乘加 | 第 2 节，指定练习，两份汇编 |
| 3.7 | imax：最大元素的索引 | 第 2 节，指定练习 |
| 3.8 | 收集五份指定练习源码，检查正确性 | 第 2 节末尾 |
| 4.1、4.2 | spmv、rsort | 第 3 节，不计分开放题 |
| 附录 A | 反汇编与执行日志调试 | 第 4 节，注明工具差异 |

原题指定部分按正确性评价，不要求书面报告。下面的性能比较和笔记是本地学习建议，不能说成原题额外要求。

| 原题内容 | 本地如何处理 |
|---|---|
| 标量/向量计算、数据布局、分批处理数组 | 使用原 C 主程序、数据和结果校验函数 |
| VLEN、SEW、LMUL、掩码 | 按 RVV 1.0 学习 |
| 旧工具的 DLEN、lane、chaining 定量题 | 根据原题假设纸面推导，本地测量不能直接替代 |
| 性能比较 | 固定 gem5 模型和输入，再比较修改前后 |

## 1. 先运行课程已有示例

以下命令用于本机已准备好的环境，在仓库根目录执行。新机器需先按 [Lab4 环境说明](../../lab4-modern/README.md)安装和构建 gem5。

```bash
# 编译标量版本和已有的向量示例
scripts/cs152-local/cs152 lab4-modern benchmarks csaxpy vec-csaxpy
# 分别运行标量版本、两种向量寄存器宽度的版本
scripts/cs152-local/cs152 lab4-modern run csaxpy
scripts/cs152-local/cs152 lab4-modern run vec-csaxpy --vlen 128
scripts/cs152-local/cs152 lab4-modern run vec-csaxpy --vlen 512
```

`--vlen` 设置每个向量寄存器的位数，不是这次一定处理的元素数。实际一次处理多少元素还取决于元素宽度等设置，以及 `vsetvli` 得到的 VL。

运行工具检查计算结果和统计后会输出 `PASS`。阅读 `vec-csaxpy` 时，重点追踪：每一轮处理多少元素、指针如何前进、剩余元素不足一整批时怎么办。

## 2. 按顺序完成指定练习（原题 3.4–3.7）

向量汇编工作文件在 `lab4-modern/exercises/`，原 C 主程序和校验器来自 `edu_cs152/lab4/benchmarks/`。先读原题 3.2 的调用约定，再读各题的标量程序和公式：

| 题目 | 需要实现的语义与重点 | 工作文件（相对 exercises/） |
|---|---|---|
| 3.4 cmplxmult | 复数实/虚部交错存放；理解 segmented load/store 与浮点乘加 | `vec-cmplxmult/vec_cmplxmult.S` |
| 3.5 dgemv | `y ← Ax+y`；行布局、向量归约和原 y 的保留 | `vec-dgemv/vec_dgemv.S` |
| 3.6 dgemm | `C ← AB+C`；按题意向量化 j 循环，分别处理主循环和余数 | `vec-dgemm/vec_dgemm_inner.S`、`vec_dgemm_remainder.S` |
| 3.7 imax | 返回索引而非最大值；最大值重复时按题中顺序保留首个索引 | `vec-imax/vec_imax.S` |

每题先运行已有标量程序，理解输入和结果，再写向量版本。当前模板仍有 TODO，未完成时校验失败不能直接归因于环境故障。例如 cmplxmult：

修改后重新编译并运行：

```bash
scripts/cs152-local/cs152 lab4-modern benchmarks cmplxmult vec-cmplxmult
scripts/cs152-local/cs152 lab4-modern run cmplxmult
scripts/cs152-local/cs152 lab4-modern run vec-cmplxmult --vlen 256
```

先让结果正确，再研究性能。还要换 VLEN、检查最后一批不足整向量的情况，避免只在一个宽度上碰巧正确。

其他题采用相同流程，把程序名分别换成 `dgemv`/`vec-dgemv`、`dgemm`/`vec-dgemm`、`imax`/`vec-imax`。修改后必须重编，再运行。

原题 3.8 要收集上表五份 `.S` 文件，不包括示例 csaxpy。这里写的是 RVV 1.0 工作副本，不能直接承诺通过原 RVV 0.10 Gradescope 评分器；本地通过只表示当前校验器、输入和模型下通过。

## 3. 选做：spmv 与 rsort（原题第 4 部分）

- 4.1 spmv：研究稀疏矩阵的存储格式、间接索引和不规则访存，再完成 `vec-spmv/vec_spmv.S`。
- 4.2 rsort：阅读 radix sort 的数据分组过程，再完成 `vec-rsort/vec_rsort.S`。

两题在原题标为 ungraded，不是必须先做完的指定题。按各题约束保留主程序和结果检查；可以先用小数据定位问题，最终仍需运行原完整数据。若做性能优化，记录算法、数据布局和测量结果，明确使用现代替代模型。

## 4. 调试：原题附录 A 在本地怎样对应

原题的 `make <bmark>.riscv.out` 和 `.riscv.log` 使用旧 Spike 输出指令 trace/寄存器提交日志，**不是这里 gem5 的统计文件，也不能直接用于 RVV 1.0 路线**。当前包装器没有等价的逐指令 commit-log 开关；需要详细 gem5 trace 时须单独配置并验证。

静态反汇编仍可帮助检查生成的机器指令，例如：

```bash
riscv64-linux-gnu-objdump -d .local/benchmarks/lab4-modern/vec-cmplxmult.riscv \
  > /tmp/cs152-vec-cmplxmult.dump
```

`.dump` 只能说明程序包含什么指令，不说明实际执行次数或运行时寄存器值。优先从校验失败的位置、小输入和尾部处理排查，再决定是否需要详细执行日志。

## 5. 看懂周期统计，再比较性能

运行后保存的文件包括：

| 文件 | 用途 |
|---|---|
| `stats.txt` | 模拟器的详细统计 |
| `summary.json` | 这次运行的结果摘要 |
| `config.json` | 本次采用的模型参数 |

`cycles` 统计程序用 `setStats` 标记的测量区间，称为 ROI（感兴趣区域）。结果校验在这个区间之外，但仍必须通过。比较标量与向量版本时，确认输入、模型和测量范围一致。

相同组合重复运行会更新输出，做实验时另存每次结果。主机等待模拟器的时间不是被模拟处理器的运行时间。

## 6. 可选：确认延迟参数确实起作用

`rvv-runtime` 是独立的环境自检程序，用同一串相互依赖的向量指令比较两种功能单元延迟：

```bash
scripts/cs152-local/cs152 lab4-modern run rvv-runtime --vlen 128 --vector-latency 1
scripts/cs152-local/cs152 lab4-modern run rvv-runtime --vlen 128 --vector-latency 8
```

本机此前测得 598 与 1069 周期，说明该延迟参数会影响模拟结果。这是环境自检的历史结果，不是任何课程练习的答案。

这个 gem5 模型按向量寄存器生成算术微操作，算术延迟不会自动按 VLEN 成比例变化。因此增大 VLEN，不代表模拟出了对应数量的物理运算通道；功能单元数量也不能直接当作物理 lane 数。

若需要重新运行完整的环境自检，使用：

```bash
scripts/cs152-local/cs152 lab4-modern verify
```

## 学习后留下什么

保存指定练习的五份源码及正确性结果；自学笔记可补不同 VLEN 的测试和相同模型下的标量/向量比较。选做题按原题要求说明实现和优化过程，最后记录第 5 部分反馈。所有性能记录注明 RVV 1.0/gem5，说明不能复现哪些旧模型参数。更详细的模型限制见 [lab4-modern/README.md](../../lab4-modern/README.md)。本次仅核对导读，没有代填 TODO 或重跑全部练习。
