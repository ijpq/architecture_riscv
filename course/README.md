# CS152 完整自学入口

这份学习分支以 **UC Berkeley CS152 Spring 2023** 为主，整理原讲义、五份作业、五个实验、讨论题和试卷，并提供中文导读及经过本机验收的实验路线。它是自学整理版，不是 Berkeley 官方发布或当前学期课程。

日常先看 **[个人学习进度](../PROGRESS.md)** 和 [本轮学习笔记](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)；这里是课程资料入口。GitHub 固定打开主仓库 `architecture_riscv` 的 `main`，其他仓库的用途见 [仓库导航](../docs/REPOSITORIES.md)。

## 从哪里开始

1. 首次检出：读 [源码与本机环境恢复](SOURCES.md)。当前工作目录已恢复环境，不要覆盖自己的实验文件。
2. 从 [逐讲详细中文导读](notes/lectures/README.md) 找重点页、掌握标准与基础自检，按 [学习路线](ROADMAP.md) 边学边做；[按主题的概念导读](notes/README.md) 留作阶段复习。
3. 打开 [全部原件](originals/README.md)、[作业与配套手册](assignments/README.md)、[五个实验指南](labs/README.md)。
4. 每讲用短自检确认基本机制，再按 [HW 逐题覆盖表](assignments/coverage.md) 开始对应小问；每完成一组，用 [综合自测](assignments/self-checks.md) 和 [报告模板](assignments/report-template.md) 查漏。选做迁移题不作为全部实践的前置门槛。

## 建议顺序（可按自己的进度延长）

| 阶段 | 讲义主题 | 书面与动手 |
|---|---|---|
| 1 | L01–L03：课程背景、ISA、数据通路与微码 | HW1 对应题；理解 datapath 与控制；性能公式另作补充复习 |
| 2 | L04–L05：流水线 | 完成 HW1；Lab1 的 1/3/5 级比较 |
| 3 | L06–L10：cache、内存、地址转换 | HW2；Lab2 转置、缓存扫描、Mystery 和预取 |
| 4 | L11–L13：乱序、重命名、异常 | HW3 的调度、寄存器和访存题；Lab3 基线 |
| 5 | L14–L16：VLIW、预测、多线程 | 完成 HW3；HW4 的 VLIW、多线程题；Lab3 自己实现预测器 |
| 6 | L17–L19：向量、SIMD、GPU、RVV | HW4 向量时序题；GPU/RVV 补缺自检；现代 Lab4 的标量/向量内核 |
| 7 | [系统衔接与虚拟化补课](notes/20-local-bridge.md) | 补充原讲义及文本自测，不推断官方 L20 内容 |
| 8 | L21–L23：一致性、内存模型、同步 | HW5 + 两份协议手册；Lab5 的多核与协议对照 |
| 9 | L24–L26：数据中心、互连、总结 | Discussion 和试卷自测；完成综合性能报告 |

这些阶段不是官方周次或截止时间。PDF 内的历史日期、服务器账号、Gradescope、Piazza、校园权限和助教服务不适用于本机学习。先掌握概念和最小基线，再做开放任务；源码中留给学生的 TODO 仍由你完成。

## 收录与边界

- **56 份原始 PDF**：25 份 Spring 2023 讲义，5 作业、4 手册、5 实验、12 讨论题、3 试卷、1 参考卡；另有 1 份 Spring 2021 虚拟机补充讲义。
- 镜像没有 **L20、disc05**，未虚构为官方原件；有明确标注的本地补课和文本练习。disc13 是扫描件，可阅读但不可完整文本检索。
- 实验源码跨年份：Lab1 2023、Lab2/3 2022、Lab5 2021/2022；原题与可运行目录的映射在各 Lab 指南中。
- **Lab4 是独立 RVV 1.0 + gem5 替代**。原 RVV 0.10/定制 timing Spike 仍不可得；本分支不声称复刻旧 DLEN/lane/chaining 数值。
- 本机既有环境验收为 21 项 RTL + 11 次现代 Lab4 运行（共 32/32；另外检查向量延迟变化是否影响周期数），**不是作业完成率**。隔离新检出另验证了四个默认 RTL 配置的源码构建与运行；新检出不包含编译缓存、simulator 或旧运行证据。
- 不提供学生答案、官方评分器、Mystery 参数或 Spectre 实现；用户既有的 Lab5 opt 修改保留，不能视为已验证的标准答案。
- Lab2 快照保留上游已有的部分 SPEC CPU2006 源码、文档和测试数据；该可选路线未构建验收，使用仍需合法授权。其他必学路径不依赖它，范围见 [源码包说明](sources/README.md)。
- 原件版权仍属原作者；镜像未提供统一许可。本分支保留原件标识与来源清单，不改变原件许可。详情见 [来源与限制](ORIGINS.md)。

## 目录

```text
course/
  originals/             固定提交取得的原始 PDF
  materials.json         原件路径、来源、SHA-256、大小
  notes/                 按主题导读、lectures/ 逐讲页码导读、明确标注的补课
  assignments/           作业逐题覆盖、综合自测、报告模板
  labs/                  五份本地实验学习指南
  sources/               必要实验源码快照与来源清单
  source_bundle.py       不覆盖现有源码的恢复器
  fetch_materials.py     缺件下载与哈希验证
scripts/cs152-local/      统一环境、构建、运行、自检入口
lab4-modern/             现代向量实验与模型合同
```

## 交付验收

已在隔离检出中恢复并核对 106 个源码仓库，重新构建和运行四个默认 RTL 配置；详见 [验收报告](../specs/verifications/COURSE_BRANCH_VERIFY.md) 与 [机器可读摘要](../specs/COURSE_BRANCH_STATUS.json)。这些记录说明测试范围，不代替你在新环境中重新构建和运行。
