import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class EmptyVariables(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="shipwise-variables-")
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.script=self.root/"scripts/check_template_variables.sh"
        self.script.parent.mkdir()
        shutil.copy2(ROOT/"scripts/check_template_variables.sh",self.script)
        self.templates=self.root/"templates"
        self.templates.mkdir()
        self.scaffold=self.root/"projects/_template"
        self.scaffold.mkdir(parents=True)
        self.contract=self.templates/"VARIABLES.md"

    def invoke(self):
        return subprocess.run([str(self.script)],cwd=self.root,text=True,
                              capture_output=True,timeout=8)

    def test_no_placeholders_is_a_valid_empty_contract(self):
        (self.templates/"plain.md").write_text("Nothing uses variables.\n")
        self.contract.write_text("# Empty variable contract\n")
        result=self.invoke()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout,"Template variable contract documents all 0 placeholders.\n")

    def test_nonempty_templates_with_empty_contract_get_real_diagnostics(self):
        (self.scaffold/"plain.md").write_text("Hello {{project_name}}\n")
        self.contract.write_text("# Empty variable contract\n")
        result=self.invoke()
        self.assertEqual(result.returncode,1)
        self.assertIn("Undocumented template placeholders:",result.stderr)
        self.assertIn("{{project_name}}",result.stderr)

    def test_a_missing_input_directory_is_not_an_empty_fixture(self):
        self.contract.write_text("# Empty variable contract\n")
        self.scaffold.rmdir()
        result=self.invoke()
        self.assertNotEqual(result.returncode,0)
        self.assertNotIn("documents all 0",result.stdout)
