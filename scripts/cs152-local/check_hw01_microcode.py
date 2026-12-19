#!/usr/bin/env python3
"""Signal-driven, edge-based HW1 handout model; not a Sodor RTL simulator.

Rules: hw01-handout.pdf pp. 2-6, 9; MODULOM semantics: hw01.pdf p. 8.
PseudoCode is never executed. The reusable executor dispatches D to the supplied
entry label; the default CLI checks MODULOM. No real ISA decoding is modeled.
"""
import argparse
from dataclasses import dataclass
from pathlib import Path
import random
import sys


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TABLE = ROOT / "work/hw01/modulom-reviewed.md"
MASK = (1 << 32) - 1
FIELDS = (
    "ldIR RegSel RegWr enReg ldA ldB ALUOp enALU ldMA "
    "MemWr enMem ImmSel enImm µBr"
).split() + ["Next State"]
BITS = "ldIR RegWr enReg ldA ldB enALU ldMA MemWr enMem enImm".split()
ALU_OPS = (
    "COPY_A", "COPY_B", "INC_A_1", "DEC_A_1", "INC_A_4",
    "DEC_A_4", "ADD", "SUB", "SLT", "SLTU",
)
DOMAINS = {
    **{field: ("0", "1") for field in BITS},
    "RegSel": ("PC", "RA", "rs1", "rs2", "rd"),
    "ALUOp": ALU_OPS,
    "ImmSel": ("ImmI", "ImmU", "ImmS", "ImmJ", "ImmB"),
}


class CheckError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise CheckError(message)


@dataclass
class Row:
    name: str
    signals: dict
    line: int


def read_table(path, entry="MODULOM0"):
    """Read one worksheet table, rejecting blanks and annotation-as-values."""
    rows, labels = [], {}
    columns = None
    group, offset = "", 0
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        if cells[:2] == ["State", "PseudoCode"]:
            require(columns is None, "Expected one worksheet table per input file")
            columns = cells
            require(columns == ["State", "PseudoCode"] + FIELDS,
                    f"Line {line_number}: unexpected columns")
            continue
        if columns is None or all(not cell.strip("-: ") for cell in cells):
            continue
        if cells[0] == "...":
            continue
        require(len(cells) == len(columns), f"Line {line_number}: wrong column count")
        label = cells[0].rstrip(":")
        if label:
            require(label not in labels, f"Line {line_number}: duplicate label {label}")
            labels[label] = len(rows)
            group, offset = label, 0
        else:
            offset += 1
        name = group if offset == 0 else f"{group}+{offset}"
        rows.append(Row(name, dict(zip(FIELDS, cells[2:])), line_number))
    require(rows, "No microinstructions found")
    validate(rows, labels, entry)
    return rows, labels


def validate(rows, labels, entry="MODULOM0"):
    for label in ("FETCH0", entry):
        require(label in labels, f"Missing label {label}")
    for row in rows:
        s = row.signals
        for field, choices in DOMAINS.items():
            require(s[field] in choices + ("*",),
                    f"{row.name}: invalid {field}={s[field]!r}; use a value or bare *")
        require(s["µBr"] in ("N", "S", "J", "EZ", "NZ", "D"),
                f"{row.name}: invalid µBr")
        if s["µBr"] in ("J", "EZ", "NZ"):
            require(s["Next State"] in labels, f"{row.name}: unknown branch target")
        else:
            require(s["Next State"] == "*" or s["Next State"] in labels,
                    f"{row.name}: missing/invalid Next State")
        # A don't-care must be safe for either bit value, not merely zero.
        possible = lambda field: s[field] != "0"
        require(sum(possible(f) for f in ("enReg", "enALU", "enMem", "enImm")) <= 1,
                f"{row.name}: possible multiple bus drivers")
        require(not (possible("RegWr") and possible("enReg")),
                f"{row.name}: RegWr and enReg may both be 1")
        require(not (possible("MemWr") and possible("enMem")),
                f"{row.name}: MemWr and enMem may both be 1")


