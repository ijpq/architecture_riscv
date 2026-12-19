# CS152 学习分支交接

更新日期：2026-10-21。用途：让下一位接手者直接使用已交付的课程与环境，避免重新排查已解决问题、覆盖学生代码或误报原版 Lab4 已恢复。

> 2026-12-14 补注：本文只交接**环境与源码**，其中的分支、提交和 Git 状态是 10-21 的快照。接手**讲解**请读 [辅导约定](TUTORING.md)、[学习路线](../course/ROADMAP.md) 的分步路线和 [学习进度](../PROGRESS.md)。

## 1. 结论与当前任务

- 项目目录：`/home/tangke/cs152`。
- 当前分支：`learn/cs152-complete`；最新提交：`740a927`。
- 用户最初要求调查“只有第一个实验能跑”，随后要求恢复全部实验环境，再要求一个包含讲义、作业、实验的完整学习分支；这些工作已按**现代 Lab4 替代路线**交付。
- 用户明确接受独立现代 RVV 实验，不要求把它伪装成原版；明确允许选择性整理并提交课程分支，**不推送远端**。
- 最新请求是“写交接文档”。本文件是本次新增工作，**尚未提交**，不在 `740a927` 中；本次未改实验源码，也未执行新的提交或推送。
- 下一步应等待用户选择学习阶段或后续维护任务，不要重新启动整轮环境恢复。

## 2. 优先阅读的入口

| 目的 | 文件 |
|---|---|
| 开始学习、了解覆盖范围 | [课程总入口](../course/README.md) |
| 按讲次边学边做 | [逐讲路线](../course/ROADMAP.md) |
| 中文概念与缺失讲义补课 | [中文导读](../course/notes/README.md) |
| 原件及出处 | [原件索引](../course/originals/README.md)、[来源与权利边界](../course/ORIGINS.md) |
| 书面作业与实验 | [HW1–5](../course/assignments/README.md)、[Lab1–5](../course/labs/README.md) |
| 新检出恢复、源码快照边界 | [SOURCES.md](../course/SOURCES.md) |
| Java、工具链及统一命令 | [本地环境指南](LOCAL_ENVIRONMENT.md) |
| 现代向量实验及模型局限 | [现代 Lab4](../lab4-modern/README.md) |
| 最终交付证据 | [验收报告](../specs/verifications/COURSE_BRANCH_VERIFY.md)、[机器摘要](../specs/COURSE_BRANCH_STATUS.json) |

根 `readme.md` 已提交课程导航，但下方 `FROM SCRATCH` 是早期历史记录，不是当前安装入口。

## 3. 已交付材料及不能夸大的部分

- 原始 PDF 共 **56 份**，大小、SHA-256 与 PDF 结构已检查。
- Spring 2023 讲义 **25 份：L01–L19、L21–L26**；另有 HW1–5、四份手册、五份实验指导、12 份讨论题、三份试卷、参考卡及一份旧学期虚拟化补充讲义。
- 镜像未发现 **L20、disc05**。已提供明确标注的本地补课与文本自测，不声称还原了官方原件或官方 L20 标题。
- disc13 是 20 页扫描件，可阅读，但未完整 OCR；不可宣称所有 PDF 均可全文检索。
- 中文材料含逐讲路线、八组概念导读、文本自测、报告模板和五份实验指南。
- 这是跨年份的自学整理版，不是 Berkeley 官方单学期发行版：Lab1 为 2023 体系，Lab2/3 为 2022，Lab5 为较早版本。
- 学生 TODO、预测器、Mystery 探索、Spectre 攻击及向量练习仍由学生完成。环境检查通过不等于作业完成。
- 不含官方评分服务或授权 SPEC CPU2006 数据；公开镜像不代表已取得再发布许可，不要擅自推送。

## 4. 当前工具和源码布局

统一入口：`scripts/cs152-local/cs152`。使用它的 sbt/Make 兼容包装，不要直接换成系统 Java 17 或任意新版硬件库。

当前机器默认工具位置：

| 工具 | 位置或说明 |
|---|---|
| Java | Java 11，默认 `/usr/lib/jvm/java-11-openjdk-amd64` |
| Conda 工具目录 | `/home/tangke/cs152/chipyard/.conda-env` |
| RV64 裸机工具 | 上述目录下 `riscv-tools/` |
| RV32 工具 | `.local/tools/xpack-riscv-none-elf-gcc-12.2.0-3/bin/` |
| 现代实验 Linux 编译器 | `/usr/bin/riscv64-linux-gnu-gcc`，验收版本为 11.4 |
| 现代模拟器 | gem5 `v25.1.0.1`，固定提交 `c8222cc67a399bfc01e8658dd14b30d5bfd634f9` |

