#!/usr/bin/env python3
"""Check Worksheet 2.B control fields against unsigned vector minimum.

Uses the HW1 handout clock/bus model, not RTL. The tested interval is [rs1, rs2);
the nonempty vector is aligned and does not wrap. Normal cases use distinct,
nonzero register specifiers. Alias modes are explicit counterexample probes.
"""
import argparse
import itertools
from pathlib import Path
import random
import sys

import check_hw01_microcode as core


DEFAULT_TABLE = core.ROOT / "work/hw01/minv-reviewed.md"
MASK = core.MASK
CheckError = core.CheckError
require = core.require


def read_table(path=DEFAULT_TABLE):
    return core.read_table(path, entry="MINV0")


def run_case(rows, labels, values, *, seed=0, waits=None, mode="random",
             base=0x2000, alias="none", trace=False, max_steps=None):
    values = tuple(values)
    require(values and all(0 <= value <= MASK for value in values),
            "Need a nonempty vector of unsigned 32-bit values")
    require(alias in ("none", "rd=rs1", "rd=rs2", "rs1=x0"), "Unknown alias")
    if alias == "rs1=x0":
        base = 0
    end = base + 4 * len(values)
    require(0 <= base < end <= MASK and base % 4 == 0,
            "Need aligned, nonwrapping 32-bit vector addresses")
    pc = 0x1000
    addresses = tuple(range(base, end, 4))
    require(pc not in addresses, "Vector overlaps synthetic instruction")
    if waits is None:
        waits = (0,) * (len(values) + 2)
    require(waits and all(delay >= 0 for delay in waits), "Need nonnegative waits")
    rng = random.Random(seed)
    rs1, rs2, rd = rng.sample(range(1, 32), 3)
    if alias == "rd=rs1":
        rd = rs1
    elif alias == "rd=rs2":
        rd = rs2
    elif alias == "rs1=x0":
        rs1 = 0
    reg = [0] + [rng.getrandbits(32) for _ in range(32)]
    reg[rs1], reg[rs2], reg[32] = base, end, pc
    initial = reg.copy()
    instruction = (rs1 << 15) | (rs2 << 20) | (rd << 7) | 0x0b
    mem = {pc: instruction, **dict(zip(addresses, values))}
    # Guard words make accesses just outside the vector observable even if valid.
    mem.setdefault(end, rng.getrandbits(32))
    if base >= 4:
        mem.setdefault(base - 4, rng.getrandbits(32))
    unchanged = set(range(32)) - {rs1, rd}

    def guard(registers, memory, dispatched, prefix):
        require(all(registers[index] == initial[index] for index in unchanged),
                f"{prefix}: unrelated GPR modified")
        require(memory == mem, f"{prefix}: memory modified by read-only MINV")
        if dispatched:
            require(registers[32] == pc + 4, f"{prefix}: PC is not the next instruction address")

    if max_steps is None:
        expected_wait = sum(waits[min(i, len(waits) - 1)] for i in range(len(values) + 2))
        max_steps = 30 + 12 * len(values) + expected_wait
    result = core.execute(
        rows, labels, reg, mem, instruction, entry="MINV0", seed=seed,
        waits=waits, mode=mode, trace=trace, max_steps=max_steps, guard=guard,
    )
    expected = min(values)
    require(result["reg"][rd] == expected,
            f"incorrect minimum: got {result['reg'][rd]:#x}, expected {expected:#x}")
    # If rd aliases rs1, final destination semantics take precedence over pointer
    # scratch state. Such cases still fail this table, but not due to this check.
    if rd != rs1:
        require(result["reg"][rs1] == end, "source pointer did not reach end")
    require(result["reads"] and result["reads"][0] == pc, "missing instruction fetch")
    data_reads = result["reads"][1:]
    require(set(data_reads) == set(addresses),
            f"missing vector elements or out-of-range reads: {data_reads}")
    require(not result["writes"], "MINV performed a memory write")
    result.update(result=expected, pointer=result["reg"][rs1], rs1=rs1, rs2=rs2,
                  rd=rd, data_reads=data_reads, values=values, base=base, end=end)
    return result


