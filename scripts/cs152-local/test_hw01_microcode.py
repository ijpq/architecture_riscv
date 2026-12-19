"""Regression checks that deliberately corrupt the reviewed control table."""
import copy
import tempfile
import unittest
from pathlib import Path

import check_hw01_microcode as model


class MicrocodeTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.labels = model.read_table(model.DEFAULT_TABLE)

    def change(self, label, offset=0, **fields):
        self.rows[self.labels[label] + offset].signals.update(fields)

    def run_case(self, x=17, y=5, **options):
        return model.run_case(self.rows, self.labels, x, y, **options)

    def test_reads_waits_subtractions_store_and_return_have_expected_cycle_count(self):
        for mode in ("zero", "one", "random"):
            for delay in (0, 1, 7):
                with self.subTest(mode=mode, delay=delay):
                    result = self.run_case(mode=mode, waits=(delay,) * 4)
                    self.assertEqual(result["result"], 2)
                    # Three fetch + four loads + four compares + three subtracts
                    # + destination address + store + return = 17 cycles.
                    self.assertEqual(result["cycles"], 17 + 4 * delay)

    def test_pseudocode_is_not_executed_and_missing_fields_are_rejected(self):
        text = model.DEFAULT_TABLE.read_text().replace("A := A-B; jump to LOOP", "ignore me")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "table.md"
            path.write_text(text)
            rows, labels = model.read_table(path)
            self.assertEqual(model.run_case(rows, labels, 17, 5)["result"], 2)
            path.write_text(text.replace("| 0 | rs1 |", "| | rs1 |", 1))
            with self.assertRaisesRegex(model.CheckError, "invalid ldIR"):
                model.read_table(path)

    def test_read_write_conflict_and_bus_contention_are_rejected_even_for_star(self):
        for field in ("MemWr", "enALU"):
            for value in ("1", "*"):
                with self.subTest(field=field, value=value):
                    rows = copy.deepcopy(self.rows)
                    rows[self.labels["MODULOM0"] + 3].signals[field] = value
                    with self.assertRaises(model.CheckError):
                        model.validate(rows, self.labels)

    def test_busy_load_cannot_overwrite_address(self):
        self.change("MODULOM0", 3, ldMA="1")
        with self.assertRaisesRegex(model.CheckError, "MA changed"):
            self.run_case(waits=(0, 0, 2, 0))

    def test_busy_store_cannot_overwrite_address(self):
        self.change("DONE", 1, ldMA="1")
        with self.assertRaisesRegex(model.CheckError, "MA changed"):
            self.run_case(waits=(0, 0, 0, 2))

    def test_store_copy_a_is_required(self):
        self.change("DONE", 1, ALUOp="SUB")
        with self.assertRaises(model.CheckError):
            self.run_case(waits=(0, 0, 0, 2), mode="one")

    def test_store_data_must_stay_stable_while_busy(self):
        # First write-data value is 2+5, but reloading A from that sum makes
        # the second cycle's write-data value 7+5. MA stays unchanged.
        self.change("DONE", ldB="0")
        self.change("DONE", 1, ALUOp="ADD", ldA="1", ldB="0")
        with self.assertRaisesRegex(model.CheckError, "store data changed"):
            self.run_case(waits=(0, 0, 0, 3), mode="zero")

    def test_memwr_is_not_disabled_by_enmem_zero(self):
        self.change("LOOP", 1, MemWr="1", ldMA="0")
        with self.assertRaises(model.CheckError):
            self.run_case(mode="zero")

    def test_signed_comparison_is_detected_at_unsigned_boundary(self):
        self.change("LOOP", ALUOp="SLT")
        with self.assertRaisesRegex(model.CheckError, "incorrect remainder"):
            self.run_case(model.MASK, 0x7fffffff, mode="zero")

    def test_wrong_branch_polarity_and_returning_after_subtraction_fail(self):
        self.change("LOOP", **{"µBr": "EZ"})
        with self.assertRaises(model.CheckError):
            self.run_case()
        self.change("LOOP", **{"µBr": "NZ"})
        self.change("LOOP", 1, **{"Next State": "FETCH0"})
        with self.assertRaises(model.CheckError):
            self.run_case()

    def test_loop_must_preserve_operand_a_and_current_ir(self):
        for fields in ({"ldA": "1"}, {"ldIR": "1"}):
            with self.subTest(fields=fields):
                rows = copy.deepcopy(self.rows)
                rows[self.labels["LOOP"]].signals.update(fields)
                with self.assertRaises(model.CheckError):
                    model.run_case(rows, self.labels, 17, 5, seed=152)

    def test_architectural_registers_and_pc_must_be_preserved(self):
        for selector in ("PC", "rd"):
            with self.subTest(selector=selector):
                rows = copy.deepcopy(self.rows)
                rows[self.labels["LOOP"] + 1].signals.update(RegWr="1", RegSel=selector)
                with self.assertRaisesRegex(model.CheckError, "PC|GPR"):
                    model.run_case(rows, self.labels, 17, 5)

    def test_store_needs_wait_and_a_separate_return(self):
        self.change("DONE", 1, **{"µBr": "J", "Next State": "FETCH0"})
        with self.assertRaisesRegex(model.CheckError, "before memory completed"):
            self.run_case(waits=(0, 0, 0, 2))

    def test_safe_star_load_a_during_copy_a_store(self):
        for load in ("0", "1"):
            self.change("DONE", 1, ldA=load)
            result = self.run_case(waits=(1, 3, 7, 11), mode="one")
            self.assertEqual(result["result"], 2)

    def test_aliases_do_not_lose_operands_or_corrupt_registers(self):
        for alias in ("rd=rs1", "rd=rs2", "sources", "all"):
            x, y = (17, 17) if alias in ("sources", "all") else (17, 5)
            for mode in ("zero", "one", "random"):
                with self.subTest(alias=alias, mode=mode):
                    result = self.run_case(x, y, alias=alias, mode=mode, waits=(0, 2, 4, 6))
                    self.assertEqual(result["result"], x % y)

    def test_zero_divisor_is_outside_the_provided_algorithm(self):
        with self.assertRaisesRegex(model.CheckError, "nonzero"):
            self.run_case(17, 0)


if __name__ == "__main__":
    unittest.main()