`env.sh` 从脚本位置推导项目根，不改变调用者目录；支持 `CS152_CONDA`、`CS152_RISCV`、`CS152_JAVA_HOME`、`CS152_RV32_GCC`、`CS152_RV32_OBJDUMP` 覆盖。另建 worktree 时必须显式指向宿主已安装工具，不能假设新检出自动包含 Conda。

六个归档在 `course/sources/`，合计 **193,229,149 字节**，恢复 **106 个浅 Git 仓库**：

| 包 | 目标 |
|---|---|
| `lab1` | `chipyard-cs152-sp23/` |
| `lab2` | `edu_cs152/lab2/` |
| `lab3` | `edu_cs152/lab3/` |
| `lab4-original` | `edu_cs152/lab4/`，仅保留原练习与数据 |
| `lab5` | `edu_cs152/lab5/` |
| `rv32-reference` | `chipyard/toolchains/riscv-tools/riscv-tests/` |

固定版本、哈希与工作树修改见 [源码清单](../course/sources/manifest.json)。包内有必要浅 Git 元数据，但没有完整历史、私有配置、hooks、凭据、Conda 或构建输出。

## 5. 恢复和复验命令

在当前目录检查，不需要重装：

```bash
cd /home/tangke/cs152
source scripts/cs152-local/env.sh
scripts/cs152-local/cs152 env
python3 course/fetch_materials.py
python3 course/source_bundle.py check
python3 -m unittest discover -s course -p 'test_*.py' -v
python3 -m unittest discover -s scripts/cs152-local -p 'test_*.py' -v
scripts/cs152-local/cs152 doctor all --lab4 modern
```

以上单元测试验收基线为 **11 + 52 = 63 项**。本机现代路线 doctor 基线为 **21 项 RTL + 11 项现代运行 = 32/32**。这是已有验收记录；本次写交接文档没有重跑长时间构建，不应更新其时间戳冒充新测。

新检出先按 SOURCES.md 准备外部工具，再运行：

```bash
python3 course/source_bundle.py restore
python3 course/fetch_materials.py
source scripts/cs152-local/env.sh
# 继续按各 Lab 指南执行 setup / build / benchmarks / run，最后 doctor。
```

`restore` 遇到非空目录输出 **KEEP**：不覆盖、不删除、不合并，也不保证旧目录已经完整。怀疑缺依赖时另建检出验证，不能删学生目录重来。源码恢复不等于构建；新检出没有模拟器或 PASS 证据时，doctor 应报告尚未就绪。

以默认 Lab1 为例，重建与实际运行分开：

```bash
scripts/cs152-local/cs152 build lab1
scripts/cs152-local/cs152 benchmarks lab1
scripts/cs152-local/cs152 run lab1 "$CS152_BUILT_BMARKS/towers.riscv"
```

一次运行不满足所有配置的 doctor 检查；其余命令按 Lab 指南执行。RTL 可能较慢，超时必须记为未通过，不能只放宽判定或删除失败日志。

## 6. 验证究竟证明了什么

| 范围 | 已有证据 |
|---|---|
| 原件与文档 | 56 PDF 校验；交付时 20 篇相关 Markdown 的 164 个本地链接通过 |
| 源码快照 | 六包检查通过；106 仓库 HEAD/浅历史/对象完整性，以及 19,986 个源码文件或符号链接条目逐项一致 |
| 新检出 Lab1 | `Sodor1StageConfig` 重新构建，新编 towers 通过，mcycle=4225、minstret=4232 |
| 新检出 Lab2 | `CS152RocketConfig` 重新构建，directed/ccbench/GAPBS 编译，新编 transpose 通过 |
| 新检出 Lab3 | `CS152BaselineBoomConfig` 重新构建，BOOM 探针通过，cycles=2132、instret=261 |
| 新检出 Lab5 | `Lab5MESIDualRocketConfig` 重新构建，双核 vvadd/matmul 通过，43201/477178 cycles |
| 其他已有配置 | 本机完整 doctor 另核验 21 项 RTL 与 11 项现代运行，不宣称每个配置都在此次新检出冷构建过 |

隔离构建复用了宿主工具链和下载缓存，没有复制宿主 simulator、Scala target 或 C++ 对象。它不是空白操作系统或全离线安装验证；此次课程交付隔离测试也没有重新冷构建 gem5。

本机证据位置：

