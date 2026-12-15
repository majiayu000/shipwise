import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class ScaffoldFields(unittest.TestCase):
    def run_template(self, template):
        with tempfile.TemporaryDirectory(prefix="shipwise-tests-") as tmp:
            root=Path(tmp)/"checkout with spaces"
            script=root/"scripts/new_project.sh"
            script.parent.mkdir(parents=True)
            shutil.copy2(ROOT/"scripts/new_project.sh",script)
            config=root/"projects/_template/project.yaml"
            config.parent.mkdir(parents=True)
            config.write_text(template,encoding="utf8")
            result=subprocess.run([str(script),"edition-3.1","library-sdk"],cwd=tmp,
                                  capture_output=True,text=True,timeout=8)
            created=(root/"projects/edition-3.1/project.yaml").read_text(encoding="utf8")
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("Created ",result.stdout)
            self.assertEqual(config.read_text(),template)
            return created

    def test_comments_and_nested_fields_are_not_placeholders(self):
        old='# name: ""\n# archetype: ""\npackage:\n  name: ""\nname: ""\narchetype: ""\n'
        expected=old.replace('\nname: ""\n','\nname: "edition-3.1"\n').replace(
            '\narchetype: ""\n','\narchetype: "library-sdk"\n')
        self.assertEqual(self.run_template(old),expected)

    def test_yaml_spacing_empty_quotes_and_comments(self):
        old="name:   '' # display name\narchetype:  \"\"  # classification\n"
        self.assertEqual(self.run_template(old),
            'name:   "edition-3.1" # display name\narchetype:  "library-sdk"  # classification\n')
