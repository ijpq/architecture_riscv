#!/usr/bin/env python3
"""Redraw Figure 1 (Sodor rv32_5stage datapath) as SVG from hand-placed coordinates.

Every wire was checked against
chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/{dpath,cpath}.scala.
Render: see render.sh (python3 draw.py, then headless Chrome for PNG/PDF).
"""
from pathlib import Path

W, H = 2300, 1310
out, dots = [], []

DATA = "#222222"
CTRL = "#1b8a3a"
BYP = "#e07000"
REDIR = "#1f5fbf"
KILL = "#b33333"
REGFILL = "#dbe8fb"
REGLINE = "#2b5aa8"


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


def box(x, y, w, h, title=None, stroke="#333", fill="white", tsize=14):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
               f'stroke-width="1.5" rx="3"/>')
    if title:
        text(x + 8, y + 20, title, tsize, weight="bold")


def mux(x, y0, y1, w=34, inset=20, inputs=()):
    out.append(f'<polygon points="{x},{y0} {x + w},{y0 + inset} {x + w},{y1 - inset} {x},{y1}" '
               f'fill="#f3f3f3" stroke="#333" stroke-width="1.6"/>')
    for yy, lab in inputs:
        text(x + 4, yy + 4, lab, 9, mono=True, color="#555")
    return x + w, (y0 + y1) / 2


def pipereg(x, name, fields, w=30):
    out.append(f'<rect x="{x}" y="{BAR0}" width="{w}" height="{BAR1 - BAR0}" fill="{REGFILL}" '
               f'stroke="{REGLINE}" stroke-width="2"/>')
    cx = x + w / 2
    out.append(f'<polygon points="{cx - 8},{BAR1} {cx},{BAR1 - 12} {cx + 8},{BAR1}" fill="none" '
               f'stroke="{REGLINE}" stroke-width="1.4"/>')
    text(cx, BAR0 - 8, name, 13, anchor="middle", color=REGLINE, weight="bold")
    for yy, lab in fields:
        text(cx, yy - 7, lab, 10, anchor="middle", color=REGLINE, mono=True)


# ------------------------------------------------------------------ geometry
BAR0, BAR1 = 258, 1030
R_IR, R_OP1, R_OP2, R_RS2 = 300, 345, 540, 700
R_PC, R_RD, R_CTRL, R_VALID = 860, 900, 945, 1000
Y_EXC, Y_JALR, Y_BRJ, Y_PCSEL = 104, 122, 140, 160
Y_BEX, Y_BMEM, Y_BWB = 188, 206, 224
X_REG = {"IF/DEC": 480, "DEC/EXE": 1050, "EXE/MEM": 1530, "MEM/WB": 1910}

out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
out.append("<defs>")
for c in (DATA, CTRL, BYP, REDIR, KILL):
    out.append(f'<marker id="arr-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" '
               f'markerWidth="10" markerHeight="10" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="{c}"/></marker>')
out.append("</defs>")
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')

for name, x0, x1 in (("IF", 15, 475), ("DEC", 515, 1045), ("EXE", 1085, 1525), ("MEM", 1565, 1905),
                     ("WB", 1945, 2285)):
    out.append(f'<rect x="{x0}" y="52" width="{x1 - x0}" height="{BAR1 + 30 - 52}" fill="#f6f8fb" '
               f'stroke="#e2e6ee"/>')
    text((x0 + x1) / 2, 76, name, 16, anchor="middle", color="#666", weight="bold")
text(15, 34, "图 1（重绘 2026-11-27）｜Sodor rv32_5stage 数据通路，逐线按 dpath.scala / cpath.scala 核对", 21,
     weight="bold")

