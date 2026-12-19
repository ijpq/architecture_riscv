#!/usr/bin/env python3
"""Sodor rv32_5stage datapath drawn as a code map.

Every wire carries the Scala identifier that holds it, and every block carries a
badge with its line range:  d:NNN = rv32_5stage/dpath.scala,  c:NNN = rv32_5stage/cpath.scala.
Line numbers were taken from chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala
(USE_FULL_BYPASSING = true branch, consts.scala:21).
Render: see render.sh (python3 draw.py, then headless Chrome for PNG/PDF).
"""
from pathlib import Path

W, H = 3100, 1720
NAME = "03-five-stage-code-map"
out, dots = [], []

DATA = "#222222"
CTRL = "#1b8a3a"
BYP = "#e07000"
REDIR = "#1f5fbf"
KILL = "#b33333"
REGFILL = "#dbe8fb"
REGLINE = "#2b5aa8"
DCOL = "#6a3fb0"   # dpath.scala badge
CCOL = "#0b7285"   # cpath.scala badge
OCOL = "#8a5a00"   # other files


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def twidth(s, size, mono):
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += size
        else:
            w += size * (0.61 if mono else 0.56)
    return w


def text(x, y, s, size=13, anchor="start", color="#222", weight="normal", mono=False, bg=False):
    fam = "DejaVu Sans Mono, monospace" if mono else "Noto Sans CJK SC, sans-serif"
    if bg:
        w = twidth(s, size, mono)
        x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        out.append(f'<rect x="{x0 - 3}" y="{y - size}" width="{w + 6}" height="{size + 5}" fill="white"/>')
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
               f'font-weight="{weight}" font-family="{fam}">{esc(s)}</text>')


def badge(x, y, s, anchor="start", size=10):
    """Line-range tag. Prefix decides the color: d: dpath, c: cpath, anything else: other file."""
    col = DCOL if s.startswith("d:") else CCOL if s.startswith("c:") else OCOL
    w = twidth(s, size, True) + 8
    x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
    out.append(f'<rect x="{x0}" y="{y - size - 2}" width="{w}" height="{size + 7}" rx="3" fill="white" '
               f'stroke="{col}" stroke-width="1.2"/>')
    out.append(f'<text x="{x0 + 4}" y="{y + 1}" font-size="{size}" fill="{col}" font-weight="bold" '
               f'font-family="DejaVu Sans Mono, monospace">{esc(s)}</text>')
    return x0 + w


def name(x, y, s, size=10, anchor="start", color=DATA, bg=True, weight="bold"):
    text(x, y, s, size, anchor=anchor, color=color, mono=True, bg=bg, weight=weight)


def wire(pts, color=DATA, width=1.6, arrow=True, dash=None):
    d = " ".join(f"{x},{y}" for x, y in pts)
    # White halo: a later wire visibly cuts an earlier one, so a crossing without a dot reads as "not connected".
    out.append(f'<polyline points="{d}" fill="none" stroke="white" stroke-width="{width + 6}" '
               f'stroke-linejoin="round" stroke-linecap="butt"/>')
    da = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#arr-{color[1:]})"' if arrow else ""
    out.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da}{mk} '
               f'stroke-linejoin="round"/>')


def dot(x, y, color=DATA):
    dots.append(f'<circle cx="{x}" cy="{y}" r="4.2" fill="{color}"/>')


def box(x, y, w, h, title=None, stroke="#333", fill="white", tsize=13, mono_title=False):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
               f'stroke-width="1.5" rx="3"/>')
    if title:
        text(x + 7, y + 19, title, tsize, weight="bold", mono=mono_title)


def mux(x, y0, y1, w=34, inset=20, inputs=()):
    out.append(f'<polygon points="{x},{y0} {x + w},{y0 + inset} {x + w},{y1 - inset} {x},{y1}" '
               f'fill="#f3f3f3" stroke="#333" stroke-width="1.6"/>')
    for yy, lab in inputs:
        text(x + 3, yy + 4, lab, 9, mono=True, color="#555")
    return x + w, (y0 + y1) / 2


BW = 124