def check_suite(rows, labels, random_cases=3000, seed=152):
    rng = random.Random(seed)
    counts = {"small_vectors": 0, "boundaries": 0, "random": 0}

    def check(category, values, *, mode="random", waits=None, base=0x2000):
        case_seed = rng.getrandbits(64)
        try:
            run_case(rows, labels, values, mode=mode, waits=waits, base=base, seed=case_seed)
        except CheckError as error:
            raise CheckError(
                f"{category}: values={list(values)}, mode={mode}, waits={waits}, "
                f"base={base:#x}, seed={case_seed}: {error}"
            ) from error
        counts[category] += 1

    alphabet = (0, 1, 0x7fffffff, 0x80000000, MASK)
    for length in range(1, 5):
        for values in itertools.product(alphabet, repeat=length):
            for mode, delay in (("zero", 0), ("one", 2), ("random", 5)):
                check("small_vectors", values, mode=mode, waits=(delay,) * (length + 2))
    boundaries = [
        [0], [MASK], [0x80000000], [0x7fffffff], [7, 3, 9], [7, 7, 7],
        [MASK, 0x80000000, 0x7fffffff, 1], [0, MASK, 0x80000000],
        list(range(32)), list(range(63, -1, -1)), [0] * 32,
        [MASK, 3, 3, 8, 3, MASK],
    ]
    for values in boundaries:
        for mode in ("zero", "one", "random"):
            for base in (0, 0x7ffffff8, 0xffff0000):
                waits = tuple((index * 3 + 1) % 9 for index in range(len(values) + 2))
                check("boundaries", values, mode=mode, waits=waits, base=base)
    for _ in range(random_cases):
        length = rng.randint(1, 64)
        values = [rng.getrandbits(32) for _ in range(length)]
        if rng.randrange(3) == 0:
            values[rng.randrange(length)] = 0
        check("random", values, waits=tuple(rng.randrange(9) for _ in range(length + 2)),
              base=rng.choice((0x2000, 0x7ffffff8, 0xffff0000)))
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=DEFAULT_TABLE)
    parser.add_argument("--trace", nargs="+", type=lambda text: int(text, 0), metavar="VALUE")
    parser.add_argument("--wait", type=int, default=2)
    parser.add_argument("--seed", type=int, default=152)
    parser.add_argument("--random-cases", type=int, default=3000)
    parser.add_argument("--alias", choices=("none", "rd=rs1", "rd=rs2", "rs1=x0"), default="none")
    args = parser.parse_args()
    require(args.wait >= 0 and args.random_cases >= 0, "Counts must be nonnegative")
    require(args.trace is not None or args.alias == "none", "--alias requires --trace")
    rows, labels = read_table(args.table)
    if args.trace:
        result = run_case(rows, labels, args.trace, seed=args.seed, alias=args.alias,
                          waits=(args.wait,) * (len(args.trace) + 2), trace=True)
        print(f"rs1=x{result['rs1']}, rs2=x{result['rs2']}, rd=x{result['rd']}; "
              f"vector=[{result['base']:#x}, {result['end']:#x})")
        print("\n".join(result["trace"]))
        print(f"PASS: minimum={result['result']}, pointer={result['pointer']:#x}, "
              f"cycles={result['cycles']}, data_reads={len(result['data_reads'])}")
    else:
        counts = check_suite(rows, labels, args.random_cases, args.seed)
        print(f"PASS: {sum(counts.values())} cases; {counts}")
        print("Checked minimum, pointer, unchanged other GPRs/PC/memory, reads and return.")
    print("Scope: distinct nonzero registers in normal suite, aligned nonempty [rs1,rs2); "
          "handout model and sampled don't-cares, not RTL or exhaustive proof.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, CheckError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