# ------------------------------------------------------------------ IF
mo, _ = mux(110, 200, 380, w=30, inputs=[(225, "EXC"), (265, "JALR"), (305, "BRJ"), (350, "PC+4")])
text(106, 400, "Next-PC mux", 11)
text(106, 414, "(4 inputs)", 11)
box(170, 270, 60, 40, fill=REGFILL, stroke=REGLINE)
text(200, 296, "PC", 14, anchor="middle", weight="bold", color=REGLINE)
text(200, 262, "if_reg_pc", 10, anchor="middle", mono=True, color=REGLINE)
wire([(mo, 290), (170, 290)])
box(275, 250, 90, 90, "I-Mem")
text(283, 296, "addr = PC", 10, mono=True)
wire([(230, 290), (275, 290)])
dot(250, 290)
box(380, 262, 50, 140)
for i, s in enumerate(("fetch", "buffer", "inst", "+ PC", "(1项)")):
    text(405, 282 + i * 16, s, 10, anchor="middle", weight="bold" if i < 2 else "normal")
wire([(365, R_IR), (380, R_IR)])
wire([(250, 290), (250, 385), (380, 385)])
dot(250, 385)
km, _ = mux(448, 285, 345, w=16, inset=10)
text(456, 278, "if_kill", 10, anchor="middle", color=CTRL, mono=True)
wire([(430, R_IR), (448, R_IR)])
wire([(440, 372), (440, 330), (448, 330)])
text(440, 386, "BUBBLE", 9, anchor="middle", mono=True, color="#555")
wire([(km, R_IR), (480, R_IR)])
wire([(430, 392), (462, 392), (462, R_PC), (480, R_PC)])
wire([(430, 397), (455, 397), (455, R_VALID), (480, R_VALID)], width=1.1)
wire([(250, 385), (250, 450), (220, 450)])
box(160, 430, 60, 40)
text(190, 456, "+4", 14, anchor="middle", weight="bold")
wire([(160, 450), (98, 450), (98, 350), (110, 350)])
text(28, 500, "fence.i：if_pc_next := if_reg_pc", 10, mono=True, color="#777")
text(28, 515, "（重取当前 PC，dpath.scala:167-172）", 10, color="#777")
text(28, 545, "取指缓冲的反压/保持见图 2", 10, color="#777")

pipereg(X_REG["IF/DEC"], "IF/DEC", [(R_IR, "inst"), (R_PC, "pc"), (R_VALID, "valid")])
text(495, BAR1 + 22, "en = !dec_stall && !full_stall", 10, anchor="middle", mono=True, color=CTRL)

# ------------------------------------------------------------------ DEC
wire([(510, R_IR), (540, R_IR), (540, 955), (570, 955)])
box(570, 305, 140, 120, "Reg File（读口）")
wire([(540, 345), (570, 345)])
wire([(540, 395), (570, 395)])
text(576, 349, "rs1 = [19:15]", 10, mono=True)
text(576, 399, "rs2 = [24:20]", 10, mono=True)
text(704, 366, "rs1_data", 9, anchor="end", mono=True, color="#555")
text(704, 416, "rs2_data", 9, anchor="end", mono=True, color="#555")
dot(540, 345); dot(540, 395)

box(570, 455, 140, 215, "ImmGen")
wire([(540, 500), (570, 500)])
dot(540, 500)
imms = [(500, "z = zext([19:15])"), (535, "I = sext([31:20])"), (565, "S = sext(..)"),
        (595, "SB = sext(..)·2"), (625, "U = [31:12]<<12"), (655, "UJ = sext(..)·2")]
for yy, lab in imms:
    text(576, yy + 4, lab, 10, mono=True)
text(640, 690, "SB/UJ 已补最低位 0", 10, anchor="middle", color="#555")

o2x, o2y = mux(775, 380, 680, inputs=[(395, "RS2"), (535, "I"), (565, "S"), (595, "SB"), (625, "U"),
                                      (655, "UJ")])
text(792, 700, "op2_sel", 11, anchor="middle", color=CTRL, mono=True)
wire([(710, 395), (775, 395)])
for yy, _ in imms[1:]:
    wire([(710, yy), (775, yy)])