def concrete(rows, rng, mode):
    """Choose each ROM don't-care once per run, fixed across repeated visits."""
    result = []
    for row in rows:
        signals = dict(row.signals)
        for field, choices in DOMAINS.items():
            if signals[field] == "*":
                signals[field] = (
                    rng.choice(choices) if mode == "random"
                    else choices[0 if mode == "zero" else -1]
                )
            if field in BITS:
                signals[field] = int(signals[field])
        result.append(signals)
    return result


def signed(value):
    return value if value < (1 << 31) else value - (1 << 32)


def alu_result(op, a, b):
    values = {
        "COPY_A": a, "COPY_B": b, "INC_A_1": a + 1, "DEC_A_1": a - 1,
        "INC_A_4": a + 4, "DEC_A_4": a - 4, "ADD": a + b, "SUB": a - b,
        "SLT": int(signed(a) < signed(b)), "SLTU": int(a < b),
    }
    return values[op] & MASK


def immediate(ir, selection):
    raw, width = {
        "ImmI": (ir >> 20, 12),
        "ImmU": (ir & 0xfffff000, 32),
        "ImmS": (((ir >> 25) << 5) | ((ir >> 7) & 31), 12),
        "ImmB": (((ir >> 31) << 12) | (((ir >> 7) & 1) << 11)
                 | (((ir >> 25) & 63) << 5) | (((ir >> 8) & 15) << 1), 13),
        "ImmJ": (((ir >> 31) << 20) | (((ir >> 12) & 255) << 12)
                 | (((ir >> 20) & 1) << 11) | (((ir >> 21) & 1023) << 1), 21),
    }[selection]
    return (raw - (1 << width) if raw & (1 << (width - 1)) else raw) & MASK


