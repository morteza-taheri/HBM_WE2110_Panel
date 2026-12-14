import ast
import pathlib
import re
import unittest

import we2110_i18n

ROOT = pathlib.Path(__file__).resolve().parent.parent
PERSIAN = re.compile(r"[\u0600-\u06FF]")

# Literals that are intentionally Persian-only:
#  - CMD_HELP is the Persian command reference; command_help() swaps in the
#    complete English document when English is selected.
#  - "بستن" is the Persian branch of an explicit "Close" if/else in the About
#    dialog.
PERSIAN_ONLY_LITERALS = {
    "خلاصهٔ دستورهای WE2110 (HBM 1-WE2110/DOC)",
    "بستن",
}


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
        about = we2110_i18n.about_html("en", "Developer", "3.2.0")
        self.assertIn("not intended for equipment certified for legal-for-trade use", about)
        self.assertIn("Developer", about)

    def test_english_translates_loopback_and_physical_io_safety_guidance(self):
        source = (
            "این گزینه فقط راهنماست و تست خودکار انجام نمی‌دهد.\n\n"
            "۱) کابل را حتماً از WE2110 جدا کنید.\n"
            "۲) فقط در سمت آداپتور/کامپیوتر، پایه‌های TXD و RXD را مطابق نقشه همان آداپتور به هم وصل کنید.\n"
            "۳) هرگز پایه‌های ۲ و ۳ را در حالی که کابل به WE2110 متصل است اتصال کوتاه نکنید.\n"
            "۴) این برنامه پاسخ Loopback را به‌صورت خودکار تشخیص نمی‌دهد؛ برای تست واقعی از ابزار ترمینال سریال استفاده کنید."
        )
        translated = we2110_i18n.translate(source, "en")
        self.assertIn("Disconnect the cable from the WE2110", translated)
        self.assertIn("Never short pins 2 and 3", translated)
        self.assertNotIn("کابل", translated)

    def test_english_dialog_and_backup_status_translations(self):
        self.assertEqual("BDR mismatch", we2110_i18n.translate("عدم تطابق BDR", "en"))
        self.assertEqual("Save backup", we2110_i18n.translate("ذخیرهٔ پشتیبان", "en"))
        self.assertIn("projected value after restore", we2110_i18n.translate(
            "\nTDD فعلی: %d  →  برآورد پس از Restore: %d", "en"))

    def test_tdd1_unknown_output_state_is_explained_in_english(self):
        text = we2110_i18n.translate(
            "POR? پاسخ معتبر نداد؛ وضعیت خروجی‌ها نامشخص است و برای جلوگیری از ذخیره ناخواسته TDD1 اجرا نشد.",
            "en")
        self.assertIn("output state is unknown", text)
        self.assertIn("TDD1 was blocked", text)

    def test_prs3_auto_format_selector_is_localized(self):
        self.assertEqual("Auto transmit format (PRS3)",
                         we2110_i18n.translate("قالب ارسال خودکار (PRS3)", "en"))
        self.assertEqual("Automatic format D",
                         we2110_i18n.translate("قالب خودکار D", "en"))
        self.assertEqual("Customer format",
                         we2110_i18n.translate("قالب سفارشی", "en"))
        self.assertEqual("Offset Columns (PRS4)",
                         we2110_i18n.translate("تعداد ستون خالی (PRS4)", "en"))


    def test_printer_offset_validation_message_is_english(self):
        self.assertEqual(
            "PRS4 must be 0–20 and PRS5 must be 0–10; invalid values were not sent.",
            we2110_i18n.translate(
                "PRS4 باید بین ۰ تا ۲۰ و PRS5 بین ۰ تا ۱۰ باشد؛ مقدار نامعتبر ارسال نشد.",
                "en"))

    def test_prs_command_delimiter_error_is_english(self):
        self.assertIn("requires a comma after the command name",
                      we2110_i18n.translate(
                          "دستور PRS باید با ویرگول پس از نام فرمان نوشته شود؛ نمونه: PRS,2,3,,2,3",
                          "en"))

    def test_cof_options_and_binary_warning_are_english(self):
        self.assertEqual("COF output format",
                         we2110_i18n.translate("قالب خروجی COF", "en"))
        self.assertEqual("3 – ASCII, weight only (default)",
                         we2110_i18n.translate("۳ - ASCII، فقط وزن (پیش‌فرض)", "en"))
        warning = we2110_i18n.translate(
            "قالب COF8 باینری است؛ نمایش زنده وزن در این نسخه غیرفعال است. یک قالب ASCII انتخاب کنید.",
            "en")
        self.assertIn("COF8 is binary", warning)
        self.assertIn("Select an ASCII format", warning)

    def test_manual_msv_binary_warning_is_english(self):
        warning = we2110_i18n.translate(
            "پاسخ MSV? در قالب فعلی باینری یا نامشخص است؛ برای جلوگیری از تجزیه اشتباه، پرس‌وجوی وزن متوقف شد. ابتدا یک قالب ASCII انتخاب کنید.",
            "en")
        self.assertIn("current COF response is binary or unknown", warning)
        self.assertIn("select an ASCII format first", warning)

    def test_formatted_dynamic_messages_keep_values_and_translate_labels(self):
        self.assertEqual(
            "3 parameters checked; 2 actual replies; restorable values: 1.",
            we2110_i18n.translate(
                "3 پارامتر بررسی شد؛ 2 پاسخ واقعی، 1 مورد قابل بازیابی.", "en"))
        self.assertEqual(
            "Changing address to 7: accepted",
            we2110_i18n.translate("تغییر آدرس به 7: accepted", "en"))

    def test_every_persian_ui_literal_has_english_coverage(self):
        """No Persian literal in the main window may render untranslated in English."""
        source = (ROOT / "we2110_panel_qt.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        untranslated = []
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                continue
            text = node.value
            if not PERSIAN.search(text):
                continue
            if any(text.startswith(prefix) for prefix in PERSIAN_ONLY_LITERALS):
                continue
            if text in we2110_i18n._TRANSLATIONS:
                continue
            if PERSIAN.search(we2110_i18n.translate(text, "en")):
                untranslated.append((node.lineno, text.splitlines()[0][:70]))
        self.assertEqual([], untranslated, "Persian literals without English text")

    def test_compound_safety_dialogs_keep_values_and_read_in_english(self):
        prompt = we2110_i18n.translate(
            "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\n"
            "TDD فعلی: %d  →  برآورد پس از عملیات: %d\n"
            "فرمان‌ها: %s\n\nادامه بدهم؟" % (3, 17, 20, "ASF9,0"), "en")
        self.assertIn("includes 3 trade-relevant writes", prompt)
        self.assertIn("Current TDD: 17", prompt)
        self.assertIn("projected TDD after operation: 20", prompt)
        self.assertIn("ASF9,0", prompt)
        self.assertNotIn("شمارنده", prompt)

    def test_no_response_dialog_is_english(self):
        text = we2110_i18n.translate(
            "پورت باز شد ولی دستگاه به آدرس %d پاسخ نداد.\n\n"
            "۱) مطمئن شوید SER 1 روی NET است (در AUTO.LO دستورها نادیده گرفته می‌شوند).\n"
            "۲) BusScan را بزنید تا آدرس درست پیدا شود.\n"
            "۳) Baud و Parity را بررسی کنید." % 7, "en")
        self.assertIn("device at address 7 did not respond", text)
        self.assertIn("SER 1 is set to NET", text)
        self.assertNotIn("دستگاه", text)

    def test_remote_input_tooltip_is_english(self):
        tooltip = (
            "توابع ورودی ریموت (RBT):\n"
            "  –  بدون تابع\n"
            "  0  کلید ZERO        P  کلید PRINT\n"
            "  t  کلید TARE        b  خالی کردن نمایش\n"
            "  G  کلید GROSS       L  قفل دستگاه\n"
            "  S  نمایش مجموع      C  پاک کردن مجموع\n"
            "  u  لغو آخرین جمع    1  ارسال تکی به Serial 1\n"
            "  2  ارسال تکی به Serial 2\n"
            "  H  نگه‌داشتن نمایش   E  ذخیره قله\n"
            "  F  نمایش وزن زنده")
        translated = we2110_i18n.translate(tooltip, "en")
        self.assertTrue(translated.startswith("Remote input functions (RBT):"))
        self.assertIn("save peak value", translated)
        self.assertFalse(PERSIAN.search(translated))


if __name__ == "__main__":
    unittest.main()
