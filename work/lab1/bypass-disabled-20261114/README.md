# Lab1 3.6：关闭 full bypass

配置：`Sodor5StageConfig`，`USE_FULL_BYPASSING = false`。

源码：`chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/consts.scala`。

计算口径：benchmark `.log` 中的 `mcycle / minstret`，不是 tracer 的整段执行统计。

构建日志、逐项运行日志和修改前完整 `.out`/`.log` 备份：

`.local/experiments/lab1-bypass-20261114-222234`

构建确认重新编译了 Sodor Scala 源码、生成 RTL 并重新链接模拟器；前后文件哈希见相邻 JSON。

七项 `make run-binary` 均 exit=0，关闭前后各 benchmark 的 minstret 相同。当前配置保留 false。

| Benchmark | mcycle（关闭） | minstret | CPI（关闭） | CPI（开启，原日志） |
| --- | ---: | ---: | ---: | ---: |
| dhrystone | 422546 | 213530 | 1.978860 | 1.306744 |
| median | 8356 | 4257 | 1.962885 | 1.396288 |
| multiply | 39638 | 20902 | 1.896374 | 1.585064 |
| qsort | 238136 | 123509 | 1.928086 | 1.398886 |
| rsort | 407782 | 171134 | 2.382823 | 1.065755 |
| towers | 6317 | 4232 | 1.492675 | 1.089556 |
| vvadd | 4222 | 2418 | 1.746071 | 1.246898 |