def execute(rows, labels, reg, mem, instruction, *, entry, seed=0, waits=(0,),
            mode="random", trace=False, max_steps=200000, guard=None):
    """Execute control fields; callers supply architectural inputs and oracles.

    waits contains Busy cycles for successive requests, repeating its last value
    if necessary. guard checks caller-specific invariants after each clock edge.
    Both register and memory inputs are copied before execution.
    """
    validate(rows, labels, entry)
    require(len(reg) == 33 and reg[0] == 0, "Need x0-x31 plus PC, with x0=0")
    require(waits and all(v >= 0 for v in waits), "Need nonnegative memory waits")
    require(mode in ("zero", "one", "random"), "Unknown don't-care mode")
    require(max_steps > 0, "Need a positive step limit")
    rng = random.Random(seed)
    rom = concrete(rows, rng, mode)
    reg, mem = reg.copy(), mem.copy()
    ir, a, b, ma = (rng.getrandbits(32) for _ in range(4))
    upc = labels["FETCH0"]
    pending, access_index = None, 0
    reads, writes, history = [], [], []
    dispatched = False
    for cycle in range(max_steps):
        require(0 <= upc < len(rows), f"µPC out of range: {upc}")
        row, s = rows[upc], rom[upc]
        prefix = f"cycle {cycle} {row.name}"
        address = {"PC": 32, "RA": 1, "rs1": (ir >> 15) & 31,
                   "rs2": (ir >> 20) & 31, "rd": (ir >> 7) & 31}[s["RegSel"]]
        alu = alu_result(s["ALUOp"], a, b)
        # A floating bus and an incomplete memory read are not assumed to be zero.
        bus = rng.getrandbits(32)
        if s["enALU"]:
            bus = alu
        elif s["enReg"]:
            bus = reg[address]
        elif s["enImm"]:
            bus = immediate(ir, s["ImmSel"])
        request = bool(s["enMem"] or s["MemWr"])
        busy = False
        if pending is not None:
            require(request, f"{prefix}: abandoned outstanding memory request")
        if request:
            operation = ("write" if s["MemWr"] else "read", ma,
                         bus if s["MemWr"] else None)
            if pending is None:
                require(ma % 4 == 0 and ma in mem, f"{prefix}: invalid memory address {ma:#x}")
                delay = waits[min(access_index, len(waits) - 1)]
                access_index += 1
                pending = [operation, delay]
            require(operation == pending[0],
                    f"{prefix}: address, operation or store data changed while busy")
            busy = pending[1] > 0
            if s["enMem"] and not busy:
                bus = mem[ma]

        branch = s["µBr"]
        next_upc = upc + 1
        if branch == "J" or (branch == "EZ" and alu == 0) or (branch == "NZ" and alu != 0):
            next_upc = labels[s["Next State"]]
        elif branch == "S" and busy:
            next_upc = upc
        elif branch == "D":
            require(ir == instruction, f"{prefix}: IR no longer holds the fetched instruction")
            next_upc = labels[entry]
            dispatched = True

        new_ma = bus if s["ldMA"] else ma
        if busy:
            require(new_ma == ma, f"{prefix}: MA changed on a waiting clock edge")
            pending[1] -= 1
        elif request:
            if s["MemWr"]:
                mem[ma] = bus
                writes.append((ma, bus))
            else:
                reads.append(ma)
            pending = None
        if trace:
            following = rows[next_upc].name if 0 <= next_upc < len(rows) else str(next_upc)
            writeback = f" Reg[{address}]<-{bus:08x}" if s["RegWr"] and address else ""
            history.append(
                f"{cycle:3} {row.name:12} A={a:08x} B={b:08x} MA={ma:08x} "
                f"bus={bus:08x} busy={int(busy)} -> {following}{writeback}"
            )
        # All loads use the old cycle's bus; update at one conceptual rising edge.
        ir = bus if s["ldIR"] else ir
        a = bus if s["ldA"] else a
        b = bus if s["ldB"] else b
        ma = new_ma
        if s["RegWr"] and address != 0:
            reg[address] = bus
        upc = next_upc
        if guard is not None:
            guard(reg, mem, dispatched, prefix)
        if dispatched and upc == labels["FETCH0"]:
            require(pending is None, f"{prefix}: returned before memory completed")
            return {"cycles": cycle + 1, "trace": history, "reg": reg, "mem": mem,
                    "reads": reads, "writes": writes}
    raise CheckError(f"Step limit {max_steps}: did not return to FETCH0 (may be too slow or incorrect)")


