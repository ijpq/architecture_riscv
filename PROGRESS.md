# CS152 学习进度

日常入口：[architecture_riscv 的 main 分支](https://github.com/ijpq/architecture_riscv/tree/main)。本页记录自己学到哪里，课程资料和实验环境分别见 [学习路线](course/ROADMAP.md) 与 [环境指南](docs/LOCAL_ENVIRONMENT.md)。

学习记录更新日期：2026-12-15。**练习牵引路线运行中（2026-12-14 起）**：`M1`（Lab2 3.3 朴素转置）已完成基线预测、模拟器实测与冲突分析（尚未在 `work/lab2/` 留书面草稿），下一步进入 `M2`（Lab2 3.4 `B×B` 分块转置，并用实测回答 L08-7 两问）；详细教法见[辅导约定](docs/TUTORING.md)，步骤见[学习路线](course/ROADMAP.md)。L08 进行中（已讨论第 5、10、13–18、20–22 页，跳过 CS252 页；第 23–24 页 Cache Tiling 待在 `M2` 实测后回答）；Sodor 五级流水线读代码支线 A / B / C 全部完成；L07 核心技术页已讨论完；L06 技术内容与 3 道口头检查题已完成，导读 L06.md 末尾 3 道自检暂未做；L05 已讨论到最后技术页 #35；Lab1 实践仍到 4.1。讲解过的内容与独立完成的练习分别记录。

完整笔记：[Notion 页面](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)。个人笔记以 Notion 为准，仓库缓存已在回读核对后移除；本页保留学习摘要与链接，规则见[维护说明](docs/NOTION_SYNC.md)。

## 下次从这里继续

**当前路线位置（2026-12-15）：阶段 M 的 `M2`，Lab2 3.4 分块转置（`B×B` blocking）。** 先做预测（`B` 太大、太小各会怎样；最佳 `B` 大约在哪），再在 `edu_cs152/lab2/lab/directed/transpose.c` 实现分块、重编并扫几个 `B`（每个都确认 Verification PASS），用数据回答 L08-7 留下的两问。之后是 `M3` HW2 P2、`M4` HW2 P4、`M5` HW2 P1。M1–M5 有自己的书面草稿后才开 L09（`M1` 目前已完成基线运行与分析，尚未在 `work/lab2/` 留书面草稿）。欠账 `D1`–`D3`（HW1 2.C、Lab1 4.1 报告、HW1 其余订正）每做完两三个 M 步骤插一项。每次开头先从 [反复出错清单](https://app.notion.com/p/4366a691a12d8198b739fc1032c54e2e) 出 2–3 道回访题（2026-12-15 首次回访：E2 独立答对 1/2，E5/E6 未通过）。HW2 尚无产出；`work/hw02/`、`work/lab2/` 还没建。

下面三段是 L04、L05、Lab1 各自停下的位置，保留作回查，不是下一步。

**L05 当前位置与下一步**：解耦、功能单元时序、Scoreboard、按序提交、双发射及 EA/ALU 动态调度已整理到 [L05 笔记](https://app.notion.com/p/4226a691a12d811b96d3d8fb184e16d0)，含用户疑问、纠正与逐拍例子。第 36 页是致谢；未核对的页面不据此标为完成。建议先收尾 Lab1 4.1，再进入 L06，并随 L06–08 开始 HW2／Lab2；如想深化流水线实现，可选做 Lab1 4.2。HW3 P1 还需 L11–12，不因本讲见过 Scoreboard 就直接视为前置齐全。

**L04 当前位置**：已讨论 #32–35，笔记新增 L04-11～15，保留嵌套中断的 EPC 保存、同步/异步误读、异常优先顺序、灰色圆点与 kill，以及 trap/handler 的纠正过程。可从 #36 继续；未将 #25–30 或全讲标为完成。见 [L04 笔记](https://app.notion.com/p/4176a691a12d81b992f7df558e9ac382)。

**Lab1 当前位置**：4.1 已有四版 C 程序和运行统计；第三版改写重跑后为 N=12117、B=3001，ratio ≈ 0.329，CPI 1.829，仍是比例最高的一版。报告第二版后的解释还写着“branch 后续指令需要等待分支结果”，应按 [4.1-8](https://app.notion.com/p/41e6a691a12d81c88ebcf0d7eb60d008) 改成“taken 分支和跳转在 EX 重定向，作废两条年轻指令”；第三、四版尚未写出 ratio/CPI 结论句和尝试总结。可以停止继续搜索更高比例。4.1–4.5 按原题选一，不要求全部完成。见 [4.1 纠错笔记](https://app.notion.com/p/41e6a691a12d81c88ebcf0d7eb60d008) 和 [本轮报告](course/labs/lab1-wip.md)。本次未修改学生答案、未重跑模拟器，不将整个 Lab1 标为完成；3.5–3.7 的此前讨论尚未全部补入 Notion。

### HW1 保留的待办（此前检查点）

**当前实践：已讨论 HW1 3.B 的 WAW、3.C 精确异常、3.D interlock、3.E 旧值恢复，以及 P4 A–D、P5 a–f。3.A/3.D/3.E 英文答案由助手根据讨论整理，不记为独立完成；3.B、P4/P5 的正式草稿仍需回填订正。Notion 已记录个人误解、正确质疑与助手更正。2.C 的 µBr/周期表、2.B 优化与寄存器重合仍待完成。本次笔记记录没有新增模型或 RTL 测试。**

1. 对照[异常与流水线纠错](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)订正 3.B 的 WAW 解释；对照[HW1 P4–5 性能推理](https://app.notion.com/p/4146a691a12d81a1bd2ec57b03801878)整理 P4/P5，逐项注明 IC、CPI、SPC 的实现假设。5.f 采用“原实现为非流水化单总线”的假设分析，不能写成题干已知条件。前次 BEQ 长讲解仍未确认读完。
2. 2.C 已确认 AUIPC 删除多余 A−4、BEQ 拆分 PC−4、JAL 改用 ImmJ、JALR 直接复制 B。接着逐行补 µBr，确认 J 是否保留写 x0 的状态；明确统计自拟微程序还是参考源码，独立数拍后再填写仍空白的周期表。
3. 对照[学习笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)、[MODULOM 副本](work/hw01/modulom-reviewed.md)与[MINV 测试说明](work/hw01/MINV.md)，自行整理正式答案；2.B 仍需检查重复读取首元素、寄存器重合等问题，1.A–1.F 旧稿仍需订正。
4. 模型通过不等于独立掌握或真实 RTL 验证。可先预测 17%5、MINV `[7,3,9]` 再对照 trace；Pure ROM 的 Cond/Busy 完整采样时序仍待研究，整份 HW1 和本轮 Lab1 均未标为完成。

旧的 [2025-07-23 Lab1 记录](https://github.com/ijpq/architecture_riscv/commit/b53fcf75716d0f7fa31d2f6910edc8b7b3515d2d) 和 [个人报告](lab1.report.md) 保留作历史学习证据，不作为本轮完成情况，也未重新验收整份报告。

## 课程进度

“未登记”表示当前没有在这里确认完成情况，不能据此判断以前是否学过。只有自己完成并留下推导、代码或报告后，才标为“完成”。

| 项目 | 当前记录 | 资料与成果 |
|---|---|---|
| L01 | 已讨论课程背景、ISA/微架构与 IBM 360；未作逐页验收 | [本轮笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576) |
| L02 | 已讨论第 25 页取指及单总线控制；未逐页验收 | [本轮笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576) |
| L03 | 已讨论第 5–7、10–12 页的控制器、分支与复杂指令；Pure ROM 时序仍待研究 | [本轮笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)、[L03 导读](course/notes/lectures/L03.md) |
| L04：流水线、异常与性能 | 已记录 #5、#16–20、#24 等疑问；#22–23 用于时序对照。最新讨论 #32–35 的嵌套中断、同步异常与集中提交；不标全讲完成 | [L04 导读](course/notes/lectures/L04.md)、[L04 疑问纠正](https://app.notion.com/p/4176a691a12d81b992f7df558e9ac382)、[流水线与异常笔记](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601) |
| L05：复杂流水线与调度 | 已详细讨论 #15–17、#29–35，讲到最后技术页；保留解耦、RAW/WAR、占用/延迟、旁路/提交和按序/乱序的纠正，不标整讲逐页掌握 | [L05 笔记](https://app.notion.com/p/4226a691a12d811b96d3d8fb184e16d0)、[L05 导读](course/notes/lectures/L05.md) |
| L06：存储器技术 | 本轮进行中：技术内容已讨论完（第 9–17、20–37 页），3 道口头检查题已补答（L06-27）；导读 L06.md 末尾 3 道自检暂未做，不标为完成 | [L06 笔记](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)、[L06 导读](course/notes/lectures/L06.md) |
| L07：cache 性能、写策略与多级层次 | 本轮进行中：核心技术页已讨论完（第 3–8、10–15、18–23 页），导读基础自检 3 题已覆盖；图表与芯片参数待扫讲义，无 HW2/Lab2 实验，不标为完成 | [L07 笔记](https://app.notion.com/p/42e6a691a12d81bf83eec52dc3192591)、[L07 导读](course/notes/lectures/L07.md) |
| L08：victim cache、非阻塞、预取与循环优化 | 本轮进行中：已讨论第 5、10、13–18、20–22 页（按选择跳过 CS252 页 #4、#6–9、#11–12）；第 23–24 页 Cache Tiling 已讲解、2 道检查题待作答，无 HW2/Lab2 实验，不标为完成 | [L08 笔记](https://app.notion.com/p/4366a691a12d81f1a02ad68409e06d98)、[L08 导读](course/notes/lectures/L08.md) |
| L09–L19、L21–L26 | 原讲义已收录；本轮逐讲阅读进度未登记 | [逐讲路线](course/ROADMAP.md)、[中文导读](course/notes/README.md) |
| 补充单元：系统衔接与虚拟化 | 尚未登记学习；用于补充知识，不计为已找回或已完成官方 L20 | [补充材料](course/notes/lectures/L20-supplement.md)、[来源与缺口](course/ORIGINS.md) |
| HW1 | 进行中：已讨论至 P5.f；3.A/3.D/3.E 由助手整理，3.B 与 P4/P5 仍需订正；2.C 四处旧订正已回填，µBr/计数、2.B 优化与寄存器重合、1.A–1.F 旧稿订正待继续 | [本轮作业笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)、[五级流水线图解](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)、[微码测试](work/hw01/README.md)、[MINV 范围](work/hw01/MINV.md)、[原题与手册](course/assignments/README.md) |
| HW2 | 未登记 | [原题与手册](course/assignments/README.md) |
| HW3 | 未登记 | [原题与手册](course/assignments/README.md) |
| HW4 | 未登记 | [原题与手册](course/assignments/README.md) |
| HW5 | 未登记 | [原题与手册](course/assignments/README.md) |
| Lab1 | 本轮进行中：报告已有 3.3.3–3.7 与 4.1；4.1 四版尝试已讨论，分析仍需订正。4.2 当前只有标题，不记为完成 | [本轮报告](course/labs/lab1-wip.md)、[4.1 纠错笔记](https://app.notion.com/p/41e6a691a12d81c88ebcf0d7eb60d008)、[实验指南](course/labs/lab1.md) |
| Lab2 | 进行中：3.3（M1）朴素转置基线已跑通（`CS152RocketConfig`，`cycles=1,353,097`，L1D 缺失率 56.91%，Verification PASS）并完成冲突分析，尚未在 `work/lab2/` 留书面草稿；3.4（M2）分块转置待开始，不标为完成 | [Lab2 笔记](https://app.notion.com/p/4376a691a12d81ecb895d7849dda24dd)、[实验指南](course/labs/lab2.md) |
| Lab3 | 完成情况未登记 | [实验指南](course/labs/lab3.md) |
| Lab4-modern | 完成情况未登记；采用 RVV 1.0/gem5 | [实验指南](course/labs/lab4.md) |
| Lab5 | 完成情况未登记；保留已有个人代码 | [实验指南](course/labs/lab5.md) |

资料说明：收录的 Spring 2023 镜像包含 L01–L19、L21–L26，没有 L20 编号；无法据此判断是漏传、改号还是停课。本地另有系统衔接说明与 Spring 2021 虚拟机讲义，均为明确标注的补充材料。“缺失材料”描述的是资料来源，不表示学习者漏学了这些内容。

## 每次学习后更新

在上表更新当前小节和成果链接，再在下表追加一行。日常把记录提交到主仓库的 `main` 分支；其他源码仓库的用途见 [仓库导航](docs/REPOSITORIES.md)。

| 日期 | 学习项目 | 本次留下的成果 | 下次继续的位置 |
|---|---|---|---|
| 2026-12-15 | 首次回访（E2、E5/E6）与 `M1` Lab2 3.3 朴素转置基线 | 新建 [Lab2 页 Lab2-1～4](https://app.notion.com/p/4376a691a12d81ecb895d7849dda24dd) 并更新[反复出错清单](https://app.notion.com/p/4366a691a12d8198b739fc1032c54e2e)（E2 AMAT 独立答对 1/2；E5/E6 全相联地址拆分与 `tag` 位宽未通过）。跑通 `CS152RocketConfig` 朴素转置基线（`cycles=1,353,097`，`D$ regular miss=18,660 / 32,791 ≈ 56.91%`，Verification PASS）；纠偏缺失率相乘与分母口径、推明 `dst` 2048 B 步长导致 `j=2` 即逐出，并定量定位 64 条跨数组冲突 `src` cache line（一半 5/8、一半 4/8，符号地址模拟得 `18,656`）。另将“算式先走执行顺序并标清单位”补进 [TUTORING.md](docs/TUTORING.md)。三页 Notion 已回读验证并清理临时文件。`work/lab2/` 尚无书面草稿，不标 Lab2 完成 | `M2` Lab2 3.4 `B×B` 分块转置（先预测 `B` 太大/太小及最佳 `B`，再改 `transpose.c` 实测并回答 L08-7 两问） |
| 2026-12-14 | L08 第 5、10、13–18、20–22 页（跳过 CS252 页） | 新建 [L08 页 L08-1～6](https://app.notion.com/p/4366a691a12d81f1a02ad68409e06d98)（Victim Cache 追踪与 dirty/clean、Early Restart/Critical Word First 与 fill buffer、预取 3C 与带宽拥塞及助手表述纠偏、OBL vs 行大小加倍与 Stream Buffer、软件预取距离 P 与冷启动/稳态流水表、行主序 4 B/64 B 步长、Loop Interchange 空间局部性与 Loop Fusion 时间局部性；L08-7 Cache Tiling 已引入待答）。主页与 L08 页已写入并回读。只讨论与讲义核对，未做实验 | `M1` Lab2 3.3 朴素转置（先预测再跑）；L08-7 两问并入 `M2` 用实测回答。同日定下练习牵引的教法，写入 [辅导约定](docs/TUTORING.md) 与 [学习路线](course/ROADMAP.md)，并在 Notion 建立[反复出错清单](https://app.notion.com/p/4366a691a12d8198b739fc1032c54e2e) |
| 2026-12-13 | Sodor 读代码支线 C 完成（C-1～C-3）：taken 分支作废两条年轻指令与 kill 压制 stall | [Sodor 页 S-22～24](https://app.notion.com/p/4256a691a12d818ea0b3e69937a19d63)（`dpath.scala:504-507` 与 `cpath.scala:135-149` 判跳转、`val` 不等于导线与 `exe_reg_op2_data` 为偏移量、第 4 拍 MEM 仍是 `beq` 本身及退休/未对齐异常原因、`if_kill` vs `dec_kill` 两道边界与 `ListLookup` 在 IF/DEC 之后、`io.dat.dec_inst` 为纯导线、`cpath.scala:163-164` 让 `dec_kill` 压死 `dec_stall` 防死指令复活，附本人手绘图及同风格三栏时序对比图 PNG/SVG）；支线 A/B/C 全部完成。主页与 Sodor 页已写入并回读。只读代码与讨论，未重跑仿真 | 进入 L08，或补做 L06.md 3 道自检 / 开始 HW2、Lab2 |
| 2026-12-12 | Sodor 读代码支线 B 收尾（B-3）：D/Q 同沿采样、Wire vs Reg 与 MEM 旁路取数 | [Sodor 页 S-20～21](https://app.notion.com/p/4256a691a12d818ea0b3e69937a19d63)（触发器 `D/Q` 同沿采样为何不清掉 `mem_reg_wbaddr`、“第 3 拍末 = 第 4 拍开始”上升沿、`Wire`/端口 vs `Reg` 判别法、第 4 拍 `stall` 自动解除与 `sub` 走 `dpath.scala:275` MEM 旁路经 `WB_MEM` 拿 `io.dmem.resp.bits.data`）；支线 B 标为完成。主页与 Sodor 页已写入并回读。只读代码与讨论，未重跑仿真 | Sodor 读代码支线 C（taken 分支作废两条年轻指令），或进入 L08 / 补做 L06.md 3 道自检 |
| 2026-12-11 | Sodor 读代码支线 B（B-1～B-2）：load-use 停顿、full_stall/CSR 与 bubble | [Sodor 页 S-16～19](https://app.notion.com/p/4256a691a12d818ea0b3e69937a19d63)（`full_stall` 与 `pipeline_kill`/CSR/`mret` 在 MEM、`cpath.scala:229-231` load-use 检测与 `dec_rs2_oen`、`Reg` 不赋值冻住 DEC、支线 A 遗留 `mem_typ` 不清零与 `getTLSize`/`mem_data_misaligned` 门控；并记入助手倒置因果链的失误）。主页与 Sodor 页已写入并回读。只读代码与讨论，未重跑仿真 | Sodor 读代码支线 B-3（第 4 拍 stall 自动解除与旁路取数），之后进入支线 C 或 L08 |
| 2026-12-08 | L07 第 18–23 页：Write Buffer、Sub-block、多级 cache 与包含关系 | [L07 页 L07-7～9](https://app.notion.com/p/42e6a691a12d81bf83eec52dc3192591)（Write Buffer 超车与转发、Sub-block valid 位、L2 对 L1 影响、Local/Global/MPI 与两级 AMAT、两道滤网语义、Inclusive 并集容量与 back-invalidation）。主页与 L07 页已写入并回读。只讨论与讲义核对，未做实验 | Sodor 读代码支线 B（load-use 停顿与 bubble）；L06.md 3 道自检仍待补 |
| 2026-12-06 | L06 末尾 3 道检查题补答；L07 第 3–8、10–15 页 | [L06 页 L06-27](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)（305 块号 76、全相联 0 位 index、直接映射单 victim）；新建 [L07 页 L07-1～6](https://app.notion.com/p/42e6a691a12d81bf83eec52dc3192591)（LRU/FIFO、tree pseudo-LRU 与问题树约定、AMAT 口径、3C 与行大小/总线权衡、write-back 0/1/2 次访存、写流水化与 L1 Data Array 单端口 vs evict 写回）。三页已写入 Notion 并回读核对。只讨论与讲义核对，未做实验 | L07 第 18 页起：Write Buffer、Sub-block、多级 cache 与包含关系（L06.md 3 道自检仍待补） |
| 2026-12-04 | L06 第 30–37 页：cache 结构与放置 | [L06 页 L06-21～26](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)：line/块/tag/offset 用词表；LRU；全相联、直接映射、组相联；地址按位拆分、index 取低位、index 只看组数。助手用词混乱的经过和我的错误（全相联“默认 line 0”、全相联算出 3 位 index）已记。主页已更新并回读。只讨论，未做实验 | 3 道未答检查题与 L06.md 自检；之后进入 L07 |
| 2026-12-02 | L06 第 21–29 页：存储层次与局部性 | [L06 页 L06-16～20](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)：1200 条（100ns 换算错 1000 倍；3GHz 与 4 发射；4 核）；L1 为什么不做大；AMAT 与 miss rate；cache 为何由硬件管；访问模式图与局部性（本地 -O0 汇编，助手锯齿图竖线画错）。主页已更新并回读。只讨论和读汇编，未做实验 | L06 第 30 页起：cache 读算法、tag/valid、放置 |
| 2026-12-02 | L06 第 17、20 页：latency/occupancy/bandwidth | [L06 页 L06-10～15](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)：L05-3 没看懂后重讲；带宽算错（3、1 个/ns）订正为 1/occupancy；1+m 与 bank 数（约 61 倍）；S/R/F 画法与 5 道练习（含 Sodor load-use、dmem 组合读）。L05-3 加后记链接，主页已更新并回读。只讨论和读代码，未做实验 | L06 第 21–24 页存储层次；真机顺序扫描/指针追逐测量待定 |
| 2026-12-01 | Sodor 五级流水线代码对照图（图 3） | [HW1 P3 图 3](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)：线上写 Scala 变量名，方框旁写 dpath/cpath 行号，cpath 单独一栏，附行号索引；放在图 1 下方，Sodor 页配图说明已链接。文件在 `work/hw01/five-stage-code-map-20261201/`。行号按当前源码核对；只画全旁路分支。已写入 Notion 并回读。读代码画图，未重跑仿真 | L06 第 17 页起；`mem_typ` 一题并入支线 B；讲到关掉旁路的分支时再补图 |
| 2026-11-30 | Sodor 读代码支线 A 续：旁路条件、kill、RF 写入时刻、OP2/RS2 | [S-5～14](https://app.notion.com/p/4256a691a12d818ea0b3e69937a19d63)：比较编号而非值；`=/= 0`、`rf_wen` 是“不能”旁路；dec_kill 状态出口；RF 拍尾写所以要 WB 旁路；OP2 查 `op2_sel`、RS2 不能查；方法教训：开关要在使用方 `common/memory.scala:193-195` 确认，必读文件已补进支线安排。已写入 Notion 并回读。只读代码，未重跑仿真 | 同日答 S-15 收尾题（隔一条 xor 走 MEM 旁路；把编号 `mem_reg_wbaddr` 说成值来源，已订正），支线 A 标为完成。下次：L06 第 17 页起；`mem_typ` 一题并入支线 B |
| 2026-11-27 | Sodor 读代码支线 A 第 1 小段；HW1 P3 图 1 重绘 | [S-1～4](https://app.notion.com/p/4256a691a12d818ea0b3e69937a19d63)：旁路选择器在 Decode、写回信息随指令后传；OP1 选择器 6 路（多出 CSR 立即数指令用的 imm_z）；imm_z 经 ALU_COPY_1 送到 mem_reg_alu_out 再写 CSR。[P3 图 1](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601) 按源码重绘并替换，文件在 `work/hw01/five-stage-datapath-20261127/`。已写入 Notion 并回读。只读代码，未重跑仿真 | 回答 S-1 检查问题（sub 用哪个字段与 exe_reg_wbaddr 比较），再看 `dpath.scala:274` 的完整条件；之后继续 L06 第 18 页起 |
| 2026-11-26 | L06 第 9–16 页：SRAM/DRAM、precharge、bank | [L06-1～9](https://app.notion.com/p/4246a691a12d817e9d89f6f216cf79bc)：电路细节（反相器、写入拔河、电荷分享）标为选读并附手绘 SRAM 写入图；precharge 是换行前的准备而非读后收尾；open/closed page 中结论对、理由错的订正；precharge 按 bank 算。已写入 Notion 并回读 | 支线 A：读 Sodor 五级流水线 ALU 旁路（`rv32_5stage/dpath.scala:271`）；之后继续 L06 第 18 页起。Lab1 4.1 暂不收尾；支线 B、C 在 L11 之前完成 |
| 2026-11-25 | Lab1 4.1：分支何时留下空位；stall、bubble、kill、interlock | [4.1-8～9](https://app.notion.com/p/41e6a691a12d81c88ebcf0d7eb60d008)：taken 分支／JAL／JALR 在 EX 作废两条年轻指令，不跳的分支不留空位；四个术语的区别与因果，kill 不造成 stall；tracer Bubbles 为无退休周期数，第三版 trace 按标志位分解为 load-use 4000、重定向 3022×2，订正 full_stall 讲解；4.1-3 补记第三版重跑后的统计。已写入 Notion 并回读 | 自己改写报告中“等待分支结果”的解释，补第三、四版的 ratio/CPI 结论与尝试总结；之后进入 L06。仅源码阅读与重新分析现有 trace，未重跑模拟器 |
| 2026-11-24 | L05 #15–17、#29–35 问答与课堂式推演整理 | [L05-1～9](https://app.notion.com/p/4226a691a12d811b96d3d8fb184e16d0)：静态/动态代码、解耦队列、功能单元流水化、Scoreboard 三关口、WAR/RAW、按序写回与旁路、双发射、EA 提前计算及执行/提交顺序；已写入 Notion 并回读 | 收尾 Lab1 4.1；进入 L06，随存储层次材料开始 HW2／Lab2；无新增 RTL 实验 |
| 2026-11-21 | L04 #32–35 | [L04-11～15](https://app.notion.com/p/4176a691a12d81b992f7df558e9ac382)：EPC 与嵌套中断、ERET 恢复范围、同步/异步、系统调用、较老异常优先、异常信息随指令推进、commit point 与 kill、trap/handler 区别；已写入 Notion | 从 #36 继续；仅图文核对和讨论，无新增 RTL 仿真 |
| 2026-11-20 | Lab1 4.1 问答整理与开放题范围 | [4.1 笔记](https://app.notion.com/p/41e6a691a12d81c88ebcf0d7eb60d008)：反汇编用途、条件表达式与动态分支、ratio 分母、分支清除与 CPI、构建产物对应关系、收尾标准；导读已补 4.2–4.5。Notion 新页已回读确认 | 整理第三版反汇编及解释，回填报告纠正；未重跑四版，不标为整题验收通过 |
| 2025-07-23 | Lab1 第二轮，§3.4–§3.7 | [已有报告与测量记录](lab1.report.md) | 复核 §3.7 的推导和后续实验要求 |
| 2026-10-26 | 从头重学，L01 与 L02 到第 25 页 IF | [ISA、微架构、微码与取指笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576) | 独立复述 MA/A/PC 与控制信号，再继续取指和 ALU 微程序 |
| 2026-10-27 | 讨论学习方法，技术位置仍为 L02 第 25 页 | [先建立框架、最小推演、练习检验与回查的方法](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576) | 手推一次取指，再继续 ALU/LW；将缺失的实现前提单独标记 |
| 2026-10-27 | 补充学习导航，技术位置不变 | [逐讲重点页与分层自检](course/notes/lectures/README.md)、[HW 逐题覆盖](course/assignments/coverage.md) | 使用 L02 三道基础检查后进入相应微码练习，选做题按薄弱项补 |
| 2026-10-28 | HW1 第一题 1.A–1.C：立即数/访存、test/ZF、指令长度/标签、栈不变量和动态计数 | [讨论与核对笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)；已修复 1.C 回环前缺少 n 的问题，其他订正仍待回填 | 自己订正、复算 1.A–1.C 后开始 1.D；不自动推进讲义页码 |
| 2026-10-29 | 补记 1.D–1.F；开始 Worksheet 2.A；核对 L03/handout/源码中的微指令、busy 与 µPC | [控制器结构、取指状态表与讲解订正](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)；当日 Notion 授权受阻，2026-10-30 已恢复授权、补同步并回读确认两端一致 | 独立推演 IF，再填写 2.A；保留 Pure ROM 首次采样时序为待查问题 |
| 2026-10-31 | L03 分支与复杂指令；Worksheet 2.A 逐行讨论和题意纠正 | [MODULOM 流程、IR 连线、控制信号误区与学习反思](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)；补记 Pure ROM 的个人思考及未解问题 | 订正伪代码、独立填写控制表，用具体输入检查所有后继路径 |
| 2026-11-01 | 补记 Worksheet 2.A 完整控制表复核与代码验证 | [修正副本](work/hw01/modulom-reviewed.md)于前一日通过 5,036 组行为模型用例，16 项模拟器回归检查通过；补记读内存/写 B、MemWr/enMem、SUB/COPY_A 与安全 don’t care | 整理正式答案，先独立预测每拍再对照 trace；测试未涉及真实 RTL 或 Pure ROM 时序 |
| 2026-11-01 | Worksheet 2.B MINV 控制表讨论与测试；2026-11-02 补记 | [MINV 副本及测试](work/hw01/MINV.md)通过 5,448 组用例和 19 项针对性检查；补记目的寄存器、A/B 的角色、循环推进、显式写回与已知重合反例 | 最少周期优化及寄存器重合处理仍待继续，不能扩大为 RTL 验证或所有输入的证明 |
| 2026-11-02 | HW1 2.C 第一条 SUB：实现范围、时钟周期、取指与分派 | [2.C 纠错笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)：六拍草稿的取指顺序和减法操作数已订正；用 0x1000 例子区分 PC/IR/µPC，澄清无需额外 NOP；记录助手曾误转述提问的问题 | 独立复述后继续 ANDI；其余周期未代填，整份 2.C 未完成 |
| 2026-11-03 | HW1 2.C 草稿核查；BNE 和机器/微状态跳转 | [2.C-4、6～9 笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)：补记 PC+4 与 D 独立、x0 读写、自拟/源码计数差别；保留 N 忽略 Next State、J 选择微地址的纠正过程。当时 BNE 草稿仍未拆开 PC−4，后来修订见下一条 | 当时待订正各行、补 µBr、继续 AUIPC；尚未完成整份 2.C，也未新增测试验证 |
| 2026-11-03 | 2.C 草稿续改；AUIPC 与 U 型立即数 | [2.C-7、10～11 笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)：记录 SUB/ANDI/BNE 已作的修订、JALR 返回地址多加 4；保留忘记 U 型格式、AUIPC 误写 PC 和多减 4 的纠正过程。用源码区分自拟 5 拍与参考 7 拍 | 删除 AUIPC 多余的 A−4，完成 BEQ/JAL/JALR 等订正后再统一计数；本次仅手推与源码核对，未新增行为模型或 RTL 测试 |
| 2026-11-04 | HW1 P3 前置五级流水线复习 | [修正图、控制补全图与 P3-1～8 纠错](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)：核对 PC、时钟沿、RF 端口、旁路、load-use、保持 D 与 bubble；原笔记及新增图文已回读验证，仓库正文缓存已移除 | 先独立复述 LW→SUB 三拍，再继续尚未阅读的 BEQ；未新增 RTL 仿真，不标记 P3 或 HW1 完成 |
| 2026-11-05 | 笔记覆盖核对；五级流水线与 3.A 问答补记 | [P3-0、P3-9、3.A-1～3](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)：补全 ADD 五阶段例子、旁路与 RF 写回的区别、第二写口需求和算术指令时序对照；主笔记 2.C-12 确认四处订正已回填。两页回读一致，旧记录、两图与附件保留 | 自行订正 3.A，继续 2.C 的 µBr 与周期表；本次仅记录与资料核对，未修改作业答案、未新增代码测试 |
| 2026-11-06 | 补记学习者指出遗漏的讲解第 10 节 | [P3-10：三种旁路分别在什么情况下派上用场](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)：补记 EX/MEM/WB→Decode 的三个例子、时钟沿、来源选择与 load-use 边界；此前仅零散提及旁路，不等于完整保存该节 | 学习位置不推进；需要时用三组指令间隔回查旁路来源，未新增 RTL 仿真 |
| 2026-11-08 | 3.A 纠错与答案整理；开始理解 3.B | [P3-9/10 续问、3.A-1～4、3.B-1](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)：保存旁路/RF 区别、采样沿、NOP 间隔、M1/M2、反例及两个比较基准；明确助手讲解中的混淆。Notion 重新授权后已同步并回读核对，原图与附件保留 | 独立复述 3.A 后继续 3.B 的新冒险分析；本次未新增代码测试，不把助手整理的答案记为独立完成 |
| 2026-11-10 | 3.B–E、P4 与 P5 a–f 问答整理 | [精确异常与恢复](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)、[ISA 与性能推理](https://app.notion.com/p/4146a691a12d81a1bd2ec57b03801878)：WAW、架构状态、一拍 interlock、旧值备份；延迟槽、stage/state/CPI、关键路径、访存等待、短编码与 CISC 内部实现。保留助手过强断言及学习者的正确反驳 | 回填正式答案，区分实现假设与普遍结论；未发现本地官方 HW01 答案，讨论不是标准答案或实测性能 |

作业推导、代码、实验报告和验证记录可放到 `work/hw01/`、`work/lab01/` 等目录，并从这里链接；个人知识疑问与纠错写入 Notion，不再保留长期仓库正文缓存。没有记录的题目保持“未登记”，不要仅根据环境通过就勾选完成。

## 环境准备记录

2026-10-21 的环境核查：21 项原课程 RTL 与 11 项现代 Lab4 检查通过；课程及工具测试共 66 项通过，六个源码快照校验通过。详见 [验收记录](specs/verifications/COURSE_BRANCH_VERIFY.md)。

这些是环境与工具的结果。Lab4-modern 使用 RVV 1.0/gem5，原版 RVV 0.10 的 DLEN/chaining 定量题仍有限制；学生练习的完成情况以上面的个人记录为准。