def pipereg(x, title, prefix, cells, tag, en):
    out.append(f'<rect x="{x}" y="{BAR0}" width="{BW}" height="{BAR1 - BAR0}" fill="{REGFILL}" '
               f'stroke="{REGLINE}" stroke-width="2"/>')
    cx = x + BW / 2
    out.append(f'<polygon points="{cx - 8},{BAR1} {cx},{BAR1 - 12} {cx + 8},{BAR1}" fill="none" '
               f'stroke="{REGLINE}" stroke-width="1.4"/>')
    text(cx, BAR0 - 8, f"{title}  {prefix}", 12, anchor="middle", color=REGLINE, weight="bold", bg=True)
    for yy, lab in cells:
        out.append(f'<line x1="{x}" y1="{yy}" x2="{x + BW}" y2="{yy}" stroke="{REGLINE}" stroke-width="0.6" '
                   f'stroke-dasharray="2,3"/>')
        text(cx, yy - 5, lab, 10, anchor="middle", color=REGLINE, mono=True, weight="bold")
    badge(cx, BAR1 + 18, tag, anchor="middle")
    for i, s in enumerate(en):
        text(cx, BAR1 + 34 + i * 14, s, 10, anchor="middle", color=CTRL)


# ------------------------------------------------------------------ geometry
BAR0, BAR1 = 262, 1040
R_IR, R_OP1, R_ALU, R_OP2, R_RS2 = 310, 360, 470, 550, 710
R_PC, R_RD, R_INST, R_CTRL, R_VALID = 870, 905, 940, 975, 1010
Y_EXC, Y_JALR, Y_BRJ, Y_PCSEL = 104, 122, 140, 160
Y_BEX, Y_BMEM, Y_BWB = 188, 206, 224
B1, B2, B3, B4 = 612, 1402, 2052, 2622
BAND0, BAND1 = 1120, 1300

out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
out.append("<defs>")
for c in (DATA, CTRL, BYP, REDIR, KILL):
    out.append(f'<marker id="arr-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" '
               f'markerWidth="10" markerHeight="10" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="{c}"/></marker>')
out.append("</defs>")
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')

STAGES = (("IF", 15, B1 - 10, "d:121-205"), ("DEC", B1 + BW + 10, B2 - 10, "d:209-353"),
          ("EXE", B2 + BW + 10, B3 - 10, "d:355-421"), ("MEM", B3 + BW + 10, B4 - 10, "d:423-478"),
          ("WB", B4 + BW + 10, W - 15, "d:481-494"))
for nm, x0, x1, tag in STAGES:
    out.append(f'<rect x="{x0}" y="52" width="{x1 - x0}" height="{BAR1 + 50 - 52}" fill="#f6f8fb" '
               f'stroke="#e2e6ee"/>')
    text((x0 + x1) / 2 - 40, 78, nm, 16, anchor="middle", color="#666", weight="bold")
    badge((x0 + x1) / 2 - 15, 77, tag)
text(15, 34, "图 3（2026-12-01）｜Sodor rv32_5stage 代码对照图：线上写变量名，方框旁写行号", 21, weight="bold")
text(980, 34, "d:N = rv32_5stage/dpath.scala 第 N 行   c:N = rv32_5stage/cpath.scala 第 N 行"
     "   画的是 USE_FULL_BYPASSING = true 的分支（d:268-290）", 13, color="#555")

# ================================================================== IF
mo, _ = mux(110, 200, 380, w=30, inputs=[(225, "EXC"), (265, "JALR"), (305, "BRJ"), (350, "PC_4")])
name(30, 400, "if_pc_next", 11)
badge(30, 418, "d:163-166")
text(30, 440, "fence.i 改写", 9, color="#666")
badge(30, 458, "d:170-173", size=9)
wire([(mo, 290), (190, 290)])
box(190, 270, 70, 40, fill=REGFILL, stroke=REGLINE)
text(225, 295, "PC", 14, anchor="middle", weight="bold", color=REGLINE)
name(225, 262, "if_reg_pc", 11, anchor="middle", color=REGLINE)
badge(225, 330, "d:68, 156-159", anchor="middle")

box(310, 236, 125, 112, "io.imem", mono_title=True)
text(316, 276, "req.bits.addr", 10, mono=True)
text(316, 290, " := if_reg_pc", 10, mono=True, color="#555")
badge(316, 312, "d:176-179")
text(316, 336, "resp → if_buffer_in", 9, mono=True, color="#555")
wire([(260, 290), (310, 290)])
dot(282, 290)

