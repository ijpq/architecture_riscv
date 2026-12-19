# Worksheet 2.A：已讨论版本的测试副本

来自 2026-10-31 对话中的表格。将“应该为 0”的批注落实为 `0`，统一 `rs2`、`rd`，补齐未使用的 Next State 为 `*`。原作业文件不变。

模拟器读取控制字段；PseudoCode 只用于说明，不参与执行。

| State | PseudoCode | ldIR | RegSel | RegWr | enReg | ldA | ldB | ALUOp | enALU | ldMA | MemWr | enMem | ImmSel | enImm | µBr | Next State |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FETCH0: | MA := PC; A := PC | * | PC | 0 | 1 | 1 | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | IR := Mem[MA] | 1 | * | 0 | 0 | 0 | * | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| | PC := A+4 | 0 | PC | 1 | 0 | 0 | * | INC_A_4 | 1 | * | 0 | 0 | * | 0 | D | * |
| NOP0: | microbranch back to FETCH0 | * | * | 0 | 0 | * | * | * | 0 | * | 0 | 0 | * | 0 | J | FETCH0 |
| MODULOM0: | MA := Reg[rs1] | 0 | rs1 | 0 | 1 | * | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | A := Mem[MA] | 0 | * | 0 | 0 | 1 | * | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| | MA := Reg[rs2] | 0 | rs2 | 0 | 1 | 0 | 0 | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | B := Mem[MA] | 0 | * | 0 | 0 | 0 | 1 | * | 0 | 0 | 0 | 1 | * | 0 | S | * |
| LOOP: | SLTU(A,B); if A < B, jump to DONE | 0 | * | 0 | 0 | 0 | 0 | SLTU | 0 | * | 0 | 0 | * | 0 | NZ | DONE |
| | A := A-B; jump to LOOP | 0 | * | 0 | 0 | 1 | 0 | SUB | 1 | * | 0 | 0 | * | 0 | J | LOOP |
| DONE: | MA := Reg[rd] | 0 | rd | 0 | 1 | 0 | * | * | 0 | 1 | 0 | 0 | * | 0 | N | * |
| | Mem[MA] := A | 0 | * | 0 | 0 | * | * | COPY_A | 1 | 0 | 1 | 0 | * | 0 | S | * |
| | microbranch back to FETCH0 | * | * | 0 | 0 | * | * | * | 0 | * | 0 | 0 | * | 0 | J | FETCH0 |
