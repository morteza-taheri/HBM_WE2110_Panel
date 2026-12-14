import unittest

import we2110_core as core


class FakeSerial:
    def __init__(self):
        self.writes = []

    def write(self, payload):
        self.writes.append(payload)

    def flush(self):
        pass


class DeviceEncodingTests(unittest.TestCase):
    def test_transport_rejects_non_latin1_without_writing_replacement_bytes(self):
        dev = core.Device.__new__(core.Device)
        dev.ser = FakeSerial()
        dev._note = lambda *_args: None

        with self.assertRaises(core.LinkError):
            dev._write('PST1,"عنوان فارسی"')
        self.assertEqual([], dev.ser.writes)

        dev._write('PST1,"Cafe"')
        self.assertEqual([b'PST1,"Cafe"'], dev.ser.writes)

    def test_backup_command_builder_rejects_non_latin1_values(self):
        self.assertIsNone(core.build_command({
            "key": "PST1", "value": '"عنوان فارسی"', "setter": "PST"
        }))
        self.assertEqual('PST1,"Cafe"',
                         core.build_command({
                             "key": "PST1", "value": '"Cafe"', "setter": "PST"
                         }))

    def test_manual_console_rejects_non_latin1_values(self):
        result = core.validate_manual_command('PST1,"عنوان فارسی"')
        self.assertFalse(result["ok"])
        self.assertIn("Latin-1", result["reason"])
        self.assertTrue(core.validate_manual_command('PST1,"Cafe"')["ok"])

    def test_cof_format_classification(self):
        self.assertEqual(3, core.parse_cof_format("3"))
        self.assertEqual(3, core.parse_cof_format("003"))
        self.assertEqual("COF3", core.build_command({
            "key": "COF", "value": "003", "setter": "COF"
        }))
        self.assertEqual(10, core.parse_cof_format("10"))
        for value in (1, 3, 5, 7, 9, 10, 11):
            self.assertTrue(core.is_ascii_cof(value), value)
            self.assertFalse(core.is_binary_cof(value), value)
        for value in (0, 2, 4, 6, 8):
            self.assertTrue(core.is_binary_cof(value), value)
            self.assertFalse(core.is_ascii_cof(value), value)
        self.assertIsNone(core.parse_cof_format("99"))
        self.assertIsNone(core.parse_cof_format("unknown"))

    def test_five_field_prs_query_maps_to_parameters_1_2_4_5_6(self):
        self.assertEqual({
            "PRS1": "2", "PRS2": "3", "PRS4": "1", "PRS5": "4", "PRS6": "1"
        }, core.prs_query_to_par_fields("2,3,1,4,1"))
        self.assertEqual({
            "PRS1": "2", "PRS2": "3", "PRS3": "5",
            "PRS4": "1", "PRS5": "4", "PRS6": "1"
        }, core.prs_query_to_par_fields("2,3,5,1,4,1"))

    def test_prs4_and_prs5_bounds_are_enforced_for_restore_and_console(self):
        self.assertEqual("PRS,2,3,5,1,1,1", core.build_command({
            "key": "PRS", "value": "2,3,5,1,1,1", "setter": "PRS"
        }))
        self.assertEqual("PRS,2,3,,1,1,1", core.build_command({
            "key": "PRS", "value": "2,3,1,1,1", "setter": "PRS"
        }))
        self.assertIsNone(core.build_command({
            "key": "PRS", "value": "2,3,5,21,1,1", "setter": "PRS"
        }))
        self.assertFalse(core.validate_manual_command(
            "PRS,2,3,5,1,11,1")["ok"])
        self.assertTrue(core.validate_manual_command(
            "PRS,2,3,5,1,10,1")["ok"])
        self.assertFalse(core.validate_manual_command(
            "PRS2,3,5,1,10,1")["ok"])

    def test_restore_plan_blocks_non_latin1_backup_values(self):
        class Link:
            def query_quiet(self, command, timeout=0.8):
                if command == "IDN?":
                    return 'WE"WE2110","1370218",P54E1'
                return None

        plan = core.plan_restore(Link(), [
            {"key": "IDN", "value": 'WE"WE2110","1370218",P54E1'},
            {"key": "PST1", "value": '"عنوان فارسی"', "setter": "PST"},
        ])
        self.assertFalse(plan["fatal"])
        self.assertFalse(plan["writes"])
        self.assertTrue(any(
            item["key"] == "PST1" and "Latin-1" in item["reason"]
            for item in plan["blocked"]))

    def test_restore_plan_normalizes_five_field_prs_query_values(self):
        class Link:
            def query_quiet(self, command, timeout=0.8):
                if command == "IDN?":
                    return 'WE"WE2110","1370218",P54E1'
                if command == "PRS?":
                    return "1,1,0,0,1"
                return None

        plan = core.plan_restore(Link(), [
            {"key": "IDN", "value": 'WE"WE2110","1370218",P54E1'},
            {"key": "PRS", "value": "2,3,1,1,1", "setter": "PRS"},
        ])
        self.assertFalse(plan["fatal"])
        self.assertTrue(any(
            item["key"] == "PRS" and core.build_command(item) == "PRS,2,3,,1,1,1"
            for item in plan["writes"]))


if __name__ == "__main__":
    unittest.main()