box(455, 250, 105, 170)
name(462, 270, "if_buffer_out", 9, bg=False)
text(462, 284, "Queue(1, flow)", 9, mono=True, color="#555")
badge(462, 302, "d:127-134", size=9)
name(462, 342, "if_pc_buffer_out", 9, bg=False)
badge(462, 360, "d:136-142", size=9)
text(462, 404, "ready = !dec_stall", 8, mono=True, color=CTRL)
text(462, 414, "  && !full_stall", 8, mono=True, color=CTRL)
wire([(435, R_IR), (455, R_IR)])
wire([(282, 290), (282, 380), (455, 380)])
dot(282, 380)
km, _ = mux(574, 285, 345, w=16, inset=10)
wire([(560, R_IR), (574, R_IR)])
wire([(566, 470), (566, 330), (574, 330)])
text(566, 484, "BUBBLE", 9, anchor="middle", mono=True, color="#555")
text(582, 278, "kill?", 9, anchor="middle", color=KILL, weight="bold")
wire([(km, R_IR), (B1, R_IR)])
wire([(560, 392), (594, 392), (594, R_PC), (B1, R_PC)])
wire([(560, 410), (586, 410), (586, R_VALID), (B1, R_VALID)], width=1.1)
text(300, 560, "kill? = io.ctl.if_kill || if_reg_killed", 9, mono=True, color=KILL)
text(300, 573, "→ dec_reg_inst := BUBBLE  d:188-192", 9, mono=True, color=KILL)
text(300, 586, "if_reg_killed  d:144-153", 9, mono=True, color=KILL)

wire([(282, 380), (282, 450), (245, 450)])
box(185, 430, 60, 40)
text(215, 456, "+4", 14, anchor="middle", weight="bold")
wire([(185, 450), (98, 450), (98, 350), (110, 350)])
name(185, 492, "if_pc_plus4", 10)
badge(185, 510, "d:161")
text(40, 640, "读法：每一级代码段的末尾，", 11, color="#555")
text(40, 656, "给它右边那根流水线寄存器赋值。", 11, color="#555")
text(40, 672, "IF 段 d:181-205 写 dec_reg_*。", 11, color="#555")

pipereg(B1, "IF/DEC", "dec_reg_*", [(R_IR, "dec_reg_inst"), (R_PC, "dec_reg_pc"), (R_VALID, "dec_reg_valid")],
        "d:71-73, 181-205", ["dec_stall 或 full_stall：保持", "pipeline_kill / if_kill：BUBBLE"])

# ================================================================== DEC
X0 = B1 + BW
SP = 762                                                    # dec_reg_inst spine
wire([(X0, R_IR), (SP, R_IR), (SP, BAND0)], arrow=True)
box(800, 320, 180, 120, "regfile 读口")
badge(880, 339, "d:216-220")
wire([(SP, 360), (800, 360)])
wire([(SP, 420), (800, 420)])
dot(SP, 360); dot(SP, 420)
name(806, 365, "dec_rs1_addr", 10, bg=False)
name(806, 425, "dec_rs2_addr", 10, bg=False)
text(806, 380, "= inst(19,15)  d:210", 9, mono=True, color="#555")
text(806, 404, "= inst(24,20)  d:211", 9, mono=True, color="#555")
badge(800, 458, "regfile.scala:47-48")

box(800, 480, 180, 215, "立即数")
badge(860, 499, "d:233-246")
dot(SP, 520)
wire([(SP, 520), (800, 520)])
IMMS = [(520, "imm_z"), (555, "imm_itype_sext"), (585, "imm_stype_sext"), (615, "imm_sbtype_sext"),
        (645, "imm_utype_sext"), (675, "imm_ujtype_sext")]
for yy, lab in IMMS:
    name(974, yy + 4, lab, 10, anchor="end", bg=False)

# OP2 select (dec_alu_op2): MuxCase order top to bottom, default 0
o2x, o2y = mux(1020, 395, 705, inputs=[(430, "RS2"), (555, "I"), (585, "S"), (615, "SB"), (645, "U"),
                                       (675, "UJ")])
wire([(980, 430), (1020, 430)])
for yy, _ in IMMS[1:]:
    wire([(980, yy), (1020, yy)])
name(1037, 772, "dec_alu_op2", 10, anchor="middle")
badge(1037, 790, "d:249-256", anchor="middle")
name(1037, 808, "io.ctl.op2_sel", 9, anchor="middle", color=CTRL, weight="normal")
name(974, 356, "rf_rs1_data", 10, anchor="end", bg=False)
name(974, 426, "rf_rs2_data", 10, anchor="end", bg=False)

