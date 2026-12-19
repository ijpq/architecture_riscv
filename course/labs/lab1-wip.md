# 3.3.3
我认为随着流水线深度增加，周期数会增加，数据依赖一般通过 bypass 解决，分支会增加周期数，因为可能插入 bubble。

3 stage

mcycle = 4816
minstret = 4232
[UART] UART0 is here (stdin/stdout).
EXIT 0 (21.3s)

1 stage

mcycle = 4225
minstret = 4232
[UART] UART0 is here (stdin/stdout).
EXIT 0 (19.8s)

5 stage

mcycle = 4611
minstret = 4232
[UART] UART0 is here (stdin/stdout).
EXIT 0 (29.3s)

----

# 3.4

以下结果来自 `Sodor1StageConfig`。程序在 `.log` 中打印的计数器结果如下，统计范围由程序的 `setStats` 调用确定：

| Benchmark | mcycle | minstret |
| --- | ---: | ---: |
| rsort | 171127 | 171134 |
| qsort | 123502 | 123509 |
| multiply | 20895 | 20902 |
| median | 4250 | 4257 |
| dhrystone | 213523 | 213530 |
| vvadd | 2411 | 2418 |
| towers | 4225 | 4232 |

dhrystone 还打印了 `Microseconds for one run through Dhrystone: 427` 和 `Dhrystones per Second: 2341`。

下面的指令比例图则来自 `tracer.py` 对模拟器 `.out` 执行记录的统计。tracer 从退休 PC 到达 `0x80000000` 开始计数，其统计区间与上表不同；不能用下面的比例乘以上表的 `minstret` 来还原分类指令数。

![Sodor1StageConfig 七个 benchmark 的动态指令组成](../../work/lab1/instruction-mix-20261113/instruction-mix.png)

| Benchmark | Tracer 总指令数 | Arithmetic | Load/Store | Branch/Jump | Misc |
| --- | ---: | ---: | ---: | ---: | ---: |
| dhrystone | 234050 | 40.50% | 35.80% | 23.15% | 0.55% |
| median | 17097 | 35.18% | 32.13% | 31.99% | 0.69% |
| multiply | 50244 | 63.20% | 4.83% | 31.68% | 0.29% |
| qsort | 236174 | 38.34% | 31.52% | 29.84% | 0.31% |
| rsort | 374705 | 59.58% | 34.91% | 4.37% | 1.14% |
| towers | 15321 | 33.56% | 49.74% | 15.94% | 0.77% |
| vvadd | 12657 | 45.78% | 30.78% | 22.50% | 0.93% |

原始分类计数见 [instruction-mix.csv](../../work/lab1/instruction-mix-20261113/instruction-mix.csv)。表中百分比经过四舍五入。

## Which benchmark has the highest arithmetic intensity?

根据题目要求观察 instruction mix，我选择 **multiply**：它的 Arithmetic 指令占比最高，约 63.20%，Load/Store 占比最低，约 4.83%，因此从指令组成看最偏向计算。

但严格意义上的算术强度是“运算量 / 指定存储层级传输的字节数”，不等于“算术指令数 / 总指令数”。tracer 的 Arithmetic 类还包含整数逻辑、移位、地址计算等，不能直接当作 FLOPs；图中也没有缓存或主存实际流量。因此，这里是依据指令组成作出的定性选择，尚不能证明严格 Roofline 意义下的算术强度排序。

## Which benchmark seems most likely to be memory bound?

仅根据 instruction mix，我选择 **towers** 作为最值得进一步检查的候选：它的 Load/Store 占比最高，约 49.74%，而 Arithmetic 占比约 33.56%。

访存指令多并不必然说明实际执行受内存限制。是否 memory bound 还取决于访问延迟、数据复用、可用带宽以及能否用独立工作隐藏等待。确认瓶颈需要实际存储系统的停顿或流量等证据，不能只凭这张比例图确定。

## Which benchmark seems most likely to be dependent on branch predictor performance?

仅根据图中的 Branch/Jump 占比，我初步选择 **median**：它的比例约 31.99%，略高于 multiply 的 31.68%。

分支预测的作用是提前选择后续取指方向，预测准确时可以减少等待；预测错误时需要丢弃错误路径上的工作并恢复。它影响性能，不改变程序应有的执行结果。