# sources into the three Decode-stage bypass muxes
wire([(710, 345), (725, 345), (725, 268), (935, 268)])                    # rf_rs1  -> OP1
wire([(710, 500), (740, 500), (740, 293), (935, 293)])                    # imm_z   -> OP1
wire([(510, R_PC), (1050, R_PC)])                                         # pc      -> DEC/EXE
dot(850, R_PC)
wire([(850, R_PC), (850, 318), (935, 318)])                               # pc      -> OP1
wire([(o2x, o2y), (825, o2y), (825, 490), (935, 490)])                    # op2 sel -> OP2
dot(755, 395)
wire([(755, 395), (755, 735), (935, 735)])                                # rf_rs2  -> RS2

X_DEX, X_DMEM, X_DWB = 880, 895, 910
OP1_IN = (343, 368, 393)
OP2_IN = (515, 540, 565)
RS2_IN = (660, 685, 710)
for i, xd in enumerate((X_DEX, X_DMEM, X_DWB)):
    lane = (Y_BEX, Y_BMEM, Y_BWB)[i]
    wire([(xd, lane), (xd, RS2_IN[i])], color=BYP, width=2.4, arrow=False)
for i, xd in enumerate((X_DEX, X_DMEM, X_DWB)):
    for ys in (OP1_IN, OP2_IN, RS2_IN):
        wire([(xd, ys[i]), (935, ys[i])], color=BYP, width=2.4)
        if ys is not RS2_IN:
            dot(xd, ys[i], BYP)

op1x, _ = mux(935, 250, 440, inputs=[(268, "rs1"), (293, "imz"), (318, "PC"), (343, "EX"), (368, "MEM"),
                                     (393, "WB")])
op2x, _ = mux(935, 470, 610, inputs=[(490, "op2"), (515, "EX"), (540, "MEM"), (565, "WB")])
rs2x, _ = mux(935, 640, 760, inputs=[(660, "EX"), (685, "MEM"), (710, "WB"), (735, "rs2")])
text(952, 456, "OP1 (6 路)", 10, anchor="middle")
text(952, 626, "OP2 (4 路)", 10, anchor="middle")
text(952, 776, "RS2 (4 路)", 10, anchor="middle")
wire([(op1x, R_OP1), (1050, R_OP1)])
wire([(op2x, R_OP2), (1050, R_OP2)])
wire([(rs2x, R_RS2), (1050, R_RS2)])

box(570, 915, 150, 62, "Decoder (cpath)", tsize=12)
text(578, 952, "sel, alu_fun, rf_wen,", 9, mono=True)
text(578, 966, "mem_*, br_type, csr_cmd", 9, mono=True)
dot(540, R_RD)
wire([(540, R_RD), (975, R_RD)])
text(552, R_RD - 6, "rd = inst[11:7]", 10, mono=True)
wire([(720, R_CTRL), (975, R_CTRL)], color=CTRL, dash="6,4")
wire([(510, R_VALID), (975, R_VALID)], width=1.1)
box(975, 878, 42, 140, fill="#fff3f3", stroke=KILL)
text(996, 935, "bubble", 10, anchor="middle", color=KILL, weight="bold", mono=True)
text(996, 952, "?", 13, anchor="middle", color=KILL, weight="bold")
wire([(1017, R_RD), (1050, R_RD)])
wire([(1017, R_CTRL), (1050, R_CTRL)], color=CTRL, dash="6,4")
wire([(1017, R_VALID), (1050, R_VALID)], width=1.1)

pipereg(X_REG["DEC/EXE"], "DEC/EXE", [(R_OP1, "op1"), (R_OP2, "op2"), (R_RS2, "rs2"), (R_PC, "pc"),
                                      (R_RD, "rd"), (R_CTRL, "inst/ctrl"), (R_VALID, "valid")])