# wires into the three bypass muxes (inputs drawn in MuxCase order; the last one is the default)
wire([(980, 360), (1110, 360), (1110, 413), (1220, 413)])                 # rf_rs1_data -> OP1 default
wire([(980, 520), (1000, 520), (1000, 288), (1220, 288)])                 # imm_z       -> OP1
wire([(X0, R_PC), (B2, R_PC)])                                            # dec_reg_pc  -> DEC/EXE
dot(1085, R_PC)
wire([(1085, R_PC), (1085, 313), (1220, 313)])                            # dec_reg_pc  -> OP1
wire([(o2x, o2y), (1095, o2y), (1095, 575), (1220, 575)])                 # dec_alu_op2 -> OP2 default
dot(995, 430)
wire([(995, 430), (995, 745), (1220, 745)])                               # rf_rs2_data -> RS2 default

XB = {"EX": 1140, "MEM": 1158, "WB": 1176}
OP1_IN = (338, 363, 388)
OP2_IN = (500, 525, 550)
RS2_IN = (670, 695, 720)
for i, k in enumerate(("EX", "MEM", "WB")):
    lane = (Y_BEX, Y_BMEM, Y_BWB)[i]
    wire([(XB[k], lane), (XB[k], RS2_IN[i])], color=BYP, width=2.4, arrow=False)
for i, k in enumerate(("EX", "MEM", "WB")):
    for ys in (OP1_IN, OP2_IN, RS2_IN):
        wire([(XB[k], ys[i]), (1220, ys[i])], color=BYP, width=2.4)
        if ys is not RS2_IN:
            dot(XB[k], ys[i], BYP)

op1x, _ = mux(1220, 270, 450, inputs=[(288, "IMZ"), (313, "PC"), (338, "EX"), (363, "MEM"), (388, "WB"),
                                      (413, "rs1")])
op2x, _ = mux(1220, 480, 620, inputs=[(500, "EX"), (525, "MEM"), (550, "WB"), (575, "op2")])
rs2x, _ = mux(1220, 650, 770, inputs=[(670, "EX"), (695, "MEM"), (720, "WB"), (745, "rs2")])
wire([(op1x, R_OP1), (B2, R_OP1)])
wire([(op2x, R_OP2), (B2, R_OP2)])
wire([(rs2x, R_RS2), (B2, R_RS2)])
for yy, nm, tg in ((R_OP1, "dec_op1_data", "d:271-277"), (R_OP2, "dec_op2_data", "d:279-283"),
                   (R_RS2, "dec_rs2_data", "d:285-289")):
    name(1262, yy + 20, nm, 10)
    badge(1262, yy + 38, tg)
name(1262, R_OP1 + 54, "io.ctl.op1_sel", 9, color=CTRL, weight="normal")
text(1262, R_OP2 + 54, "op2_sel===OP2_RS2", 8, mono=True, color=CTRL)
text(1262, R_OP2 + 65, "才取旁路", 9, color=CTRL)
text(1262, R_RS2 + 54, "不查 op2_sel", 9, color=CTRL)

# rd, inst, ctrl, valid -> bubble mux -> DEC/EXE
dot(SP, R_RD); dot(SP, R_INST)
wire([(SP, R_RD), (1300, R_RD)])
name(775, R_RD - 6, "dec_wbaddr = inst(11,7)", 10)
badge(950, R_RD - 5, "d:212")
wire([(SP, R_INST), (1300, R_INST)])
name(775, R_INST - 6, "dec_reg_inst", 10)
wire([(1250, BAND0), (1250, R_CTRL), (1300, R_CTRL)], color=CTRL, dash="6,4")
name(1243, R_CTRL + 22, "io.ctl.*", 10, anchor="end", color=CTRL)
wire([(X0, R_VALID), (1300, R_VALID)], width=1.1)
box(1300, 885, 46, 140, fill="#fff3f3", stroke=KILL)
text(1323, 945, "bubble", 10, anchor="middle", color=KILL, weight="bold", mono=True)
text(1323, 962, "?", 13, anchor="middle", color=KILL, weight="bold")
for yy in (R_RD, R_INST, R_CTRL, R_VALID):
    wire([(1346, yy), (B2, yy)], color=CTRL if yy == R_CTRL else DATA, dash="6,4" if yy == R_CTRL else None,
         width=1.1 if yy == R_VALID else 1.6)
name(775, 1062, "清零: (dec_stall && !full_stall) || pipeline_kill  d:303-315", 9, color=KILL, bg=False,
     weight="normal")
name(775, 1076, "清零: dec_kill  d:329-339      照拷 pc/op1/op2/rs2  d:319-327", 9, color=KILL, bg=False,
     weight="normal")
name(SP + 6, BAND0 - 32, "io.dat.dec_inst", 10, color=CTRL)
badge(SP + 6, BAND0 - 14, "d:503")