def run_case(rows, labels, x, y, *, seed=0, waits=(0, 0, 0, 0),
             mode="random", alias="none", trace=False, max_steps=200000):
    require(0 <= x <= MASK and 0 < y <= MASK, "Require 32-bit x and nonzero 32-bit y")
    require(len(waits) == 4 and all(v >= 0 for v in waits), "Need four nonnegative waits")
    require(alias in ("none", "rd=rs1", "rd=rs2", "sources", "all"), "Unknown alias")
    rng = random.Random(seed)
    reg = [0] + [rng.getrandbits(32) for _ in range(32)]
    rs1, rs2, rd = rng.sample(range(1, 32), 3)
    src1, src2, dest = 0x2000, 0x3000, 0x4000
    if alias in ("sources", "all"):
        require(x == y, "Aliased sources must contain the same value")
        src2 = src1
        rs2 = rs1
    if alias in ("rd=rs1", "all"):
        dest, rd = src1, rs1
    if alias == "rd=rs2":
        dest, rd = src2, rs2
    reg[rs1], reg[rs2], reg[rd], reg[32] = src1, src2, dest, 0x1000
    expected_reg = reg.copy()
    expected_reg[32] += 4
    instruction = (rs1 << 15) | (rs2 << 20) | (rd << 7) | 0x0b
    mem = {0x1000: instruction, src1: x, src2: y}
    mem.setdefault(dest, rng.getrandbits(32))
    mem[0x5000] = rng.getrandbits(32)
    expected_mem = {**mem, dest: x % y}

    def guard(registers, memory, dispatched, prefix):
        require(registers[:32] == expected_reg[:32], f"{prefix}: architectural GPR modified")
        if dispatched:
            require(registers[32] == expected_reg[32],
                    f"{prefix}: PC is not the next instruction address")
        require(all(memory[addr] == original for addr, original in expected_mem.items()
                    if addr != dest), f"{prefix}: unrelated memory modified")

    result = execute(
        rows, labels, reg, mem, instruction, entry="MODULOM0", seed=seed, waits=waits,
        mode=mode, trace=trace, max_steps=min(max_steps, 40 + 2 * (x // y) + sum(waits)),
        guard=guard,
    )
    require(result["mem"] == expected_mem, "incorrect remainder or memory corruption")
    require(result["reads"] == [0x1000, src1, src2],
            f"unexpected memory reads {result['reads']}")
    require(result["writes"] == [(dest, x % y)], f"unexpected memory writes {result['writes']}")
    return {"cycles": result["cycles"], "result": result["mem"][dest], "trace": result["trace"]}


def check_suite(rows, labels, random_cases=2000, seed=152):
    rng = random.Random(seed)
    count = 0

    def check(x, y, wait, mode, alias="none"):
        nonlocal count
        case_seed = rng.getrandbits(64)
        try:
            run_case(rows, labels, x, y, seed=case_seed, waits=wait, mode=mode, alias=alias)
        except CheckError as error:
            raise CheckError(f"x={x}, y={y}, waits={wait}, mode={mode}, "
                             f"alias={alias}, seed={case_seed}: {error}") from error
        count += 1

    for x in range(32):
        for y in range(1, 32):
            for delay, mode in ((0, "zero"), (1, "one"), (5, "random")):
                check(x, y, (delay,) * 4, mode)
    boundaries = [(0, MASK), (MASK, MASK), (MASK, 0x80000000),
                  (0x80000000, MASK), (0x80000000, 0x7fffffff),
                  (0x7fffffff, 0x80000000), (65535, 257), (65, 1)]
    for x, y in boundaries:
        for mode in ("zero", "one", "random"):
            for waits in ((0, 0, 0, 0), (1, 3, 7, 11)):
                check(x, y, waits, mode)
    for alias in ("rd=rs1", "rd=rs2", "sources", "all"):
        for mode in ("zero", "one", "random"):
            x, y = (17, 17) if alias in ("sources", "all") else (17, 5)
            check(x, y, (2, 4, 1, 6), mode, alias)
    for index in range(random_cases):
        if index % 2:
            y = rng.randint(1, MASK // 65)
            x = y * rng.randrange(65) + rng.randrange(y)
        else:
            x, y = rng.getrandbits(32), rng.randint(1, MASK)
            if x // y > 512:
                x %= y * 513
        check(x, y, tuple(rng.randrange(9) for _ in range(4)), "random")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=DEFAULT_TABLE)
    parser.add_argument("--trace", nargs=2, type=lambda s: int(s, 0), metavar=("X", "Y"))
    parser.add_argument("--wait", type=int, default=2, help="Busy cycles per access in trace mode")
    parser.add_argument("--seed", type=int, default=152)
    parser.add_argument("--random-cases", type=int, default=2000)
    args = parser.parse_args()
    require(args.random_cases >= 0 and args.wait >= 0, "Counts must be nonnegative")
    rows, labels = read_table(args.table)
    if args.trace:
        result = run_case(rows, labels, *args.trace, seed=args.seed,
                          waits=(args.wait,) * 4, trace=True)
        print("\n".join(result["trace"]))
        print(f"PASS: remainder={result['result']}, cycles={result['cycles']}; returned to FETCH0")
    else:
        count = check_suite(rows, labels, args.random_cases, args.seed)
        print(f"PASS: {count} cases; control fields, waits, remainder, preserved GPRs/PC/memory")
    print("Scope: handout behavioral model; sampled don't-cares, not an RTL or exhaustive proof.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, CheckError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
