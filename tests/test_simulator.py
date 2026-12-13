import unittest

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

    def test_first_select_and_identity(self):
        self.select()
        self.assertIn("WE2110", self.exchange("IDN?"))

    def test_address_scan_only_finds_configured_address(self):
        self.select(0)
        self.assertEqual("?", self.exchange("ADR?"))
        self.select(1)
        self.assertEqual("1", self.exchange("ADR?"))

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

    def test_tare_zero_and_unknown_command(self):
        self.select()
        self.assertEqual("0", self.exchange("TAR"))
        self.assertEqual("0", self.exchange("CDL"))
        self.assertEqual("?", self.exchange("XYZ?"))


if __name__ == "__main__":
    unittest.main()