pipereg(B2, "DEC/EXE", "exe_reg_*",
        [(R_OP1, "exe_reg_op1_data"), (R_OP2, "exe_reg_op2_data"), (R_RS2, "exe_reg_rs2_data"),
         (R_PC, "exe_reg_pc"), (R_RD, "exe_reg_wbaddr"), (R_INST, "exe_reg_inst"), (R_CTRL, "exe_reg_ctrl_*"),
         (R_VALID, "exe_reg_valid")], "d:75-93, 303-353", ["full_stall：保持", "dec_stall / kill：送 bubble"])

# ================================================================== EXE
X0 = B2 + BW
alu = "1610,290 1700,360 1700,520 1610,590 1610,465 1630,445 1610,425"
out.append(f'<polygon points="{alu}" fill="#f3f3f3" stroke="#333" stroke-width="1.8"/>')
text(1662, 450, "ALU", 15, anchor="middle", weight="bold")
wire([(X0, R_OP1), (1610, R_OP1)])
wire([(X0, R_OP2), (1610, R_OP2)])
name(1598, 266, "alu_fun = exe_reg_ctrl_alu_fun", 9, color=CTRL, weight="normal")
text(1598, 280, "exe_alu_op1/op2  d:357-358", 9, mono=True, color="#555")
wire([(1700, 440), (1945, 440)])
name(1708, 433, "exe_alu_out", 10)
badge(1708, 416, "d:365-378")
dot(1905, 440, BYP)
wire([(1905, 440), (1905, Y_BEX), (XB["EX"], Y_BEX)], color=BYP, width=2.4, arrow=False)
# JALR target
wire([(1700, 492), (1725, 492)])
name(1702, 524, "exe_adder_out  d:362", 9, weight="normal")
box(1725, 477, 48, 30)
text(1749, 497, "&~1", 12, anchor="middle", mono=True)
wire([(1773, 492), (1845, 492), (1845, Y_JALR), (75, Y_JALR), (75, 265), (110, 265)], color=REDIR, width=2.2)
# BR/JAL target
dot(1580, R_OP2)
wire([(1580, R_OP2), (1580, 615), (1760, 615)])
dot(1730, R_PC)
wire([(1730, R_PC), (1730, 642), (1760, 642)])
box(1760, 600, 45, 58)
text(1782, 636, "+", 18, anchor="middle", weight="bold")
wire([(1805, 628), (1825, 628), (1825, Y_BRJ), (90, Y_BRJ), (90, 305), (110, 305)], color=REDIR, width=2.2)
name(1745, 676, "exe_brjmp_target", 9)
badge(1745, 693, "d:381-382")
# branch compare (d:504-506), operands are op1 and rs2
dot(1545, R_OP1)
wire([(1545, R_OP1), (1545, 770), (1600, 770)])
dot(1560, R_RS2)
wire([(1560, R_RS2), (1560, 795), (1600, 795)])
box(1600, 752, 112, 60)
name(1606, 770, "io.dat.exe_br_*", 9, bg=False)
text(1606, 784, "op1 vs rs2", 9, mono=True, color="#555")
badge(1606, 805, "d:504-506", size=9)
wire([(1656, 812), (1656, BAND0)], color=CTRL, dash="5,3")
text(1662, 845, "eq/lt/ltu", 9, mono=True, color=CTRL)
dot(1690, R_CTRL, CTRL)
wire([(1690, R_CTRL), (1690, BAND0)], color=CTRL, dash="5,3")
name(1696, 1062, "io.dat.exe_br_type", 9, color=CTRL)
badge(1696, 1078, "d:507", size=9)
# PC+4 for the link value, and the PC4 select before EXE/MEM
dot(1880, R_PC)
wire([(1880, R_PC), (1880, 830)])
box(1860, 795, 40, 35)
text(1880, 818, "+4", 12, anchor="middle", weight="bold")
wire([(1880, 795), (1880, 500), (1945, 500)])
name(1875, 760, "exe_pc_plus4", 9, anchor="end")
badge(1875, 776, "d:392", anchor="end", size=9)
wm, _ = mux(1945, 420, 520, w=26, inset=14, inputs=[(440, "ALU"), (500, "PC4")])
text(1958, 540, "wb_sel==WB_PC4", 8, anchor="middle", color=CTRL, mono=True)
badge(1958, 556, "d:407", anchor="middle", size=9)
wire([(wm, R_ALU), (B3, R_ALU)])
for yy in (R_RS2, R_PC, R_RD, R_INST, R_CTRL, R_VALID):
    wire([(X0, yy), (B3, yy)], color=CTRL if yy == R_CTRL else DATA, dash="6,4" if yy == R_CTRL else None,
         width=1.1 if yy == R_VALID else 1.6)

