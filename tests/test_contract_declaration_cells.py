import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class ContractDeclarations(unittest.TestCase):
    def invoke(self,template,contract):
        with tempfile.TemporaryDirectory(prefix="shipwise-contract-") as tmp:
            root=Path(tmp)
            script=root/"scripts/check_template_variables.sh"
            script.parent.mkdir()
            shutil.copy2(ROOT/"scripts/check_template_variables.sh",script)
            t=root/"templates"
            t.mkdir()
            (root/"projects/_template").mkdir(parents=True)
            (t/"greeting.md").write_text(template,encoding="utf8")
            (t/"VARIABLES.md").write_text(contract,encoding="utf8")
            return subprocess.run([str(script)],cwd=root,capture_output=True,
                                  text=True,timeout=8)

    def test_prose_and_source_references_do_not_declare_a_variable(self):
        contract=("Like {{display_name}} in the overview.\n"
                  "| Variable | Source |\n|---|---|\n"
                  "| ~{{title}}~ | Derived from ~{{display_name}}~ |\n").replace("~",chr(96))
        result=self.invoke("Hello {{display_name}}, read {{title}}\n",contract)
        self.assertEqual(result.returncode,1,result.stdout)
        self.assertEqual(result.stderr,
                         "Undocumented template placeholders:\n{{display_name}}\n")

    def test_readiness_columns_declare_variables_but_alias_targets_do_not(self):
        contract=("| Check | Status variable | Evidence variable | Next-action variable |\n"
                  "|---|---|---|---|\n"
                  "| Demo | ~{{demo_status}}~ | ~{{demo_evidence}}~ | ~{{demo_next}}~ |\n\n"
                  "| Localized variable | Canonical variable |\n"
                  "|---|---|\n| ~{{证据}}~ | ~{{not_declared}}~ |\n").replace("~",chr(96))
        result=self.invoke("{{demo_status}} {{demo_evidence}} {{demo_next}} {{证据}}\n",contract)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("all 4 placeholders",result.stdout)
        result=self.invoke("{{not_declared}}\n",contract)
        self.assertEqual(result.returncode,1,result.stdout)
        self.assertIn("{{not_declared}}",result.stderr)

    def test_multiple_and_localized_names_in_a_declaration_are_accepted(self):
        contract=("| Variable | Source |\n|---|---|\n"
                  "| ~{{label}}~, ~{{标题}}~ | Chinese label |\n").replace("~",chr(96))
        result=self.invoke("{{label}} {{标题}}\n",contract)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("all 2 placeholders",result.stdout)
