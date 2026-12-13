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


if __name__ == "__main__":
    unittest.main()