pipereg(B3, "EXE/MEM", "mem_reg_*",
        [(R_ALU, "mem_reg_alu_out"), (R_RS2, "mem_reg_rs2_data"), (R_PC, "mem_reg_pc"), (R_RD, "mem_reg_wbaddr"),
         (R_INST, "mem_reg_inst"), (R_CTRL, "mem_reg_ctrl_*"), (R_VALID, "mem_reg_valid")],
        "d:96-111, 394-421", ["full_stall：保持", "pipeline_kill：清控制位"])

# ================================================================== MEM
X0 = B3 + BW
box(2245, 420, 150, 150, "io.dmem", mono_title=True)
badge(2320, 439, "d:512-516")
text(2251, 474, "req.bits.addr", 9, mono=True)
text(2251, 544, "req.bits.data", 9, mono=True)
text(2389, 500, "resp.bits.data", 9, anchor="end", mono=True)
text(2251, 562, "req.valid = mem_val", 8, mono=True, color=CTRL)
badge(2245, 590, "memory.scala:193-195 写使能")
dot(2205, R_ALU)
wire([(X0, R_ALU), (2245, R_ALU)])
wire([(2205, R_ALU), (2205, 400), (2470, 400)])
wire([(2205, R_ALU), (2205, 655), (2245, 655)])
wire([(X0, R_RS2), (2220, R_RS2), (2220, 540), (2245, 540)])
wire([(2395, 496), (2470, 496)])
box(2245, 620, 150, 150, "csr (CSRFile)")
badge(2251, 700, "d:427-437")
text(2251, 659, "rw.wdata", 9, mono=True)
text(2389, 674, "rw.rdata", 9, anchor="end", mono=True)
text(2389, 714, "evec", 9, anchor="end", mono=True)
text(2271, 762, "pc", 9, anchor="middle", mono=True)
text(2320, 762, "inst", 9, anchor="middle", mono=True)
text(2369, 762, "cmd", 9, anchor="middle", mono=True)
wire([(X0, R_PC), (2271, R_PC), (2271, 770)])
wire([(X0, R_INST), (2320, R_INST), (2320, 770)])
dot(2369, R_CTRL, CTRL)
wire([(2369, R_CTRL), (2369, 770)], color=CTRL, dash="6,4")
wire([(2395, 670), (2430, 670), (2430, 548), (2470, 548)])
wire([(2395, 710), (2445, 710), (2445, Y_EXC), (60, Y_EXC), (60, 225), (110, 225)], color=REDIR, width=2.2)
wb, _ = mux(2470, 380, 560, w=28, inset=20, inputs=[(400, "ALU"), (496, "MEM"), (548, "CSR")])
text(2484, 372, "mem_reg_ctrl_wb_sel", 9, anchor="middle", color=CTRL, mono=True, bg=True)
wire([(wb, R_ALU), (B4, R_ALU)])
name(2504, R_ALU - 7, "mem_wbdata", 10)
badge(2504, R_ALU + 22, "d:472-477")
dot(2590, R_ALU, BYP)
wire([(2590, R_ALU), (2590, Y_BMEM), (XB["MEM"], Y_BMEM)], color=BYP, width=2.4, arrow=False)
for yy in (R_RD, R_CTRL, R_VALID):
    wire([(X0, yy), (B4, yy)], color=CTRL if yy == R_CTRL else DATA, dash="6,4" if yy == R_CTRL else None,
         width=1.1 if yy == R_VALID else 1.6)
text(2385, 820, "csr.io.rw.wdata := mem_reg_alu_out  d:431", 9, mono=True, color="#555")
text(2385, 834, "exception_target := csr.io.evec  d:437", 9, mono=True, color=REDIR)
text(2385, 848, "csr.io.retire := wb_reg_valid  d:434", 9, mono=True, color="#555")

pipereg(B4, "MEM/WB", "wb_reg_*",
        [(R_ALU, "wb_reg_wbdata"), (R_RD, "wb_reg_wbaddr"), (R_CTRL, "wb_reg_ctrl_rf_wen"),
         (R_VALID, "wb_reg_valid")], "d:114-117, 483-494", ["full_stall：valid、rf_wen 清 0"])