Branch/Jump 占比高意味着控制转移更频繁，但实际收益还取决于条件分支与跳转的组成、预测错误率和错误预测代价。高频但容易预测的分支，未必比低频却难以预测的分支更影响性能。因此，median 是基于当前图表的初步判断，不是确定的瓶颈结论。

# 3.5

## Overall CPI

题目要求沿用 RV32 单阶段处理器测出的指令组成，估算假设的新机器。程序、输入及 ISA 保持不变，只改变各类指令的平均执行周期，因此沿用 tracer 的动态指令数量和比例，不沿用原处理器的实测周期数。

设 Arithmetic、Load/Store、Other 的指令比例分别为 `f_A`、`f_M`、`f_O`，其中 Other 包括 Branch/Jump 和 Misc。题目给出的各类平均 CPI 分别是 1、2、1.5，所以：

```text
original overall CPI = 1 × f_A + 2 × f_M + 1.5 × f_O
```

也可以先将分类指令数乘以对应平均 CPI，求出预计总周期数，再除以总指令数。以 rsort 为例：

| 类别 | 动态指令数 | 假设的平均 CPI | 预计周期数 |
| --- | ---: | ---: | ---: |
| Arithmetic | 223249 | 1 | 223249 |
| Load/Store | 130792 | 2 | 261584 |
| Other | 16374 + 4290 = 20664 | 1.5 | 30996 |
| 合计 | 374705 | — | 515829 |

```text
original overall CPI = 515829 / 374705 ≈ 1.376627
```

这是题目假设下新机器的预计 CPI，不是单阶段模拟器实测的 CPI。

## Relative performance

如果 Load/Store 的平均 CPI 从 2 降到 1，其他条件保持不变：

```text
new overall CPI = 1 × f_A + 1 × f_M + 1.5 × f_O
```

执行时间为 `指令数 × overall CPI × 每周期时间`。同一 benchmark 在修改前后的指令数相同，因此：

```text
speedup = 原执行时间 / 新执行时间
        = (原 CPI × 原周期时间) / (新 CPI × 新周期时间)

周期时间不变时：
speedup = 原 CPI / 新 CPI

周期时间增加 30% 时：
speedup = 原 CPI / (新 CPI × 1.3)
```

仍以 rsort 为例：

```text
new overall CPI = (223249 + 130792 + 30996) / 374705
                = 385037 / 374705 ≈ 1.027574

周期时间不变：speedup = 515829 / 385037 ≈ 1.3397
周期时间增加 30%：speedup = 515829 / (385037 × 1.3) ≈ 1.0305
```

前一种情况性能提升约 33.97%，后一种仍提升约 3.05%。这里的性能变化是 `speedup − 1`，不等于执行时间缩短的百分比。

各 benchmark 的结果如下，全部使用 CSV 中的整数计数计算，最后再四舍五入：

| Benchmark | 原 CPI | 新 CPI | 周期时间不变的加速比 | 周期时间增加 30% 的加速比 | 增加周期时间后的性能变化 |
| --- | ---: | ---: | ---: | ---: | ---: |
| dhrystone | 1.476524 | 1.118502 | 1.3201 | 1.0155 | +1.55% |
| median | 1.484763 | 1.163420 | 1.2762 | 0.9817 | −1.83% |
| multiply | 1.208154 | 1.159870 | 1.0416 | 0.8013 | −19.87% |
| qsort | 1.465911 | 1.150732 | 1.2739 | 0.9799 | −2.01% |
| rsort | 1.376627 | 1.027574 | 1.3397 | 1.0305 | +3.05% |
| towers | 1.580902 | 1.083545 | 1.4590 | 1.1223 | +12.23% |
| vvadd | 1.424982 | 1.117168 | 1.2755 | 0.9812 | −1.88% |

周期时间不变时，七个 benchmark 都能受益。若周期时间增加 30%，只有 **dhrystone、rsort、towers** 仍然受益，其余四个变慢。

原因是周期时间变长会影响所有指令，只有 Load/Store 的周期数减少。要抵消这个代价，原、新 CPI 之比必须大于 1.3。towers 的 Load/Store 比例最高，收益最大；multiply 的 Load/Store 比例很低，节省的周期不足以抵消周期时间的增加。

