# Lab1 4.1 重新构建核对

当前 mix.c 使用 -O0、RV32I/ILP32 强制重新编译；Sodor5StageConfig 的 USE_FULL_BYPASSING 为 true。make run-binary exit=0。当前 tracer 的 CPI、Cycles、Instructions、Bubbles、Branch/Jump、Branch、Jump 与 lab1-wip.md 中 #4 记录完全一致。

未修改学生源码或 tracer。构建、运行日志及旧结果备份：`.local/experiments/lab1-mix-recheck-20261118-173605`。

保存的 mix.dump 中 main 有 bnez 和 bge 两条循环内条件分支；偶数迭代执行 14 条机器指令，奇数迭代执行 13 条，均包含 2 条条件分支。其余指令包括局部变量的 load/store、循环计数及其他运算。