# ================================================================== WB
X0 = B4 + BW
box(2810, 420, 250, 150, "regfile 写口")
badge(2925, 439, "d:221-223")
text(2816, 474, "io.wdata := wb_reg_wbdata", 9, mono=True)
text(2816, 514, "io.waddr := wb_reg_wbaddr", 9, mono=True)
text(2816, 544, "io.wen   := wb_reg_ctrl_rf_wen", 9, mono=True)
badge(2810, 592, "regfile.scala:37-40")
text(2810, 612, "拍尾上升沿写入，x0 不写；与 DEC 读口是同一个 regfile", 10, color="#555")
wire([(X0, R_ALU), (2810, R_ALU)])
dot(2780, R_ALU, BYP)
wire([(2780, R_ALU), (2780, Y_BWB), (XB["WB"], Y_BWB)], color=BYP, width=2.4, arrow=False)
wire([(X0, R_RD), (2790, R_RD), (2790, 510), (2810, 510)])
wire([(X0, R_CTRL), (2800, R_CTRL), (2800, 540), (2810, 540)], color=CTRL, dash="6,4")

# ================================================================== cpath band
out.append(f'<rect x="34" y="{BAND0}" width="{W - 49}" height="{BAND1 - BAND0}" fill="#eef7f1" '
           f'stroke="#b9dcc4"/>')
text(44, BAND0 + 24, "cpath.scala", 15, color=CCOL, weight="bold", mono=True)
text(44, BAND0 + 44, "CtlPath 模块", 12, color=CCOL)
text(44, BAND0 + 62, "与 dpath 的连线：", 11, color="#555")
text(44, BAND0 + 78, "core.scala:29-30", 10, color=OCOL, mono=True)
text(44, BAND0 + 94, "c.io.ctl <> d.io.ctl", 9, color="#555", mono=True)
text(44, BAND0 + 108, "同一拍的导线", 10, color="#555")
text(44, BAND0 + 124, "信号清单 c:22-46", 10, color="#555")

CB = [  # x, w, title, tag, lines
    (700, 290, "译码表 csignals", "c:63-131",
     ["ListLookup(io.dat.dec_inst, ...)  c:64", "拆成 cs_br_type, cs_op1_sel,", "cs_op2_sel, cs_rf_wen, cs_mem_en ...",
      "c:130-131"]),
    (1010, 330, "io.ctl 输出（DEC 当拍）", "c:253-284",
     ["op1_sel, op2_sel → DEC 选择器", "alu_fun, wb_sel, rf_wen, mem_val/fcn/typ,",
      "csr_cmd(c:280), br_type → bubble? → exe_reg_ctrl_*"]),
    (1360, 330, "stall 检测", "c:157-250",
     ["io.ctl.dec_stall := stall  c:229-231, 253", "load-use 或 exe_reg_is_csr",
      "io.ctl.full_stall  c:248-250, 254", "cpath 另存一份 exe/mem/wb_reg_wbaddr c:166-205"]),
    (1710, 330, "分支判断（EX 当拍）", "c:134-149",
     ["ctrl_exe_pc_sel → io.ctl.exe_pc_sel  c:255", "ifkill  c:148  → io.ctl.if_kill",
      "deckill c:149  → io.ctl.dec_kill", "pipeline_kill 优先 → PC_EXC  c:135"]),
    (2060, 380, "异常", "c:151-153, 270-275",
     ["io.ctl.pipeline_kill := csr_eret", "  || mem_exception || csr_interrupt  c:153",
      "io.ctl.mem_exception  c:270", "（检测在 MEM，见 csr 方框）"]),
]
for x, w, title, tag, lines in CB:
    box(x, BAND0 + 12, w, BAND1 - BAND0 - 24, stroke=CCOL)
    text(x + 8, BAND0 + 32, title, 13, weight="bold", color=CCOL)
    badge(x + w - 8, BAND0 + 31, tag, anchor="end")
    for i, s in enumerate(lines):
        text(x + 8, BAND0 + 56 + i * 16, s, 10, mono=True, color="#333")
# exe_pc_sel goes under the band, up the left edge, to the Next-PC mux select
wire([(1875, BAND1 - 12), (1875, BAND1 + 14), (24, BAND1 + 14), (24, Y_PCSEL), (125, Y_PCSEL), (125, 209)],
     color=CTRL, dash="6,4", width=1.8)
name(400, BAND1 + 18, "io.ctl.exe_pc_sel  (c:255) → Next-PC mux 的选择端 (d:163)", 10, color=CTRL)

