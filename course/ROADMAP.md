# 一学期学习路线

这是自学顺序，不是 2023 年的官方课表或截止日期。每次学习都留下自己的推导、实验记录和未解问题。参考 [作业入口](assignments/README.md)、[实验入口](labs/README.md) 和 [报告模板](assignments/report-template.md)。

讲解方式、提问规则和笔记流程见 [辅导约定](../docs/TUTORING.md)；个人当前位置见 [学习进度](../PROGRESS.md)。下面"实践牵引的分步路线"里的步骤编号（`M1`、`D2` 等）是两份文件共用的定位方式。

## 每个学习单元怎样完成

2026-12-14 起改为练习牵引：题目和实验是主线，讲义按需回查。原因和证据见辅导约定第 2 节。

1. 从分步路线取当前步骤。先读题或实验要求，**写下预测**，不先看讲义。
2. 动手做。书面题留下自己的推导，实验先跑未修改的基线，再修改一处、重新构建、比较结果。
3. 卡住时，只回查该步骤列出的讲义页和 [逐讲导读](notes/lectures/README.md) 的对应小节，再回到题目。不要先搜索原题答案。
4. 对照预测与结果，把差异写进产出文件。报告同时记录配置、输入、正确性和性能指标，解释一个反例。
5. 一个阶段的过关步骤有了自己的书面草稿，才开下一阶段的新讲次。草稿不要求全对，但要是自己写的。

没有作业和实验覆盖的讲次（L09、L10、L18、L24、L25）仍按"浏览重点页 → 三道基础自检 → 选做迁移题"进行。[概念导读](notes/README.md) 用作阶段复习。

## 按原讲次逐项覆盖