# 3.6

我查看了dpath.scala #271-#277的代码，这里是DC stage op1前面mux的代码，当alu out 的reg addr = dc stage rs1 addr，并且这个reg不是x0， EX stage产生的reg wb write enable有效时，mux选择alu out.


5 stage开启了fully bypass, 因此，相比于1stage, 周期数增加，但SPC second per cycle无法量化分析。1 stage中，每个指令1个cycle, 这样的话，不存在hazard, 那么程序指令数等于cycles。

计算dhrystone的cpi.
279029/213530 = 1.3067

计算median cpi.
5944/4257=1.396

计算multiply cpi.
33131/20902=1.585

计算qsort cpi.
1.3988

计算rsort cpi.
1.0657

towers cpi.
1.0895

vvadd cpi.
1.2468

但是，之前1stage processor的结果中，cpi不等于1. 相比于1stage, 根据tracer结果，确实5 stage的cycles都是增长了。


关闭full bypass之后, 结果在/home/tangke/cs152/work/lab1/bypass-disabled-20261114/README.md.
根据这个统计结果, 每个benchmark的cpi都增加了. 因此, full bypass的性能比interlock的更好. 如果full bypass导致SPC增加25%. 那么, 

execution time of interlock / execution time of full bypass (speedup)
dhrystone:
1 spc * 1.9788 / 1.25 spc * 1.3067 = 1.2114
median:
1 spc * 1.9628 / 1.25 spc * 1.3962 = 1.12465263
multiply:
1 spc * 1.8963 / 1.25 spc * 1.5850 = 0.95712303
qsort:
1 spc * 1.9280 / 1.25 spc * 1.3988 = 1.10265942
rsort:
1 spc * 2.3828 / 1.25 spc * 1.0657 = 1.78872103
towers:
1 spc * 1.4926 / 1.25 spc * 1.0895 = 1.09598899
vvadd:
1 spc * 1.7460 / 1.25 spc * 1.2468 = 1.12030799

因此, 只有multiply会因为25%的spc增加, 性能损失, 其他的benchmark仍能获得性能提升.


# 3.7
As to percentage increase in he total number of instructions that have to be executed under the new design, I should know how many ld/st instructions in each benchmark at first. Then, replace number of ld/st instruction with adding twice that count. I can get percentage increase in this way.

I concern only nonzero offset in combined ld and st inst, since those inst bring a `add` inst to help finish the non zero offset calculation.
Therefore,

dhrystone:
Instruction Count Summary:
  Total Instructions          : 234050
  Total LD/ST Instructions    : 83795
  Total Arithmetic Instructions: 94784
  Total Branch/Jump Instructions: 54194
  Total Misc Instructions     : 1277

Load/Store Offset Details:
  zero Offset LD/ST Count  : 28018
  Non-zero Offset Load Count  : 32330
  Non-zero Offset Store Count : 23447
  % of Non-zero Offset Loads  : 38.58 %
  % of Non-zero Offset Stores : 27.98 %


median:

Instruction Count Summary:
  Total Instructions          : 17097
  Total LD/ST Instructions    : 5494
  Total Arithmetic Instructions: 6015
  Total Branch/Jump Instructions: 5470
  Total Misc Instructions     : 118

Load/Store Offset Details:
  zero Offset LD/ST Count  : 2625
  Non-zero Offset Load Count  : 2636
  Non-zero Offset Store Count : 233
  % of Non-zero Offset Loads  : 47.98 %
  % of Non-zero Offset Stores : 4.24 %

  
multiply:

Instruction Count Summary:
  Total Instructions          : 50244
  Total LD/ST Instructions    : 2426
  Total Arithmetic Instructions: 31753
  Total Branch/Jump Instructions: 15917
  Total Misc Instructions     : 148

Load/Store Offset Details:
  zero Offset LD/ST Count  : 1347
  Non-zero Offset Load Count  : 795
  Non-zero Offset Store Count : 284
  % of Non-zero Offset Loads  : 32.77 %
  % of Non-zero Offset Stores : 11.71 %

qsort:

Instruction Count Summary:
  Total Instructions          : 236174
  Total LD/ST Instructions    : 74437
  Total Arithmetic Instructions: 90539
  Total Branch/Jump Instructions: 70470
  Total Misc Instructions     : 728