# ------------------------------------------------------------------ EXE
alu = "1170,290 1250,360 1250,500 1170,570 1170,455 1190,435 1170,415"
out.append(f'<polygon points="{alu}" fill="#f3f3f3" stroke="#333" stroke-width="1.8"/>')
text(1222, 440, "ALU", 15, anchor="middle", weight="bold")
text(1210, 590, "alu_fun", 11, anchor="middle", color=CTRL, mono=True)
wire([(1080, R_OP1), (1170, R_OP1)])
wire([(1080, R_OP2), (1170, R_OP2)])
wire([(1250, 430), (1435, 430)])
text(1258, 423, "exe_alu_out", 10, mono=True)
dot(1405, 430, BYP)
wire([(1405, 430), (1405, Y_BEX), (X_DEX, Y_BEX)], color=BYP, width=2.4, arrow=False)
# JALR target: adder output & ~1
wire([(1250, 480), (1272, 480)])
text(1253, 474, "add", 9, mono=True, color="#555")
box(1272, 465, 50, 30)
text(1297, 485, "&~1", 12, anchor="middle", mono=True)
wire([(1322, 480), (1385, 480), (1385, Y_JALR), (75, Y_JALR), (75, 265), (110, 265)], color=REDIR, width=2.2)
# BR/JAL target: pc + op2
dot(1125, R_OP2)
wire([(1125, R_OP2), (1125, 640), (1290, 640)])
dot(1265, R_PC)
wire([(1265, R_PC), (1265, 665), (1290, 665)])
box(1290, 625, 45, 55)
text(1312, 660, "+", 18, anchor="middle", weight="bold")
wire([(1335, 652), (1365, 652), (1365, Y_BRJ), (90, Y_BRJ), (90, 305), (110, 305)], color=REDIR, width=2.2)
text(1290, 617, "pc + op2", 10, mono=True)
# branch compare on op1 and rs2 (dpath.scala:504-506)
dot(1100, R_OP1)
wire([(1100, R_OP1), (1100, 750), (1130, 750)])
dot(1112, R_RS2)
wire([(1112, R_RS2), (1112, 775), (1130, 775)])
box(1130, 730, 100, 60, "Br Comp", tsize=12)
text(1138, 770, "op1 vs rs2", 10, mono=True)
wire([(1230, 760), (1260, 760)], color=CTRL, dash="5,3")
box(1260, 730, 105, 60, "branch logic", stroke=CTRL, tsize=11)
text(1268, 772, "cpath:134-149", 9, mono=True, color=CTRL)
wire([(1365, 745), (1375, 745), (1375, Y_PCSEL), (125, Y_PCSEL), (125, 209)], color=CTRL, dash="6,4", width=1.8)
# link value pc+4 and the PC4 select before EXE/MEM (dpath.scala:407)
dot(1420, R_PC)
wire([(1420, R_PC), (1420, 840)])
box(1400, 805, 40, 35)
text(1420, 828, "+4", 12, anchor="middle", weight="bold")
wire([(1420, 805), (1420, 490), (1435, 490)])
wm, _ = mux(1435, 410, 510, w=26, inset=14, inputs=[(430, "ALU"), (490, "PC4")])
text(1448, 528, "wb_sel", 10, anchor="middle", color=CTRL, mono=True)
text(1448, 541, "==PC4", 10, anchor="middle", color=CTRL, mono=True)
wire([(wm, 460), (1530, 460)])
wire([(1080, R_RS2), (1530, R_RS2)])
wire([(1080, R_PC), (1530, R_PC)])
wire([(1080, R_RD), (1530, R_RD)])
wire([(1080, R_CTRL), (1530, R_CTRL)], color=CTRL, dash="6,4")
wire([(1080, R_VALID), (1530, R_VALID)], width=1.1)

pipereg(X_REG["EXE/MEM"], "EXE/MEM", [(460, "alu_out"), (R_RS2, "rs2"), (R_PC, "pc"), (R_RD, "rd"),
                                      (R_CTRL, "inst/ctrl"), (R_VALID, "valid")])

