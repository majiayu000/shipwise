import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class ScaffoldSource(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="shipwise-template-")
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.script=self.root/"scripts/new_project.sh"
        self.script.parent.mkdir()
        shutil.copy2(ROOT/"scripts/new_project.sh",self.script)
        self.projects=self.root/"projects"
        self.projects.mkdir()
        self.template=self.projects/"_template"

    def invoke(self):
        return subprocess.run([str(self.script),"example","cli-tool"],cwd=self.root,
                              text=True,capture_output=True,timeout=8)

    def check_failure(self):
        bad=self.invoke()
        self.assertEqual(bad.returncode,1,bad.stderr)
        self.assertFalse((self.projects/"example").exists(),bad.stderr)
        self.assertIn("Cannot read scaffold template",bad.stderr)
        self.assertIn("project.yaml",bad.stderr)
        self.assertNotIn("Created ",bad.stdout)

    def test_no_template_leaves_no_record_and_can_be_retried(self):
        self.check_failure()
        shutil.copytree(ROOT/"projects/_template",self.template)
        corrected=self.invoke()
        self.assertEqual(corrected.returncode,0,corrected.stderr)
        self.assertTrue((self.projects/"example/project.yaml").is_file())
        generated=self.projects/"example/proof.md"
        generated.write_text("synthetic existing proof\n",encoding="utf8")
        repeated=self.invoke()
        self.assertEqual(repeated.returncode,1)
        self.assertEqual(generated.read_text(),"synthetic existing proof\n")

    def test_incomplete_template_does_not_copy_any_files(self):
        self.template.mkdir()
        (self.template/"proof.md").write_text("sample proof\n",encoding="utf8")
        self.check_failure()