Load/Store Offset Details:
  zero Offset LD/ST Count  : 33502
  Non-zero Offset Load Count  : 31353
  Non-zero Offset Store Count : 9582
  % of Non-zero Offset Loads  : 42.12 %
  % of Non-zero Offset Stores : 12.87 %

rsort:

Instruction Count Summary:
  Total Instructions          : 374705
  Total LD/ST Instructions    : 130792
  Total Arithmetic Instructions: 223249
  Total Branch/Jump Instructions: 16374
  Total Misc Instructions     : 4290

Load/Store Offset Details:
  zero Offset LD/ST Count  : 81567
  Non-zero Offset Load Count  : 30457
  Non-zero Offset Store Count : 18768
  % of Non-zero Offset Loads  : 23.29 %
  % of Non-zero Offset Stores : 14.35 %

towers:

Instruction Count Summary:
  Total Instructions          : 15321
  Total LD/ST Instructions    : 7620
  Total Arithmetic Instructions: 5141
  Total Branch/Jump Instructions: 2442
  Total Misc Instructions     : 118

Load/Store Offset Details:
  zero Offset LD/ST Count  : 2305
  Non-zero Offset Load Count  : 2821
  Non-zero Offset Store Count : 2494
  % of Non-zero Offset Loads  : 37.02 %
  % of Non-zero Offset Stores : 32.73 %

vvadd:

Instruction Count Summary:
  Total Instructions          : 12657
  Total LD/ST Instructions    : 3896
  Total Arithmetic Instructions: 5795
  Total Branch/Jump Instructions: 2848
  Total Misc Instructions     : 118

Load/Store Offset Details:
  zero Offset LD/ST Count  : 2720
  Non-zero Offset Load Count  : 939
  Non-zero Offset Store Count : 237
  % of Non-zero Offset Loads  : 24.10 %
  % of Non-zero Offset Stores : 6.08 %

for dhrystone benchmark, add amount of non-zero offset ld/st inst to total inst, it turns to 234050 + (83795-28018)  = 289827. Then, keep number of ld/st inst unchanged, but add number of non-zero offset ld/st inst to Rtype inst, since  this new design require 1 time more `add` to be inserted into pipeline. 
Finally, with new design, 
Total inst: 289827
Total LD/ST inst: 83795
Total Arithmetic Instructions: 94784 + 83795-28018
Total Branch/Jump Instructions: 54194
Total Misc Instructions     : 1277

The percentages of various LD/ST  inst is zero offset ld/st is 28018, non-zero offset ld/st is 55777.

Percentage increase in number of insts have to be executed is 289827/234050 = 1.23831233, in other words, 23.8312%.

let's calculate percentage of each inst.
ld/st inst: 0.28912075
arithmetic inst: 0.51948576
branch/jmp inst: 0.18698741
misc inst: 0.00440608

When it turns to giving quantitative performance analysis, it's best to compare execution time.

speedup = old cpi * old inst * old cycle time / (new cpi * new inst * new cycle time).


If we wish new design is better , it has to make speedup is larger than 1.

old cpi * old spc / (new cpi * new spc) * (234050/289827)> 1

old cpi * old spc / (new cpi * new spc) > 1.23831233

new spi / old spi < 0.80755071, in other words, if execution of each instruction is faster about 20%, new design is better. But, I can't determine if it is by far.


# 4

# 4.1

