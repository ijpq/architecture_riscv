# Worksheet 2.B：当前控制表的测试副本

来自 2026-11-01 对话中的完整控制表。只统一 `Rs1/Rs2/Rd` 为 `rs1/rs2/rd`，将未使用的 Next State 空格填为 `*`，去掉省略号和尾部空行；有效控制值及全部 don’t-care 保持原样。原作业文件不作覆盖。

测试前提：非空、按 4 B 对齐的无符号 32 位数组；rs2 指向数组末尾后一元素的位置，地址不回绕；rs1 是可写寄存器，rd 不与 rs1/rs2 重合。尚未解决源/目的寄存器重合的实现问题。

PseudoCode 只用于说明，执行由控制字段决定。地址比较可破坏 A/B，因为后续会重新取得所需值；元素比较必须保留 A，以便更新 rd。

| State | PseudoCode | ldIR | RegSel | RegWr | enReg | ldA | ldB | ALUOp | enALU | ldMA | MemWr | enMem | ImmSel | enImm | µBr | Next State |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FETCH0: | MA := PC; A := PC | * | PC | 0 | 1 | 1 | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | IR := Mem | 1 | * | 0 | 0 | 0 | * | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| | PC := A+4 | 0 | PC | 1 | 0 | 0 | * | INC_A_4 | 1 | * | 0 | 0 | * | 0 | D | * |
| NOP0: | microbranch back to FETCH0 | * | * | 0 | 0 | * | * | * | 0 | * | 0 | 0 | * | 0 | J | FETCH0 |
| MINV0: | MA := Reg[rs1] | 0 | rs1 | 0 | 1 | * | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | Reg[rd] := Mem[MA]; initialize min as first element | 0 | rd | 1 | 0 | * | * | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| LOOP: | A := Reg[rs1] | 0 | rs1 | 0 | 1 | 1 | * | * | 0 | * | 0 | 0 | * | 0 | N | * |
| | B := Reg[rs2] | 0 | rs2 | 0 | 1 | 0 | 1 | * | 0 | * | 0 | 0 | * | 0 | N | * |
| | SLTU(A,B); jump to NOP0 if A>=B | 0 | * | 0 | 0 | * | * | SLTU | 1 | * | 0 | 0 | * | 0 | EZ | NOP0 |
| | MA := Reg[rs1] | 0 | rs1 | 0 | 1 | * | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | A := Mem[MA] | 0 | * | 0 | 0 | 1 | * | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| | B := Reg[rd] | 0 | rd | 0 | 1 | 0 | 1 | * | 0 | * | 0 | 0 | * | 0 | N | * |
| | SLTU(A,B); jump to ADVANCE if A>=B | 0 | * | 0 | 0 | 0 | * | SLTU | 1 | * | 0 | 0 | * | 0 | EZ | ADVANCE |
| | Reg[rd] := A (COPY_A) | 0 | rd | 1 | 0 | 0 | * | COPY_A | 1 | * | 0 | 0 | * | 0 | N | * |
| ADVANCE: | A := Reg[rs1] | 0 | rs1 | 0 | 1 | 1 | * | * | 0 | * | 0 | 0 | * | 0 | N | * |
| | Reg[rs1] := A+4 (INC_A_4); jump to LOOP | 0 | rs1 | 1 | 0 | 0 | * | INC_A_4 | 1 | * | 0 | 0 | * | 0 | J | LOOP |