# ================================================================== lane labels (white background)
name(150, Y_EXC + 4, "exception_target := csr.io.evec  d:437  -> PC_EXC", 11, color=REDIR)
name(700, Y_JALR + 4, "exe_jump_reg_target := exe_adder_out & ~1  d:383  -> PC_JALR", 11, color=REDIR)
name(700, Y_BRJ + 4, "exe_brjmp_target := exe_reg_pc + exe_reg_op2_data  d:381-382  -> PC_BRJMP", 11, color=REDIR)
name(150, Y_PCSEL + 4, "io.ctl.exe_pc_sel（来自 cpath 分支判断，经左侧绕上来）", 11, color=CTRL)
name(1200, Y_BEX + 4, "EX bypass: exe_alu_out", 11, color=BYP)
name(1950, Y_BMEM + 4, "MEM bypass: mem_wbdata", 11, color=BYP)
name(2640, Y_BWB + 4, "WB bypass: wb_reg_wbdata", 11, color=BYP)

out.extend(dots)

# ================================================================== legend and index
ly = BAND1 + 56
text(15, ly, "图例", 14, weight="bold")
for i, (c, da, w, lab) in enumerate([(DATA, None, 1.6, "数据"), (CTRL, "6,4", 1.6, "控制（io.ctl / io.dat）"),
                                     (BYP, None, 2.4, "旁路：回到 DEC 的 3 个选择器"),
                                     (REDIR, None, 2.2, "PC 重定向目标：回到 IF")]):
    x = 70 + i * 300
    wire([(x, ly - 5), (x + 50, ly - 5)], color=c, width=w, dash=da)
    text(x + 60, ly, lab, 12)
x = 1300
for s in ("d:N", "c:N", "regfile.scala:N"):
    x = badge(x, ly - 1, s) + 6
text(x + 4, ly, "= 该文件第 N 行。黑体等宽字 = Scala 里的变量名，可以直接 grep。"
     "选择器输入从上到下 = MuxCase 里的顺序，最下面一路是默认值。实心圆点 = 相连。", 12)

idx = [
    ("dpath.scala 按位置查", [
        ("d:65-118", "全部流水线寄存器的声明（Reg / RegInit），按级分组"),
        ("d:121-205", "IF：取指缓冲、if_reg_pc 更新、Next-PC 选择器、dec_reg_* 赋值"),
        ("d:209-353", "DEC：取字段、regfile 读口、立即数、3 个旁路选择器、exe_reg_* 赋值（含 bubble）"),
        ("d:355-421", "EXE：ALU、跳转目标、misaligned 检查、mem_reg_* 赋值"),
        ("d:423-478", "MEM：CSRFile、中断沿检测、数据 misaligned、WB 选择器 mem_wbdata"),
        ("d:481-494", "WB：wb_reg_* 赋值"),
        ("d:499-516", "送给 cpath 的 io.dat.*，以及 io.dmem 请求"),
    ]),
    ("cpath.scala 与其他文件", [
        ("c:22-46", "CtlToDatIo：cpath 送给 dpath 的全部控制信号"),
        ("c:63-131", "译码表 ListLookup 和 cs_* 拆分"),
        ("c:134-155", "分支判断、if_kill / dec_kill、pipeline_kill"),
        ("c:157-254", "stall（load-use、CSR）与 full_stall（D$ 未命中）"),
        ("c:253-284", "io.ctl.* 赋值"),
        ("core.scala:29-30", "cpath 与 dpath 的 io.ctl / io.dat 连线"),
        ("memory.scala:193-195", "common/：数据口写使能 dport_wen"),
    ]),
]
for col, (title, rows) in enumerate(idx):
    x0 = 15 + col * 1050
    text(x0, ly + 42, title, 16, weight="bold")
    for i, (tg, s) in enumerate(rows):
        badge(x0, ly + 70 + i * 26, tg, size=12)
        text(x0 + 205, ly + 70 + i * 26, s, 14)
text(2130, ly + 42, "证据边界", 16, weight="bold")
for i, s in enumerate(["行号按 2026-12-01 当前源码核对；源码改动后行号会漂移。",
                       "这是读代码画的图，不是新的仿真结果。",
                       "只画 USE_FULL_BYPASSING = true（consts.scala:21）；",
                       "关掉时 d:291-300 的选择器没有旁路，cpath 改用 c:233-245 停顿。",
                       "imem 取指、CSR 内部、调试端口没有展开。"]):
    text(2130, ly + 70 + i * 26, s, 14, color="#555")

out.append("</svg>")
here = Path(__file__).resolve().parent
svg = "\n".join(out)
(here / f"{NAME}.svg").write_text(svg)
(here / f"{NAME}.html").write_text(
    f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0}}@page{{size:{W}px {H}px;margin:0}}</style>'
    + svg)
print("ok")