```c
int main(void)
{
    for (int x = 0; x <10e2; x++) 
    {
        int y = 0;
        y = (x & 1) == 0 ? y+1: y+2;
    }
    /* TODO: Write your code here */
    return 0;
}
```
```asm

80001048 <main>:
// program initial state
80001048:	fe010113          	addi	sp,sp,-32
8000104c:	00812e23          	sw	s0,28(sp)
80001050:	02010413          	addi	s0,sp,32
80001054:	fe042623          	sw	zero,-20(s0) // int x = 0
80001058:	0380006f          	j	80001090 <main+0x48>
// loop body
8000105c:	fe042423          	sw	zero,-24(s0) // int y = 0
80001060:	fec42783          	lw	a5,-20(s0) // load latest x
80001064:	0017f793          	andi	a5,a5,1 // x & 1
80001068:	00079863          	bnez	a5,80001078 <main+0x30> //  (x & 1) == 0. 
8000106c:	fe842783          	lw	a5,-24(s0) // load y to a5 again, since a5 may take conditional threshold value earlier
80001070:	00178793          	addi	a5,a5,1 // y++
80001074:	00c0006f          	j	80001080 <main+0x38>
80001078:	fe842783          	lw	a5,-24(s0) // load y
8000107c:	00278793          	addi	a5,a5,2 // y += 2
80001080:	fef42423          	sw	a5,-24(s0) // save y
80001084:	fec42783          	lw	a5,-20(s0) // load x to a5
80001088:	00178793          	addi	a5,a5,1  // increase x by 1 at the end of each iteration
8000108c:	fef42623          	sw	a5,-20(s0) // save x
// for loop conditional point
80001090:	fec42703          	lw	a4,-20(s0) // load latest x
80001094:	3e700793          	li	a5,999 // load conditional threshold
80001098:	fce7d2e3          	bge	a5,a4,8000105c <main+0x14> // if threshold >= x, jump
// epilogue
8000109c:	00000793          	li	a5,0 // return 0
800010a0:	00078513          	mv	a0,a5 // return 0
800010a4:	01c12403          	lw	s0,28(sp) // restore fram pointer
800010a8:	02010113          	addi	sp,sp,32 // restore stack pointer
800010ac:	00008067          	ret

```