| 原讲次 | 本地原件 / 替代材料 | 核心学习目标 | 建议实践 |
|---|---|---|---|
| [L01 导读](notes/lectures/L01.md) | [Intro](originals/sp23/lectures/L01-Intro.pdf) | 课程/技术/历史背景；ISA 抽象与兼容产品族 | 三层关系图；HW1 P1/P4 的概念准备 |
| [L02 导读](notes/lectures/L02.md) | [Simple implementations](originals/sp23/lectures/L02-SimpleImps.pdf) | 单总线微码 RISC-V、控制信号与 IF/ALU/LW | 逐步记 PC/MA/A/IR；读 HW1 handout |
| [L03 导读](notes/lectures/L03.md) | [Microcoding / control store](originals/sp23/lectures/L03-Microcoding-Pipelining.pdf) | ROM 编码、微程序组织与 RISC 取舍 | HW1 P2/P4；标准流水线从 L04 开始 |
| [L04 导读](notes/lectures/L04.md) | [Pipelining](originals/sp23/lectures/L04-Pipelining.pdf) | 性能铁律、冒险、旁路、控制流与精确异常 | HW1 P3/P5；Lab1 |
| [L05 导读](notes/lectures/L05.md) | [Pipelining II](originals/sp23/lectures/L05-PipeliningII.pdf) | 深流水线、循环调度、解耦、复杂单元与 scoreboard | Lab1 对照；HW3 P1 前置 |
| [L06 导读](notes/lectures/L06.md) | [Memory](originals/sp23/lectures/L06-Memory.pdf) | DRAM、局部性、cache 放置与地址分解 | HW2 P1；Lab2 基线 |
| [L07 导读](notes/lectures/L07.md) | [Memory II](originals/sp23/lectures/L07-MemoryII.pdf) | 替换、AMAT/3C、写策略、多级统计与包含关系 | HW2 P1–3/P5–6；Lab2 |
| [L08 导读](notes/lectures/L08.md) | [Memory III](originals/sp23/lectures/L08-MemoryIII-Guest_lecture.pdf) | VC、way prediction、非阻塞、预取、循环变换 | HW2 P2/P4；Lab2 转置/预取 |
| [L09 导读](notes/lectures/L09.md) | [Address translation](originals/sp23/lectures/L09-AddressTranslation.pdf) | base/bound、分页、页表、TLB 与 refill | 无专门 HW；地址数值自检与流程图 |
| [L10 导读](notes/lectures/L10.md) | [Virtual memory](originals/sp23/lectures/L10-VirtualMemory.pdf) | 异常、ASID、VIVT/VIPT 与别名 | 无专门 HW；算 VIPT 约束 |
| [L11 导读](notes/lectures/L11.md) | [Complex pipelines](originals/sp23/lectures/L11-ComplexPipes.pdf) | 简化 scoreboard、乱序限制、重命名与提交动机 | HW3 P1 前置；Lab2 乱序基线 |
| [L12 导读](notes/lectures/L12.md) | [Out-of-order](originals/sp23/lectures/L12-OutOfOrder.pdf) | data-in-ROB、统一 PRF、回收与恢复 | HW3 P1/P2A–D |
| [L13 导读](notes/lectures/L13.md) | [Out-of-order II](originals/sp23/lectures/L13-OutOfOrderII.pdf) | 同拍重命名、LSQ、store 转发与地址推测 | HW3 P2E/P4 |
| [L14 导读](notes/lectures/L14.md) | [VLIW](originals/sp23/lectures/L14-VLIW.pdf) | 展开、软件流水、trace scheduling、静态调度局限 | HW4 P1–2 |
| [L15 导读](notes/lectures/L15.md) | [Branch prediction](originals/sp23/lectures/L15-BranchPredictor-Guest_lecture.pdf) | BHT/BTB、相关历史、RAS、恢复与取指 | HW3 P3/P5；Lab3 |
| [L16 导读](notes/lectures/L16.md) | [Multithreading](originals/sp23/lectures/L16-Multithread.pdf) | 交错/事件切换、SMT、吞吐与资源竞争 | HW4 P4–5 |
| [L17 导读](notes/lectures/L17.md) | [Vectors](originals/sp23/lectures/L17-Vectors.pdf) | lanes、startup、chaining、bank、向量化依赖 | HW4 P3；Lab4 模型阅读 |
| [L18 导读](notes/lectures/L18.md) | [GPU](originals/sp23/lectures/L18-GPU.pdf) | SIMT、warp/block、合并访存与分歧 | 无 GPU HW；小 warp 纸面自检 |
| [L19 导读](notes/lectures/L19.md) | [RISC-V vectors](originals/sp23/lectures/L19-RISCV-Vectors.pdf) | RVV 1.0 实际 VL、类型、分组、mask/tail 与混合宽度 | 现代 Lab4；HW4 不直接检查这些 ISA 语义 |
| [L20 槽位补课](notes/lectures/L20-supplement.md) | [系统衔接](notes/20-local-bridge.md)；[2021 虚拟机原件](originals/supplementary/sp21-L22-VirtualMachines.pdf) | ABI、解释/翻译、system VM 与两层地址映射 | 短自检；不声称是原 L20 |
| [L21 导读](notes/lectures/L21.md) | [Coherence](originals/sp23/lectures/L21-Coherence.pdf) | MSI/MESI、伪共享、目录与在途消息 | HW5 P4–6；MBus 手册另按五状态推；Lab5 |
| [L22 导读](notes/lectures/L22.md) | [Memory consistency models](originals/sp23/lectures/L22-MCM.pdf) | SC/TSO、写缓冲、fence、MCA 与语言模型 | HW5 P1/P3/P5A/D；跨地址 litmus 自检 |
| [L23 导读](notes/lectures/L23.md) | [Synchronization](originals/sp23/lectures/L23-Synch.pdf) | 原子性、aq/rl、CAS、LR/SC、进度与锁成本 | HW5 P2/P4；Lab5 同步 |
| [L24 导读](notes/lectures/L24.md) | [Warehouse-scale computers](originals/sp23/lectures/L24-WSCs-CS152-CS252-2023-Guest_lecture.pdf) | 设施/服务器效率、TCO、故障域与 FireSim；尾延迟另补 | 无专门 HW；PUE/故障率/建模自检 |
| [L25 导读](notes/lectures/L25.md) | [Interconnects](originals/sp23/lectures/L25-Interconnects.pdf) | 拓扑、流控、VC、路由、死锁、拥塞与 QoS | 无专门 HW；小网络纸面推演 |
| [L26 导读](notes/lectures/L26.md) | [Summary](originals/sp23/lectures/L26-Summary.pdf) | 跨层视角、综合诊断与后续方向 | 错题回查、无答案试卷与性能报告 |

