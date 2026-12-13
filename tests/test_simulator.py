import unittest
from unittest.mock import patch
import serial
import time
import threading

from we2110_simulator import SimulatorSerial
import we2110_core as core


class SimulatorProtocolTests(unittest.TestCase):
    def setUp(self):
        self.dev = SimulatorSerial(timeout=0.01)

    def tearDown(self):
        self.dev.close()

    def exchange(self, command):
        self.dev.write((command + ";").encode("ascii"))
        if command.startswith("S"):
            return None
        return self.dev.read(256).decode("latin-1").strip()

    def select(self, address=1):
        self.exchange("S%02d" % address)


    @patch("we2110_core.serial.Serial")
    def test_physical_port_honours_parity_and_data_bits(self, serial_ctor):
        core.open_port("COM_TEST", baud=19200, parity="E", bytesize=7)
        kwargs = serial_ctor.call_args.kwargs
        self.assertEqual("COM_TEST", kwargs["port"])
        self.assertEqual(19200, kwargs["baudrate"])
        self.assertEqual(serial.PARITY_EVEN, kwargs["parity"])
        self.assertEqual(serial.SEVENBITS, kwargs["bytesize"])

    def test_virtual_port_is_listed(self):
        self.assertIn(core.VIRTUAL_PORT, [p for p, _ in core.available_ports()])


    def test_reader_keeps_one_pending_reply_and_discards_stale_reply(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            link.ser._reply("STALE")
            deadline = time.monotonic() + 0.5
            while not link._resp_event.is_set() and time.monotonic() < deadline:
                time.sleep(0.005)
            self.assertEqual("STALE", link._resp_line)
            self.assertIn("WE2110", link.query("IDN?"))
        finally:
            link.close()

    def test_first_select_and_identity(self):
        self.select()
        self.assertIn("WE2110", self.exchange("IDN?"))

    def test_address_scan_only_finds_configured_address(self):
        self.select(0)
        self.assertEqual("?", self.exchange("ADR?"))
        self.select(1)
        self.assertEqual("1", self.exchange("ADR?"))

    def test_msv_weight_parser_accepts_formatted_replies(self):
        cases = {
            "48.700": 48.7,
            "- 48.700E": -48.7,
            "+48,700 kg": 48.7,
            "MSV: + 125.25 kg stable": 125.25,
        }
        for reply, expected in cases.items():
            with self.subTest(reply=reply):
                self.assertAlmostEqual(expected, core.parse_msv_weight(reply))
        self.assertIsNone(core.parse_msv_weight("not a weight"))

    def test_weight_query_returns_numeric_value(self):
        self.select()
        value = float(self.exchange("MSV?"))
        self.assertGreater(value, 40.0)
        self.assertLess(value, 60.0)

    def test_indexed_round_trip_and_echo_rules(self):
        self.select()
        self.assertEqual("1,60000,3,5,0,0", self.exchange("IAD?1"))
        self.assertEqual("0", self.exchange("LIC1,12.5,1"))
        self.assertEqual("12.5,1", self.exchange("LIC?1"))
        self.assertEqual("LIC1,1,0", core.build_command({
            "key": "LIC1", "setter": "LIC", "index": 1,
            "value": "1,0", "writable": True
        }))
        self.assertEqual("LIV1,0,1,1,0,0,0,1,0,0",
                         core.build_command({
                             "key": "LIV1", "setter": "LIV", "index": 1,
                             "value": "1,0,1,1,0,0,0,1,0,0",
                             "writable": True
                         }))

    def test_trade_counter_increments_on_guarded_write(self):
        self.select()
        before = int(self.exchange("TDD?"))
        self.assertEqual("0", self.exchange("ENU3"))
        self.assertEqual(str(before + 1), self.exchange("TDD?"))


    def test_device_layer_uses_real_reader_and_command_path(self):
        dev = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(dev.is_simulated)
            self.assertTrue(dev.select(1))
            self.assertIn("WE2110", dev.query("IDN?"))
            self.assertEqual("0", dev.execute("ASF8,1")[0])
            self.assertEqual("8,1", dev.query("ASF?"))
        finally:
            dev.close()

    def test_clock_setter_is_supported(self):
        self.select()
        self.assertEqual("0", self.exchange("CLK12,34,56,13,12,26"))
        self.assertEqual("12,34,56,13,12,26", self.exchange("CLK?"))


    def test_lbt_fourth_index_matches_reference_unit_no_reply(self):
        self.select()
        self.dev.write(b"LBT?4;")
        self.assertEqual(b"", self.dev.read(16))

    def test_low_level_writer_cannot_bypass_generic_restore_exclusions(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = [
                {"key": "MDD1", "value": '"CAL"'},
                {"key": "DPF", "value": "123456"},
                {"key": "DPS", "value": "654321"},
                {"key": "ADR", "value": "2"},
                {"key": "BDR", "value": "6,0,8,1,0"},
                {"key": "CLK", "value": "12,00,00,01,01,2026"},
                {"key": "TAV", "value": "10"},
            ]
            result = core.write_params(link, items)
            self.assertEqual(7, len(result))
            self.assertTrue(all(item["code"] == "blocked" for item in result))
        finally:
            link.close()

    def test_write_params_rechecks_tdd_before_any_restore_write(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            link.ser._trade_count = 59999
            link.ser._params["TDD"] = "59999"
            before_asf = link.query_quiet("ASF?")
            items = [
                {"key": "ASF", "value": "8,1"},
                {"key": "ENU", "value": "3"},
            ]
            result = core.write_params(link, items)
            self.assertTrue(result)
            self.assertTrue(all(item["code"] == "blocked" for item in result))
            self.assertEqual(before_asf, link.query_quiet("ASF?"))
            self.assertEqual(59999, link.ser._trade_count)
        finally:
            link.close()

    def test_full_parameter_backup_and_restore_round_trip(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            self.assertIn("IAD1", by_key)
            self.assertIn("LIV1", by_key)
            self.assertIn("PST1", by_key)
            self.assertIn("AFT", by_key)
            self.assertEqual("1,60000,3,5,0,0", by_key["IAD1"]["value"])
            by_key["ASF"]["value"] = "8,1"
            plan = core.plan_restore(link, items)
            self.assertEqual(["ASF"], [item["key"] for item in plan["writes"]])
            results = core.write_params(link, plan["writes"], timeout=0.05)
            failures = [item for item in results if item["code"] != "0"]
            self.assertEqual([], failures)
            self.assertEqual("8,1", link.query_quiet("ASF?"))
        finally:
            link.close()


    def test_restore_plan_reports_invalid_and_read_only_items_as_blocked(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = [item for item in core.read_all(link, timeout=0.05)
                     if item["key"] != "ASF"]
            items.append({"key": "ASF", "value": "9;RES"})
            plan = core.plan_restore(link, items)
            blocked = [item["key"] for item in plan["blocked"]]
            self.assertIn("IDN", blocked)
            self.assertIn("TDD", blocked)
            self.assertIn("ASF", blocked)
        finally:
            link.close()

    def test_restore_plan_skips_unchanged_and_protects_sensitive_settings(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            by_key["ASF"]["value"] = "8,1"
            by_key["ENU"]["value"] = "3"
            by_key["ADR"]["value"] = "2"
            by_key["BDR"]["value"] = "5,0,8,1,0"
            by_key["MDD1"]["value"] = '"DIFFERENT-CALIBRATION"'
            by_key["DPF"]["value"] = "123456"
            by_key["DPS"]["value"] = "654321"
            by_key["CLK"]["value"] = "12,00,00,01,01,2026"
            by_key["TAV"]["value"] = "123.4"

            plan = core.plan_restore(link, items)
            write_keys = [item["key"] for item in plan["writes"]]
            blocked_keys = [item["key"] for item in plan["blocked"]]
            self.assertFalse(plan["fatal"])
            self.assertEqual(["ASF", "ENU"], write_keys)
            self.assertIn("ADR", blocked_keys)
            self.assertIn("BDR", blocked_keys)
            self.assertIn("MDD1", blocked_keys)
            self.assertIn("DPF", blocked_keys)
            self.assertIn("DPS", blocked_keys)
            self.assertIn("CLK", blocked_keys)
            self.assertIn("TAV", blocked_keys)
            self.assertGreater(len(plan["unchanged"]), 0)
            self.assertEqual(17, plan["tdd_before"])
            self.assertEqual(1, plan["trade_writes"])
            self.assertEqual(18, plan["estimated_tdd"])
        finally:
            link.close()

    def test_restore_plan_refuses_backup_without_device_identity(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            items = [item for item in items if item["key"] != "IDN"]
            plan = core.plan_restore(link, items)
            self.assertTrue(plan["fatal"])
            self.assertEqual([], plan["writes"])
            self.assertTrue(any("فاقد شناسه" in msg for msg in plan["errors"]))
        finally:
            link.close()


    def test_restore_plan_allows_same_model_firmware_with_different_serial(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            by_key["ASF"]["value"] = "8,1"
            by_key["IDN"]["value"] = 'WE"WE2110","OTHER-SERIAL",P54i'
            plan = core.plan_restore(link, items)
            self.assertFalse(plan["fatal"])
            self.assertIn("ASF", [item["key"] for item in plan["writes"]])
        finally:
            link.close()

    def test_restore_plan_rejects_different_model_or_firmware(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            by_key["ASF"]["value"] = "8,1"
            by_key["IDN"]["value"] = 'WE"WE2110X","OTHER-SERIAL",P54i'
            self.assertTrue(core.plan_restore(link, items)["fatal"])
            by_key["IDN"]["value"] = 'WE"WE2110","OTHER-SERIAL",P55i'
            self.assertTrue(core.plan_restore(link, items)["fatal"])
            by_key["IDN"]["value"] = 'HB"WE2110","OTHER-SERIAL",P54i'
            self.assertTrue(core.plan_restore(link, items)["fatal"])
        finally:
            link.close()

    def test_restore_plan_normalizes_echoed_iad_index_for_par_values(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            by_key["IAD1"]["value"] = "60000,3,5,0,0"
            plan = core.plan_restore(link, items)
            self.assertIn("IAD1", plan["unchanged"])
            self.assertNotIn("IAD1", [item["key"] for item in plan["writes"]])
        finally:
            link.close()


    def test_trade_preflight_refuses_to_reach_lock_threshold(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            link.ser._trade_count = 59999
            link.ser._params["TDD"] = "59999"
            budget = core.trade_preflight(link, 1)
            self.assertFalse(budget["ok"])
            self.assertEqual(59999, budget["before"])
            self.assertEqual(60000, budget["projected"])
        finally:
            link.close()

    def test_restore_plan_blocks_trade_writes_at_tdd_limit(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            items = core.read_all(link, timeout=0.05)
            by_key = {item["key"]: item for item in items}
            by_key["ENU"]["value"] = "3"
            link.ser._trade_count = 60000
            link.ser._params["TDD"] = "60000"

            plan = core.plan_restore(link, items)
            self.assertTrue(plan["fatal"])
            self.assertEqual([], plan["writes"])
            self.assertEqual(60000, plan["tdd_before"])
            self.assertEqual(1, plan["trade_writes"])
        finally:
            link.close()


    def test_manual_command_validation_blocks_batch_and_sensitive_bypasses(self):
        self.assertFalse(core.validate_manual_command("TAS1;ENU3")["ok"])
        self.assertFalse(core.validate_manual_command("ADR2")["ok"])
        self.assertFalse(core.validate_manual_command("BDR6,0,8,1,0")["ok"])
        self.assertFalse(core.validate_manual_command("MDD1,blob")["ok"])
        self.assertFalse(core.validate_manual_command("LDW")["ok"])
        self.assertFalse(core.validate_manual_command("POR1,0,0,0")["ok"])
        self.assertFalse(core.validate_manual_command("CDL")["ok"])
        self.assertFalse(core.validate_manual_command("TAR")["ok"])
        self.assertFalse(core.validate_manual_command("DPF123456")["ok"])
        self.assertFalse(core.validate_manual_command("DPS654321")["ok"])
        self.assertFalse(core.validate_manual_command("CLK12,00,00")["ok"])
        self.assertFalse(core.validate_manual_command("TAV123.4")["ok"])
        self.assertTrue(core.validate_manual_command("IDN?")["ok"])
        self.assertTrue(core.validate_manual_command("IAD1,60000,3,5,0,0")["trade"])
        self.assertTrue(core.validate_manual_command("IAD?1")["ok"])
        self.assertEqual("TAS1", core.validate_manual_command("TAS1;")["command"])

    def test_backup_writer_rejects_untrusted_setters_and_injection(self):
        self.assertIsNone(core.build_command({
            "key": "IDN", "setter": "IDN", "value": "BAD", "writable": True
        }))
        self.assertIsNone(core.build_command({
            "key": "TAS", "setter": "RES", "value": "1", "writable": True
        }))
        # Legacy backups can omit derived metadata; the command is still
        # built from the trusted parameter map, never from backup command text.
        self.assertEqual("TAS1", core.build_command({
            "key": "TAS", "value": "1"
        }))
        self.assertEqual("ENU2", core.build_command({
            "key": "ENU", "value": "2", "writable": False
        }))
        self.assertIsNone(core.build_command({
            "key": "TAS", "setter": "TAS", "value": "1;RES", "writable": True
        }))
        self.assertIsNone(core.build_command({
            "key": "IAD9", "setter": "IAD", "index": 9, "value": "1,2,3",
            "writable": True
        }))
        self.assertEqual("IAD1,60000,3,5,0,0", core.build_command({
            "key": "IAD1", "setter": "IAD", "index": 1,
            "value": "1,60000,3,5,0,0", "writable": True
        }))


    def test_trade_counter_lock_at_60000(self):
        self.select()
        self.dev._trade_count = 59999
        self.dev._params["TDD"] = "59999"
        self.assertEqual("0", self.exchange("ENU3"))
        self.assertEqual("60000", self.exchange("TDD?"))
        self.assertEqual("3", self.exchange("ENU4"))
        self.assertEqual("60000", self.exchange("TDD?"))


    def test_ldw_zero_calibration_resets_weight_and_increments_tdd(self):
        self.select()
        before = float(self.exchange("MSV?"))
        self.assertGreater(before, 40.0)
        self.assertEqual("0", self.exchange("LDW"))
        after = float(self.exchange("MSV?"))
        self.assertLess(abs(after), 0.1)
        self.assertEqual("18", self.exchange("TDD?"))

    def test_tare_zero_and_unknown_command(self):
        self.select()
        self.assertEqual("0", self.exchange("TAR"))
        self.assertEqual("0", self.exchange("CDL"))
        self.assertEqual("?", self.exchange("XYZ?"))

    def test_read_combines_queued_replies_without_reordering(self):
        self.dev._reply("FIRST")
        self.dev._reply("SECOND")
        self.assertEqual(b"FIRST\r\nSECOND\r\n", self.dev.read(256))

    def test_partial_reads_preserve_reply_order(self):
        self.dev._reply("FIRST")
        self.dev._reply("SECOND")
        actual = bytearray()
        for _ in range(len(b"FIRST\r\nSECOND\r\n")):
            actual.extend(self.dev.read(1))
        self.assertEqual(b"FIRST\r\nSECOND\r\n", bytes(actual))

    def test_res_is_silent_and_preserves_settings_and_trade_counter(self):
        self.select()
        self.assertEqual("0", self.exchange("TAS1"))
        self.assertEqual("0", self.exchange("ENU3"))
        trade_count = self.exchange("TDD?")
        self.dev.write(b"RES;")
        self.assertEqual(b"", self.dev.read(16))
        self.assertEqual("?", self.exchange("TAS?"))
        self.select()
        self.assertEqual("1", self.exchange("TAS?"))
        self.assertEqual(trade_count, self.exchange("TDD?"))

    def test_manual_console_rejects_unimplemented_setters(self):
        self.assertFalse(core.validate_manual_command("ACL1")["ok"])
        self.assertFalse(core.validate_manual_command("PRT1")["ok"])
        self.assertTrue(core.validate_manual_command("ACL?")["ok"])
        self.assertTrue(core.validate_manual_command("CWT60000")["ok"])
        self.assertFalse(core.validate_manual_command("CWT60000")["trade"])
        self.assertTrue(core.validate_manual_command("ICR60")["trade"])

    def test_trade_preflight_blocks_when_dpf_full_access_is_locked(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            self.assertEqual("0", link.execute("DPF123456")[0])
            budget = core.trade_preflight(link, 1)
            self.assertFalse(budget["ok"])
            self.assertIn("Full", budget["reason"])
            self.assertEqual("0", link.execute("DPF123456")[0])
            self.assertTrue(core.trade_preflight(link, 1)["ok"])
        finally:
            link.close()

    def test_tdd1_saves_parameters_without_incrementing_trade_counter(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            before = link.ser._trade_count
            self.assertEqual("0", link.execute("ASF8,1")[0])
            self.assertEqual("0", link.execute("TDD1")[0])
            self.assertEqual("8,1", link.ser._saved_params["ASF"])
            self.assertEqual(before, link.ser._trade_count)
            self.assertEqual("0", link.execute("ASF2,0")[0])
            self.assertEqual("0", link.execute("TDD2")[0])
            self.assertEqual("8,1", link.query_quiet("ASF?"))
        finally:
            link.close()

    def test_full_password_unlock_and_relock_on_tdd1(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            self.assertEqual("0", link.query_quiet("DPS?"))
            self.assertEqual("0", link.execute("DPF123456")[0])
            self.assertEqual("1", link.query_quiet("DPF?"))
            self.assertEqual("?", link.execute("ENU2")[0])
            # Non-trade parameters remain writable while Full access is locked.
            self.assertEqual("0", link.execute("ASF8,1")[0])
            self.assertEqual("0", link.execute("DPF123456")[0])
            self.assertEqual("0", link.execute("ENU2")[0])
            self.assertEqual("0", link.execute("TDD1")[0])
            self.assertEqual("1", link.query_quiet("DPF?"))
        finally:
            link.close()

    def test_p54_trade_counter_classification_matches_parameter_reference(self):
        self.assertFalse(core.command_is_trade("CWT60000"))
        self.assertTrue(core.command_is_trade("ICR60"))
        self.assertTrue(core.command_is_trade("MTD2"))
        self.assertFalse(core.command_is_trade("ZST1"))
        self.assertTrue(core.command_is_trade("ZST0,0,3,0"))
        self.assertTrue(core.command_is_trade("ZST,,,10"))
        self.assertFalse(core.command_is_trade("ZST?"))

    def test_write_group_trade_budget_and_nontrade_command(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            before = link.ser._trade_count
            result = core.write_group(link, [
                ("CWT", "CWT60000"),
                ("ICR", "ICR60"),
                ("MTD", "MTD2"),
            ])
            self.assertEqual(["0", "0", "0"], [item[2] for item in result])
            self.assertEqual(2, link.ser._trade_count - before)
        finally:
            link.close()

    def test_simulator_zst_trade_counter_is_field_sensitive(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            before = link.ser._trade_count
            self.assertEqual("0", link.execute("ZST1")[0])
            self.assertEqual(before, link.ser._trade_count)
            self.assertEqual("0", link.execute("ZST,,,10")[0])
            self.assertEqual(before + 1, link.ser._trade_count)
            self.assertEqual("1,0,3,10", link.query_quiet("ZST?"))
        finally:
            link.close()

    def test_parse_por_requires_eight_binary_flags(self):
        parsed = core.parse_por("0,1,0,1,1,0,1,0")
        self.assertEqual(("0", "1", "0", "1"), parsed["outputs"])
        self.assertEqual(("1", "0", "1", "0"), parsed["inputs"])
        self.assertIsNone(core.parse_por("0,1,0,1"))
        self.assertIsNone(core.parse_por("0,1,0,1,1,0,1,x"))

    def test_parse_bdr_and_match_pc_serial_settings(self):
        cfg = core.parse_bdr("6,0,8,1,0")
        self.assertEqual(
            {"baud": 9600, "baud_code": 6, "parity": "N", "parity_code": 0,
             "bytesize": 8, "stopbits": 1, "termination": "0"},
            cfg)
        self.assertEqual("0", cfg["termination"])
        cfg_on = core.parse_bdr("6,0,8,1,1")
        self.assertEqual("1", cfg_on["termination"])
        self.assertEqual([], core.bdr_mismatches(cfg, 9600, "N", 8, 1))
        self.assertTrue(core.bdr_mismatches(cfg, 19200, "N", 8, 1))
        self.assertIsNone(core.parse_bdr("6,0,8,1"))

    def test_open_port_supports_two_stop_bits(self):
        from unittest.mock import patch
        with patch.object(core.serial, "Serial") as serial_ctor:
            core.open_port("COM_TEST", 9600, stopbits=2)
            self.assertEqual(core.serial.STOPBITS_TWO,
                             serial_ctor.call_args.kwargs["stopbits"])
        with self.assertRaises(core.LinkError):
            core.Device(core.VIRTUAL_PORT, stopbits=3)

    def test_query_quiet_normalizes_protocol_not_understood_reply(self):
        link = core.Device(core.VIRTUAL_PORT, 9600, sniff=0.01)
        try:
            self.assertTrue(link.select(1))
            self.assertIsNone(link.query_quiet("XYZ?"))
            # The raw console path still exposes the literal device reply.
            self.assertEqual("?", link.command("XYZ?"))
        finally:
            link.close()

    def test_unknown_setter_is_rejected(self):
        self.select()
        self.assertEqual("?", self.exchange("XYZ1"))

    def test_por_output_mask_is_reflected_in_status_query(self):
        self.select()
        self.assertEqual("0", self.exchange("POR1010"))
        self.assertEqual("1,0,1,0,0,0,0,0", self.exchange("POR?"))
        self.assertEqual("0", self.exchange("POR0,1,0,1"))
        self.assertEqual("0,1,0,1,0,0,0,0", self.exchange("POR?"))

    def test_close_unblocks_a_reader_with_infinite_timeout(self):
        dev = SimulatorSerial(timeout=None)
        result = []
        reader = threading.Thread(target=lambda: result.append(dev.read(1)))
        reader.start()
        time.sleep(0.02)
        dev.close()
        reader.join(timeout=0.5)
        self.assertFalse(reader.is_alive(), "reader remained blocked after close")
        self.assertEqual([b""], result)


if __name__ == "__main__":
    unittest.main()