现在这个代码对应的结果是:
```
Stats:

CPI          : 1.517
IPC          : 0.659
Cycles       : 20676
Instructions : 13628
Bubbles      : 7049

Instruction Breakdown:
% Arithmetic  : 29.902 %
% Ld/St       : 51.541 %
% Ld/St wi 0 off: 0.000%
% Branch/Jump : 18.535 %
% Branch      : 14.698 %
% Jump      : 3.838 %
% Misc.       : 0.022 %
% non_zero_Offset LD  : 29.366 %
% non_zero_Offset_ST  : 22.175 %

Instruction Count Summary:
  Total Instructions          : 13628
  Total LD/ST Instructions    : 7024
  Total Arithmetic Instructions: 4075
  Total Branch Instructions: 2003
  Total Jump Instructions: 523
  Total Misc Instructions     : 3

Load/Store Offset Details:
  zero Offset LD/ST Count  : 0
  Non-zero Offset Load Count  : 4002
  Non-zero Offset Store Count : 3022
  % of Non-zero Offset Loads  : 56.98 %
  % of Non-zero Offset Stores : 43.02 %

这个代码中, ratio of branch to non-branch is 2003/(13628-2003) = 0.17230108. CPI is 1.517;

代码改为:

```c
int main(void)
{
    int y = 0;
    for (int x = 0; x <10e2; (((x++) & 1) == 0) ? y++:y--) 
    {
        if ((x & 7) == 0) 
        y = (x & 1) == 0 ? y+1: y+2;
        else 
        y = (x & 1) != 0 ? y+1: y+2;
    }
    /* TODO: Write your code here */
    return 0;
}
```

```asm
80001048 <main>:
80001048:	fe010113          	addi	sp,sp,-32
8000104c:	00812e23          	sw	s0,28(sp)
80001050:	02010413          	addi	s0,sp,32
80001054:	fe042623          	sw	zero,-20(s0)
80001058:	fe042423          	sw	zero,-24(s0)
8000105c:	08c0006f          	j	800010e8 <main+0xa0>
80001060:	fe842783          	lw	a5,-24(s0)
80001064:	0077f793          	andi	a5,a5,7
80001068:	02079663          	bnez	a5,80001094 <main+0x4c>
8000106c:	fe842783          	lw	a5,-24(s0)
80001070:	0017f793          	andi	a5,a5,1
80001074:	00079863          	bnez	a5,80001084 <main+0x3c>
80001078:	fec42783          	lw	a5,-20(s0)
8000107c:	00178793          	addi	a5,a5,1
80001080:	00c0006f          	j	8000108c <main+0x44>
80001084:	fec42783          	lw	a5,-20(s0)
80001088:	00278793          	addi	a5,a5,2
8000108c:	fef42623          	sw	a5,-20(s0)
80001090:	0280006f          	j	800010b8 <main+0x70>
80001094:	fe842783          	lw	a5,-24(s0)
80001098:	0017f793          	andi	a5,a5,1
8000109c:	00078863          	beqz	a5,800010ac <main+0x64>
800010a0:	fec42783          	lw	a5,-20(s0)
800010a4:	00178793          	addi	a5,a5,1
800010a8:	00c0006f          	j	800010b4 <main+0x6c>
800010ac:	fec42783          	lw	a5,-20(s0)
800010b0:	00278793          	addi	a5,a5,2
800010b4:	fef42623          	sw	a5,-20(s0)
800010b8:	fe842783          	lw	a5,-24(s0)
800010bc:	00178713          	addi	a4,a5,1
800010c0:	fee42423          	sw	a4,-24(s0)
800010c4:	0017f793          	andi	a5,a5,1
800010c8:	00079a63          	bnez	a5,800010dc <main+0x94>
800010cc:	fec42783          	lw	a5,-20(s0)
800010d0:	00178793          	addi	a5,a5,1
800010d4:	fef42623          	sw	a5,-20(s0)
800010d8:	0100006f          	j	800010e8 <main+0xa0>
800010dc:	fec42783          	lw	a5,-20(s0)
800010e0:	fff78793          	addi	a5,a5,-1
800010e4:	fef42623          	sw	a5,-20(s0)
800010e8:	fe842703          	lw	a4,-24(s0)
800010ec:	3e700793          	li	a5,999
800010f0:	f6e7d8e3          	bge	a5,a4,80001060 <main+0x18>
800010f4:	00000793          	li	a5,0
800010f8:	00078513          	mv	a0,a5
800010fc:	01c12403          	lw	s0,28(sp)
80001100:	02010113          	addi	sp,sp,32
80001104:	00008067          	ret
```
Stats:

CPI          : 1.610
IPC          : 0.621
Cycles       : 34444
Instructions : 21388
Bubbles      : 13057

Instruction Breakdown:
% Arithmetic  : 33.093 %
% Ld/St       : 42.211 %
% Ld/St wi 0 off: 0.000%
% Branch/Jump : 24.682 %
% Branch      : 18.716 %
% Jump      : 5.966 %
% Misc.       : 0.014 %
% non_zero_Offset LD  : 28.062 %
% non_zero_Offset_ST  : 14.148 %

Instruction Count Summary:
  Total Instructions          : 21388
  Total LD/ST Instructions    : 9028
  Total Arithmetic Instructions: 7078
  Total Branch Instructions: 4003
  Total Jump Instructions: 1276
  Total Misc Instructions     : 3

Load/Store Offset Details:
  zero Offset LD/ST Count  : 0
  Non-zero Offset Load Count  : 6002
  Non-zero Offset Store Count : 3026
  % of Non-zero Offset Loads  : 66.48 %
  % of Non-zero Offset Stores : 33.52 %


在这个新的benchmark中, ratio of branch to non-branch is 0.23025597.
CPI is 1.610; branch指令的比例增加了, 随之, cpi也上涨了.

根据我的理解, 因为每一个branch指令之后, 如果即说明了跳转, 那么已经进入pipeline的指令需要被清除, 这些清除操作需要插入bubble(因为branch后续的指令需要等待分支计算结果,才能决定是否执行), 插入的bubble只造成了cycles增加, 但是不计入instructions. 因此, 造成了cpi的增加. 


因为目前这些对于C代码的限制, 目标是增加branch的比例, 我能想到的就是使每一行有更多的branch, 也就是`?:`运算符.


我是先写了两版C代码, 然后给出第一版disasm, 对他分析. 

在分析完后, 发现, 只有`?:` opr和loop/if中的条件会创造一个branch inst. 那么, 如果要继续提高branch比例, 那么应该在一个语句中的每个表达式中都插入`?:`  , 此外, 尽量减少这类表达式中包含的其他指令, 以提高branch to non branch的比例.

例如这版:
```c
int main(void)
{
    for (int x = 0; (x==0 ? x:x+1) <10e2 ; x==0?1:2)
    {
        x = x  == 0 ? 1: x+1; 
    }
    /* TODO: Write your code here */
    return 0;
}
```

```asm

