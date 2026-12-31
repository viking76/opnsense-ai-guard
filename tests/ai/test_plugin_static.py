import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/os-ai-guard"
MVC = PLUGIN / "src/opnsense/mvc/app"


class PluginStaticTests(unittest.TestCase):
    def test_model_declares_mount_and_fields(self):
        root = ET.parse(MVC / "models/OPNsense/AIGuard/General.xml").getroot()
        self.assertEqual(root.findtext("mount"), "//OPNsense/ai_guard/general")
        names = [item.tag for item in root.find("items")]
        self.assertIn("enabled", names)
        self.assertIn("database", names)

    def test_acl_covers_ui_and_api(self):
        root = ET.parse(MVC / "models/OPNsense/AIGuard/ACL/ACL.xml").getroot()
        patterns = [pattern.text for pattern in root.findall(".//pattern")]
        self.assertIn("ui/ai_guard/*", patterns)
        self.assertIn("api/ai_guard/*", patterns)

    def test_menu_points_to_general_page(self):
        root = ET.parse(MVC / "models/OPNsense/AIGuard/Menu/Menu.xml").getroot()
        urls = [element.attrib.get("url") for element in root.findall(".//General")]
        self.assertIn("/ui/ai_guard/general/index", urls)

    def test_form_declares_expected_fields(self):
        root = ET.parse(MVC / "controllers/OPNsense/AIGuard/forms/general.xml").getroot()
        ids = [field.findtext("id") for field in root.findall("field")]
        self.assertIn("general.enabled", ids)
        self.assertIn("general.database", ids)

    def test_analysis_controller_escapes_arguments_and_exposes_actions(self):
        text = (
            MVC / "controllers/OPNsense/AIGuard/Api/AnalysisController.php"
        ).read_text(encoding="utf-8")
        for snippet in [
            "escapeshellarg",
            "statusAction",
            "anomaliesAction",
            "incidentsAction",
            "validateAction",
        ]:
            self.assertIn(snippet, text)

    def test_analysis_controller_guards_exec_and_validates_payload(self):
        text = (
            MVC / "controllers/OPNsense/AIGuard/Api/AnalysisController.php"
        ).read_text(encoding="utf-8")
        self.assertIn("function_exists('exec')", text)
        self.assertIn("invalid validation payload", text)
        self.assertIn("Throwable", text)
        self.assertIn("in_array", text)

    def test_settings_controller_uses_mutable_model_base(self):
        text = (
            MVC / "controllers/OPNsense/AIGuard/Api/GeneralController.php"
        ).read_text(encoding="utf-8")
        self.assertIn("ApiMutableModelControllerBase", text)
        self.assertIn("internalModelClass", text)


if __name__ == "__main__":
    unittest.main()
