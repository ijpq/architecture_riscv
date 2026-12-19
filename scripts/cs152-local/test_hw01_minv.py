"""Check MINV semantics and ensure plausible control-table mistakes are caught."""
import copy
import itertools
import tempfile
import unittest
from pathlib import Path

import check_hw01_minv as model


class MinvTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.labels = model.read_table()

    def change(self, label, offset=0, **fields):
        self.rows[self.labels[label] + offset].signals.update(fields)

    def run_case(self, values=(7, 3, 9), **options):
        return model.run_case(self.rows, self.labels, values, **options)

    def test_minimum_waits_registers_and_observed_cycle_count(self):
        for mode in ("zero", "one", "random"):
            for delay in (0, 2, 7):
                with self.subTest(mode=mode, delay=delay):
                    result = self.run_case(mode=mode, waits=(delay,) * 5)
                    self.assertEqual(result["result"], 3)
                    self.assertEqual(result["pointer"], 0x200c)
                    self.assertEqual(result["cycles"], 37 + 5 * delay)
                    self.assertEqual(result["data_reads"], [0x2000, 0x2000, 0x2004, 0x2008])

    def test_single_element_equal_elements_and_unsigned_extremes(self):
        for values in ([9], [0], [model.MASK], [3, 3, 3],
                       [model.MASK, 1], [0x80000000, 0x7fffffff],
                       [0, model.MASK, 1]):
            for mode in ("zero", "one", "random"):
                with self.subTest(values=values, mode=mode):
                    self.assertEqual(self.run_case(values, mode=mode)["result"], min(values))

    def test_pseudocode_is_not_executed_and_blank_control_is_rejected(self):
        text = model.DEFAULT_TABLE.read_text().replace("Reg[rs1] := A+4 (INC_A_4)", "do nothing")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "table.md"
            path.write_text(text)
            rows, labels = model.read_table(path)
            self.assertEqual(model.run_case(rows, labels, (7, 3, 9))["result"], 3)
            path.write_text(text.replace("| 0 | rs1 |", "| | rs1 |", 1))
            with self.assertRaisesRegex(model.CheckError, "invalid ldIR"):
                model.read_table(path)

    def test_wrong_element_branch_polarity_is_detected(self):
        self.change("LOOP", 6, **{"µBr": "NZ"})
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case((9, 3), mode="zero")

    def test_signed_element_comparison_is_detected(self):
        self.change("LOOP", 6, ALUOp="SLT")
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case((model.MASK, 1), mode="zero")

    def test_signed_pointer_comparison_is_detected_across_sign_boundary(self):
        self.change("LOOP", 2, ALUOp="SLT")
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case((9, 7, 1), base=0x7ffffff8, mode="zero")

    def test_step_one_and_missing_pointer_update_are_detected(self):
        for operation in ("INC_A_1", "COPY_A"):
            with self.subTest(operation=operation):
                self.change("ADVANCE", 1, ALUOp=operation)
                with self.assertRaises(model.CheckError):
                    self.run_case(mode="zero")

    def test_return_instead_of_loop_is_detected(self):
        self.change("ADVANCE", 1, **{"Next State": "NOP0"})
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case(mode="zero")

    def test_element_comparison_must_preserve_candidate_a(self):
        self.change("LOOP", 6, ldA="1")
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case((9, 3), mode="one")

    def test_loading_minimum_into_b_must_not_overwrite_a(self):
        self.change("LOOP", 5, ldA="1")
        with self.assertRaisesRegex(model.CheckError, "incorrect minimum"):
            self.run_case((9, 3), mode="zero")

    def test_safe_comparison_loads_can_take_either_bit_value(self):
        for load_a, load_b, enable, second_b in itertools.product(("0", "1"), repeat=4):
            with self.subTest(ldA=load_a, ldB=load_b, enALU=enable, second_b=second_b):
                self.change("LOOP", 2, ldA=load_a, ldB=load_b, enALU=enable)
                self.change("LOOP", 6, ldB=second_b)
                self.assertEqual(self.run_case(mode="one")["result"], 3)

    def test_both_memory_reads_must_preserve_ma_while_busy(self):
        for label, offset, waits in (
            ("MINV0", 1, (0, 3, 0, 0, 0)),
            ("LOOP", 4, (0, 0, 3, 0, 0)),
        ):
            with self.subTest(label=label):
                rows = copy.deepcopy(self.rows)
                rows[self.labels[label] + offset].signals["ldMA"] = "1"
                with self.assertRaisesRegex(model.CheckError, "MA changed"):
                    model.run_case(rows, self.labels, (7, 3, 9), waits=waits, mode="one")

    def test_read_without_spin_abandons_pending_request(self):
        self.change("MINV0", 1, **{"µBr": "N"})
        with self.assertRaisesRegex(model.CheckError, "outstanding memory request"):
            self.run_case(waits=(0, 3, 0, 0, 0), mode="zero")

    def test_read_write_conflicts_and_multiple_drivers_are_rejected(self):
        for field in ("MemWr", "enALU"):
            for value in ("1", "*"):
                with self.subTest(field=field, value=value):
                    rows = copy.deepcopy(self.rows)
                    rows[self.labels["LOOP"] + 4].signals[field] = value
                    with self.assertRaises(model.CheckError):
                        model.core.validate(rows, self.labels, entry="MINV0")

    def test_writing_the_pc_instead_of_minimum_is_detected(self):
        self.change("LOOP", 7, RegSel="PC")
        with self.assertRaisesRegex(model.CheckError, "PC"):
            self.run_case((9, 3))

    def test_memory_write_is_detected(self):
        self.change("LOOP", 7, MemWr="1", ldMA="0")
        with self.assertRaises(model.CheckError):
            self.run_case((9, 3), mode="zero")

    def test_clobbering_ir_is_detected(self):
        self.change("LOOP", 5, ldIR="1")
        with self.assertRaises(model.CheckError):
            self.run_case((9, 3), mode="zero")

    def test_register_overlap_and_x0_are_known_counterexamples(self):
        for alias in ("rd=rs1", "rd=rs2", "rs1=x0"):
            with self.subTest(alias=alias):
                with self.assertRaises(model.CheckError):
                    self.run_case(alias=alias, mode="zero")

    def test_invalid_input_does_not_masquerade_as_algorithm_failure(self):
        for values, base in (([], 0x2000), ([1 << 32], 0x2000),
                             ([1], 0x2001), ([1, 2], 0xfffffffc)):
            with self.subTest(values=values, base=base):
                with self.assertRaises(model.CheckError):
                    self.run_case(values, base=base)


if __name__ == "__main__":
    unittest.main()