# ------------------------------------------------------------------ MEM
box(1610, 420, 120, 140, "D-Mem")
text(1616, 464, "addr", 10, mono=True)
text(1616, 534, "wdata", 10, mono=True)
text(1724, 494, "rdata", 10, anchor="end", mono=True)
wire([(1560, 460), (1610, 460)])
dot(1590, 460)
wire([(1590, 460), (1590, 380), (1800, 380)])
wire([(1590, 460), (1590, 640), (1610, 640)])
wire([(1560, R_RS2), (1575, R_RS2), (1575, 530), (1610, 530)])
wire([(1730, 490), (1800, 490)])
box(1610, 600, 120, 140, "CSR File")
text(1616, 644, "wdata", 10, mono=True)
text(1650, 734, "pc", 10, anchor="middle", mono=True)
text(1690, 734, "inst", 10, anchor="middle", mono=True)
text(1724, 654, "rdata", 10, anchor="end", mono=True)
text(1724, 704, "evec", 10, anchor="end", mono=True)
wire([(1560, R_PC), (1650, R_PC), (1650, 740)])
dot(1690, R_CTRL, CTRL)
wire([(1690, R_CTRL), (1690, 740)], color=CTRL, dash="6,4")
wire([(1730, 650), (1760, 650), (1760, 538), (1800, 538)])
wire([(1730, 700), (1785, 700), (1785, Y_EXC), (60, Y_EXC), (60, 225), (110, 225)], color=REDIR, width=2.2)
wb, _ = mux(1800, 360, 560, w=28, inset=20, inputs=[(380, "ALU"), (490, "MEM"), (538, "CSR")])
text(1814, 352, "wb_sel", 11, anchor="middle", color=CTRL, mono=True)
wire([(wb, 460), (1910, 460)])
text(1834, 453, "mem_wbdata", 9, mono=True)
dot(1895, 460, BYP)
wire([(1895, 460), (1895, Y_BMEM), (X_DMEM, Y_BMEM)], color=BYP, width=2.4, arrow=False)
wire([(1560, R_RD), (1910, R_RD)])
wire([(1560, R_CTRL), (1910, R_CTRL)], color=CTRL, dash="6,4")
wire([(1560, R_VALID), (1910, R_VALID)], width=1.1)
text(1705, 785, "CSR 在 MEM 级", 12, color="#555")
text(1705, 803, "（handout 画在 EX）", 11, color="#555")
text(1705, 825, "异常/eret/中断", 11, color=REDIR)
text(1705, 841, "→ pipeline_kill", 11, color=REDIR)

pipereg(X_REG["MEM/WB"], "MEM/WB", [(460, "wbdata"), (R_RD, "rd"), (R_CTRL, "rf_wen"), (R_VALID, "valid")])

# ------------------------------------------------------------------ WB
box(2030, 420, 210, 150, "Reg File（写口）")
text(2038, 464, "wdata", 10, mono=True)
text(2038, 504, "waddr", 10, mono=True)
text(2038, 534, "wen", 10, mono=True)
text(2135, 595, "与 DEC 列的读口是同一个 RF", 11, anchor="middle", color="#555")
text(2135, 612, "时钟沿写入（dpath.scala:221-223）", 11, anchor="middle", color="#555")
wire([(1940, 460), (2030, 460)])
dot(1975, 460, BYP)
wire([(1975, 460), (1975, Y_BWB), (X_DWB, Y_BWB)], color=BYP, width=2.4, arrow=False)
wire([(1940, R_RD), (1995, R_RD), (1995, 500), (2030, 500)])
wire([(1940, R_CTRL), (2010, R_CTRL), (2010, 530), (2030, 530)], color=CTRL, dash="6,4")