80001048 <main>:
80001048:	fe010113          	addi	sp,sp,-32
8000104c:	00812e23          	sw	s0,28(sp)
80001050:	02010413          	addi	s0,sp,32
80001054:	fe042623          	sw	zero,-20(s0)
80001058:	0200006f          	j	80001078 <main+0x30>
8000105c:	fec42783          	lw	a5,-20(s0)
80001060:	00078863          	beqz	a5,80001070 <main+0x28>
80001064:	fec42783          	lw	a5,-20(s0)
80001068:	00178793          	addi	a5,a5,1
8000106c:	0080006f          	j	80001074 <main+0x2c>
80001070:	00100793          	li	a5,1
80001074:	fef42623          	sw	a5,-20(s0)
80001078:	fec42783          	lw	a5,-20(s0)
8000107c:	00079a63          	bnez	a5,80001090 <main+0x48>
80001080:	fec42783          	lw	a5,-20(s0)
80001084:	3e87a793          	slti	a5,a5,1000
80001088:	0ff7f793          	zext.b	a5,a5
8000108c:	0100006f          	j	8000109c <main+0x54>
80001090:	fec42783          	lw	a5,-20(s0)
80001094:	3e77a793          	slti	a5,a5,999
80001098:	0ff7f793          	zext.b	a5,a5
8000109c:	fc0790e3          	bnez	a5,8000105c <main+0x14>
800010a0:	00000793          	li	a5,0
800010a4:	00078513          	mv	a0,a5
800010a8:	01c12403          	lw	s0,28(sp)
800010ac:	02010113          	addi	sp,sp,32
800010b0:	00008067          	ret
```

Stats:

CPI          : 1.829
IPC          : 0.547
Cycles       : 22158
Instructions : 12117
Bubbles      : 10042

Instruction Breakdown:
% Arithmetic  : 25.361 %
% Ld/St       : 41.421 %
% Ld/St wi 0 off: 0.000%
% Branch/Jump : 33.193 %
% Branch      : 24.767 %
% Jump      : 8.426 %
% Misc.       : 0.025 %
% non_zero_Offset LD  : 32.995 %
% non_zero_Offset_ST  : 8.426 %

Instruction Count Summary:
  Total Instructions          : 12117
  Total LD/ST Instructions    : 5019
  Total Arithmetic Instructions: 3073
  Total Branch Instructions: 3001
  Total Jump Instructions: 1021
  Total Misc Instructions     : 3

Load/Store Offset Details:
  zero Offset LD/ST Count  : 0
  Non-zero Offset Load Count  : 3998
  Non-zero Offset Store Count : 1021
  % of Non-zero Offset Loads  : 79.66 %
  % of Non-zero Offset Stores : 20.34 %

目标是提高branch to non-branch 比例, 因此,在每一个branch指令相关的地方,减少其他类型指令的可能性, 我将代码修改为:


结果是:
```c
int main(void)
{
    int y = 0;
    for (int x = y== 99 ? 1: 2; (x==y ? x+1:x) <10e2 ; x==y?2: x++)
    {
        x = x  == y ? x+1: x+2; 
    }
    /* TODO: Write your code here */
    return 0;
}
```

Stats:

CPI          : 1.627
IPC          : 0.615
Cycles       : 10540
Instructions : 6479
Bubbles      : 4062

Instruction Breakdown:
% Arithmetic  : 21.840 %
% Ld/St       : 57.046 %
% Ld/St wi 0 off: 0.000%
% Branch/Jump : 21.068 %
% Branch      : 20.636 %
% Jump      : 0.432 %
% Misc.       : 0.046 %
% non_zero_Offset LD  : 46.334 %
% non_zero_Offset_ST  : 10.712 %

Instruction Count Summary:
  Total Instructions          : 6479
  Total LD/ST Instructions    : 3696
  Total Arithmetic Instructions: 1415
  Total Branch Instructions: 1337
  Total Jump Instructions: 28
  Total Misc Instructions     : 3

Load/Store Offset Details:
  zero Offset LD/ST Count  : 0
  Non-zero Offset Load Count  : 3002
  Non-zero Offset Store Count : 694
  % of Non-zero Offset Loads  : 81.22 %
  % of Non-zero Offset Stores : 18.78 %


差不多是我能想到的极限了

# 4.2