原镜像缺 L20 与 discussion05；没有猜测原 L20 的标题。上表保证学习槽位有入口，不宣称找回了缺失原件。

## 实践牵引的分步路线

步骤写法：**先预测什么 → 做什么 → 产出放哪 → 卡住查哪几页**。讲义页码是 PDF 页序。产出目录沿用现有习惯：书面题放 `work/hw02/` 这类目录，实验报告放 `work/lab2/` 这类目录（Lab1 的报告已在 [lab1-wip.md](labs/lab1-wip.md)，不搬动）。

只有当前阶段写到了步骤级。后面的阶段目前只有顺序和过关标准，**进入该阶段时由当时的讲解者按 M 阶段的格式补全步骤并写回这里**，不要凭印象直接开讲。

### 欠账 D：HW1 与 Lab1 的收尾（穿插做，每项一次短时段）

这些不挡 M 阶段，但每做完两三个 M 步骤插一项，免得越放越生。细节见 [PROGRESS.md](../PROGRESS.md) 的"HW1 保留的待办"和"Lab1 当前位置"。

| 步骤 | 做什么 | 产出 |
|---|---|---|
| D1 | HW1 2.C：逐行补 µBr，独立数拍，填空白的周期表 | [hw01.md](originals/sp23/homework/hw01.md) 的 `# 2.C` 一节 |
| D2 | Lab1 4.1：把"等待分支结果"改写成"taken 分支在 EX 重定向，作废两条年轻指令"；补第三、四版的 ratio/CPI 结论句 | [lab1-wip.md](labs/lab1-wip.md) |
| D3 | HW1 3.B（WAW）、P4、P5 的正式草稿订正；2.B 的寄存器重合；1.A–1.F 旧稿 | 同一份 hw01.md |

### 阶段 M：存储层次（L06–L08 已讲完，HW2 与 Lab2 未动）

环境：`scripts/cs152-local/cs152 doctor lab2` 在 2026-12-14 报告 `READY lab2: 6/6`。命令见 [Lab2 指南](labs/lab2.md)，题目与讲义的对应见 [覆盖表](assignments/coverage.md)。