- `.local/logs/course-final-*.log`：测试、原件、doctor、最终树校验。
- `.local/logs/course-isolated-*.log`：隔离构建和运行。
- `.local/evidence/`：运行与编译指纹；源码、ELF、模拟器或日志变动后应重新验收。
- `.local/course-checkout/`：实际源码构建、运行过的隔离目录。
- `.local/course-pristine/`：最终 `740a927` 检出并恢复过源码的目录。

这些是本机临时产物，不属于可检出的预置 PASS。状态 JSON 的 `verified_source_commit` 为 `58822b3`；`740a927` 是后续说明/验收文档提交，两者不要混淆。

## 7. 已解决问题与仍需明确的模型边界

- **冷构建依赖闭包**：归档已补 `api-config-chipsalliance`、`rocket-dsp-utils`、Lab2 开放基准/FPGA 壳、RV32 `env/encoding.h`。不要回退到早期较小但不完整的归档。
- **Lab1 临时目录**：Make 设置 `.java_tmp` 却不创建；统一 CLI 已在构建前创建。不是重新安装 Java 才能解决的问题。
- **旧构建系统**：保留对应 Scala/Chisel/FIRRTL 代际，用本地 sbt 包装与 C++17/Verilator 兼容参数。Lab5 正常 Make 会先生成 FIRRTL JAR，聚合 `sbt compile` 不等价于该入口。
- **现代 Lab4 的 FU 路由**：实际 O3 发射使用 `cpu.instQueues[0].fuPool`，不是另挂的 `cpu.fuPool`。已修复并加回归测试，依赖链延迟 1→8 后真实周期为 598→1069。见 [根因与回归记录](../specs/bugs/BUG-LAB4-FU-ROUTING.md)。
- **原版 Lab4 仍不可用**：现代版是 RVV 1.0/gem5，非 RVV 0.10 的定制 timing Spike，也不是 DLEN/lane/chaining 数值复刻。默认原版 doctor 非零属于明确保留的限制；学习路线显式传 `--lab4 modern`。
- **统计口径**：GAPBS 的秒数按模拟周期以 1GHz 归一化，不是宿主墙钟；性能报告必须注明模型。

## 8. Git 状态与不能动的用户文件

本次开始时已核对的状态如下；**不是要求清理的清单**：

```text
 m chipyard
 D cs152-chipyard
 M local.sh
 M readme.md
?? .pi/
?? cs152
?? lab2.pdf
```

`cs152` 指向 `/home/tangke/nas/cs152/`。根 `readme.md` 只选择性提交了课程导航和历史安装警示，工作区仍保留之前的环境说明；这不是遗漏提交全部修改的理由。

- 不运行 `git reset --hard`、`git clean`、全目录 checkout/restore 或未获许可的 stash。
- 不用 `git add .` 混入上述文件、NAS、Conda、缓存和凭据。
- 不在根目录执行递归 `submodule update`：旧 Gitlinks 可能指向私有仓库，课程使用独立源码快照恢复。
- `synth/BramDwc`、`behav/BramDwc` 的旧符号链接循环警告不在本任务修复范围，不要为消除警告改动无关工程。
- 没有用户授权委派代理或推送远端；此前没有独立 reviewer，不要把自审表述为独立审查。
- 本文件仍是未提交新增文件；若以后需要提交，只选择明确属于交接的文件。

## 9. 关键提交与接手顺序

| 提交 | 作用 |
|---|---|
| `740a927` | 最终课程导航、恢复路径修正、验收报告与机器摘要 |
| `58822b3` | 新检出依赖闭包、`.java_tmp` 修复及最终源码包 |
| `be0e67b` | 课程原件、中文学习路线、实验指南和环境工具收录 |
| `1f40e82` | 安全源码恢复工具；之前两个测试提交是刻意保留的 RED 阶段 |

接手后：

1. 核对分支、HEAD 和工作区；先读课程总入口与验收报告，不重新搜索所有旧材料。
2. 带学时从 ROADMAP 的对应阶段进入，先跑基线，再由学生完成开放任务。
3. 改源码后先重新编译、实际运行，再检查指纹；现代模块还要求编译记录与源码一致，不能给旧 ELF 签新源码的 PASS。
4. 维护源码包时先读源码清单与恢复器测试；不要用 `pack` 覆盖已有归档，更不要通过重新恢复覆盖学生答案。
5. 需要更改路线、提交额外用户文件、公开推送或并行代理时，先取得相应授权。

文档自身的最小检查：

```bash
# verify: 本文应保持为可独立阅读的短交接，并指向现有权威文档。
test -f docs/HANDOFF.md
wc -l docs/HANDOFF.md
git diff --check
```
