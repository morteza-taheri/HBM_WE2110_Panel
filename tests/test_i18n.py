import unittest

import we2110_i18n


class LocalizationTests(unittest.TestCase):
    def test_english_translates_core_navigation_and_controls(self):
        self.assertEqual("Select", we2110_i18n.translate("  انتخاب  ", "en").strip())
        self.assertEqual("Save TDD1", we2110_i18n.translate("ذخیره TDD1", "en"))
        self.assertEqual("English", we2110_i18n.translate("English", "en"))
        self.assertEqual("Persian", we2110_i18n.translate("فارسی", "en"))

    def test_persian_is_the_default_and_preserves_original_text(self):
        self.assertEqual("ذخیره TDD1", we2110_i18n.translate("ذخیره TDD1", "fa"))

    def test_protocol_tokens_are_never_translated(self):
        for token in ("TDD1", "ADR?", "MSV?", "IAD1,60000,3,5,0,0", "WE2110"):
            self.assertEqual(token, we2110_i18n.translate(token, "en"))

    def test_english_command_reference_and_safety_notes(self):
        help_text = we2110_i18n.command_help("en", "متن فارسی")
        self.assertIn("Command Reference", help_text)
        self.assertIn("TDD0", help_text)
        self.assertIn("all four physical outputs are OFF", help_text)
        self.assertNotIn("متن فارسی", help_text)

    def test_persian_command_reference_is_preserved(self):
        self.assertEqual("راهنمای فارسی", we2110_i18n.command_help("fa", "راهنمای فارسی"))

    def test_about_dialog_has_english_compliance_warning(self):
        about = we2110_i18n.about_html("en", "Developer", "3.1.0")
        self.assertIn("not intended for equipment certified for legal-for-trade use", about)
        self.assertIn("Developer", about)


if __name__ == "__main__":
    unittest.main()