| 步骤 | 先预测 | 做什么 | 卡住时查 |
|---|---|---|---|
| **M1** Lab2 3.3 朴素转置 | 读 `transpose.c` 后先写：哪个访存表达式最容易 miss，L1D 缺失率大约多少。L1D 是 64 组、直映、64 B 行 | 跑未修改的基线，记录周期和 L1D 缺失率（写明计数器的分母），解释预测与实测的差 | L06 #33–37；L08 #21 |
| **M2** Lab2 3.4 分块转置 | B 太大、太小各会怎样；最佳 B 大约在哪 | 实现 B×B 分块，扫几个 B，每个都先确认结果正确。用数据回答 L08-7 留下的两问（改善哪种局部性、哪两片数据被重用；B 的两端） | L08 #23–24 |
| **M3** HW2 P2A–C | 两种循环顺序各自的 miss 数 | 行主序矩阵的 miss 计数、最小容量、相联度的影响 | L06 #33–37；L08 #21 |
| **M4** HW2 P4A–C | 每次访问是 L1 hit、VC hit 还是去下层 | victim cache 的电路、交换 trace 和 AMAT。先读覆盖表末尾关于 P4B 地址单位、P4C 百分比分母的两条提醒 | L08 #5；L07 #6 |
| **M5** HW2 P1A–D | 关键路径经过哪些部件；trace 里哪几次 miss | 直映与四路的关键路径和周期；LRU/FIFO 的状态追踪与反例。先读 [handout #2](originals/sp23/handouts/hw02-handout.pdf) 的两张电路图 | L06 #34–37；L07 #3–4 |
| **M6** HW2 P3A–C | microtag 匹配后还需不需要完整 tag 比较 | microtag 的关键路径、AMAT、同组唯一约束。**做之前读 L08 #7**（此前按 CS252 页跳过），只为分清 way prediction 和 microtag 不是一回事 | L07 #8；L08 #7 |
| **M7** HW2 P5、P6 | 每项改动让 hit time、miss rate、miss penalty 各往哪走 | 行大小、组数、预取、合并 I/D 的定性分析，写明工作负载假设 | L07 #7–8、#10–11；L08 #13–16 |
| **M8** Lab2 3.5、3.6 | 相联度从 1 到 8，分块转置的缺失率怎样变；加 L2 后第二层分块有没有用 | 容量不变改相联度；恢复 L1 后加 L2 和第二层分块。一次只改硬件或只改程序 | L07 #20–23 |
| **M9** 回访与开放题 | — | L06 导读的 3 道基础自检当回访题做掉。Lab2 开放题在 4.1（推断 Mystery 参数）和 4.2（预取器）里选一个；4.3 缺授权的 SPEC 负载，本地做不了 | [L06 导读](notes/lectures/L06.md)；L08 #13–18 |

**过关（可以开 L09）：** M1–M5 都有自己的书面草稿。M6–M9 可以和 L09、L10 并行，因为那两讲没有专门的作业。

### 阶段 V：地址转换与虚拟内存（L09–L10）

无专门作业。每讲一次：浏览重点页，做导读的三道基础自检，产出一张地址转换流程图（L09）和一次 VIPT 约束计算（L10）。同时收尾 M6–M9。

**过关：** 两讲的基础自检做完；HW2 全部小问有草稿；Lab2 3.3–3.6 有对照数据。

### 阶段 O：乱序执行与分支预测（L11–L13、L15）

顺序按覆盖表：L11 → L12 → HW3 P1、P2A–D → L13 → HW3 P2E、P4 → L15 → HW3 P3、P5 → Lab3。Sodor 读代码支线 A、B、C 已在 2026-12-13 完成，这是进 L11 的前置。L08 #11–12（non-blocking cache）此前跳过；#11 写明它需要寄存器的 Full/Empty 位或乱序执行，进 L11 时可以花几分钟补看。

**过关：** HW3 P1–P5 有草稿；Lab3 有基线和自己的预测器结果。

### 阶段 P：静态调度、多线程与向量（L14、L16–L19）

L14 → HW4 P1–2 → L16 → HW4 P4–5 → L17 → HW4 P3 → L18（纸面自检）→ L19 → Lab4-modern。报告里写明现代 Lab4 不是原版 RVV 0.10 的复刻。

### 阶段 C：一致性、内存模型与同步（L20 补课、L21–L23）

L21 → HW5 P4–6 → L22 → HW5 P1、P3、P5A/D → L23 → HW5 P2、P4 → Lab5。HW5 P6 用 handout #7 的五状态模型，不套 MSI。

### 阶段 W：系统视角与总复习（L24–L26）

L24、L25 做纸面自检。L26 之后用无答案试卷限时自测，把错误追溯到机制，并入出错清单。

## 约 14–16 周的安排

- **1–3 周**：L01–L05，HW1，Lab1。能手算依赖，能从 trace 找到停顿。
- **4–5 周**：L06–L10，HW2，Lab2 open1。能解释访问模式、缺失率与周期数之间的联系。
- **6–8 周**：L11–L13、L15，HW3，Lab2 open2 与 Lab3。能区分重命名、调度、提交与恢复。
- **9–11 周**：L14、L16–L19，HW4，Lab4-modern。先运行标量和课程向量示例，再自己写其余向量练习。
- **12–13 周**：本地补课、L21–L23，HW5，Lab5。先保证结果正确，再分析同步与内存竞争。
- **14–16 周**：L24–L26、discussion 复习、期中 / 期末自测。把弱项回填到自己的笔记。

每周约 8–12 小时只是安排建议，不是完成承诺。Lab3、向量汇编与 Lab5 可以多留一周。不要为了赶进度省略基线、重新构建或正确性检查。

## 完课标准

- [ ] 能独立解释原讲义覆盖的主要机制，并完成缺失材料的本地补课。
- [ ] HW1–HW5 都有自己的推导和未解问题清单。
- [ ] Lab1、Lab2、Lab3、Lab5 有自己的配置 / 修改 / 正确性 / 性能报告。
- [ ] Lab4-modern 的练习由自己完成；报告明确它不是原版 RVV 0.10 的复刻。
- [ ] 能解释现代 Lab4 不能回答哪些原实验问题，而不是把模型参数名称当成硬件等价证明。
- [ ] 使用无答案试卷做一次限时自测，并把错误追溯到机制，不只记最终答案。

工具验收通过不等于完成课程，更不代表学生练习已经写好。