# ------------------------------------------------------------------ lane labels (white background)
text(150, Y_EXC + 4, "PC_EXC = csr.evec", 11, color=REDIR, mono=True, weight="bold", bg=True)
text(560, Y_JALR + 4, "PC_JALR = (op1+op2) & ~1", 11, color=REDIR, mono=True, weight="bold", bg=True)
text(560, Y_BRJ + 4, "PC_BRJMP = exe_reg_pc + op2", 11, color=REDIR, mono=True, weight="bold", bg=True)
text(560, Y_PCSEL + 4, "exe_pc_sel（同一逻辑产生 if_kill / dec_kill）", 11, color=CTRL, weight="bold", bg=True)
text(1060, Y_BEX + 4, "EX bypass: exe_alu_out", 11, color=BYP, mono=True, weight="bold", bg=True)
text(1460, Y_BMEM + 4, "MEM bypass: mem_wbdata", 11, color=BYP, mono=True, weight="bold", bg=True)
text(1990, Y_BWB + 4, "WB bypass: wb_reg_wbdata", 11, color=BYP, mono=True, weight="bold", bg=True)

out.extend(dots)

# ------------------------------------------------------------------ legend and notes
ny = 1095
text(15, ny, "图例", 14, weight="bold")
for i, (c, da, w, lab) in enumerate([(DATA, None, 1.6, "数据"), (CTRL, "6,4", 1.6, "控制（cpath 产生）"),
                                     (BYP, None, 2.4, "旁路：回到 DEC 的 3 个选择器"),
                                     (REDIR, None, 2.2, "PC 重定向目标：回到 IF")]):
    x = 70 + i * 290
    wire([(x, ny - 5), (x + 50, ny - 5)], color=c, width=w, dash=da)
    text(x + 60, ny, lab, 12)
text(1250, ny, "实心圆点 = 相连；交叉处无圆点 = 不相连。浅蓝竖条 = 流水线寄存器，时钟沿更新。", 12)

notes = [
    "① Next-PC mux 4 路：PC+4、PC_BRJMP、PC_JALR、PC_EXC（dpath.scala:162-165）。旧图画成 3 路是错的；fence.i 另把 if_pc_next 改回 if_reg_pc（:167-172）。",
    "② OP1 mux 6 路：rf_rs1、imm_z、dec_reg_pc 与 EX/MEM/WB 旁路（:271-277）。MuxCase 按顺序取第一个成立项：imm_z、PC 排在旁路之前，所以 AUIPC、CSR*I 不会被误旁路。",
    "③ OP2 只在 op2_sel==RS2 时取旁路（:279-283）。RS2 是另一个独立的 mux（:285-289），供 store 数据和分支比较（:504-506）；OP2 可以是立即数，不等于 RS2。",
    "④ EX 旁路源是 exe_alu_out，在 PC+4 选择之前（:407）。JAL/JALR 后面紧跟的两条已被 kill，用不到它；CSR 指令在 EX 时直接 stall（cpath.scala:231），load 在 EX 时 load-use stall（cpath.scala:229-230）。",
    "⑤ 分支在 EX 解决：B/J 立即数在 ImmGen 已补最低位 0，目标 = exe_reg_pc + op2，不再左移（dpath.scala:382）；JALR 目标 = ALU 加法器输出 & ~1，不多一拍（:383）。",
    "⑥ bubble?：dec_kill、(dec_stall && !full_stall) 或 pipeline_kill 时，送入 EXE 的 valid、rd、rf_wen、mem_val、br_type、csr_cmd 清零（:303-337）。检测逻辑和取指缓冲见图 2。",
]
for i, s in enumerate(notes):
    text(15, ny + 34 + i * 24, s, 13)
text(15, ny + 34 + len(notes) * 24 + 10,
     "依据：chipyard-cs152-sp23/generators/riscv-sodor/src/main/scala/rv32_5stage/{dpath,cpath}.scala 当前源码。这是读代码画的图，不是新的仿真结果。"
     "handout 第 7 页（Celio 绘，RISC-V v2.0 / Priv v1.7）比源码旧，个别连线不同属资料差异。", 11, color="#666")

out.append("</svg>")
here = Path(__file__).resolve().parent
svg = "\n".join(out)
(here / "01-five-stage-datapath-v2.svg").write_text(svg)
(here / "01-five-stage-datapath-v2.html").write_text(
    '<!doctype html><meta charset="utf-8"><style>html,body{margin:0}@page{size:2300px 1310px;margin:0}</style>' + svg)
print("ok")
