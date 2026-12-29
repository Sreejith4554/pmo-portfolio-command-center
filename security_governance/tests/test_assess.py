import copy
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assess import InputError, assess, csv_value, export, render_report

BASE=Path(__file__).resolve().parents[1]/"examples"
ASOF=date(2026,12,29)

class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)/"examples"
        shutil.copytree(BASE,self.root)
        self.data=json.loads((self.root/"scenario.json").read_text())
    def tearDown(self):
        self.temp.cleanup()
    def result(self):
        return assess(self.data,self.root,ASOF)
    def test_synthetic_summary(self):
        result=self.result(); self.assertEqual(result["summary"]["controls"],10)
        self.assertEqual(result["summary"]["evidence_current"],5)
        self.assertEqual(result["summary"]["risk_reductions_supported"],1)
        self.assertEqual(result["summary"]["overdue_actions"],1)
        self.assertEqual(result["summary"]["closure_unverified"],1)
    def test_tampering_blocks_risk_reduction(self):
        (self.root/"evidence/CTL-01.txt").write_text("modified")
        result=self.result(); self.assertEqual(result["controls"][0]["status"],"invalid")
        self.assertEqual(result["risks"][0]["reported_score"],16)
    def test_missing_file(self):
        (self.root/"evidence/CTL-01.txt").unlink()
        self.assertEqual(self.result()["controls"][0]["status"],"missing")
    def test_owner_self_review(self):
        self.data["evidence"][0]["reviewer"]=self.data["controls"][0]["owner"]
        self.assertEqual(self.result()["controls"][0]["status"],"invalid")
    def test_wrong_assigned_reviewer(self):
        self.data["evidence"][0]["reviewer"]="Other reviewer"
        self.assertEqual(self.result()["controls"][0]["status"],"invalid")
    def test_future_review(self):
        self.data["evidence"][0]["reviewed_on"]="2027-01-01"
        self.assertEqual(self.result()["controls"][0]["status"],"invalid")
    def test_stale_evidence_no_reduction(self):
        result=self.result(); self.assertEqual(result["controls"][2]["status"],"stale")
        self.assertEqual(result["risks"][1]["reported_score"],20)
    def test_reject_unsafe_path(self):
        self.data["evidence"][0]["file"]="evidence/../../untrusted.txt"
        with self.assertRaises(InputError): self.result()
    def test_reject_absolute_path(self):
        self.data["evidence"][0]["file"]="/etc/passwd"
        with self.assertRaises(InputError): self.result()
    def test_symlink_escape(self):
        path=self.root/"evidence/CTL-01.txt"; path.unlink()
        dest=Path(self.temp.name)/"out.txt";dest.write_text("external")
        path.symlink_to(dest)
        with self.assertRaises(InputError): self.result()
    def test_reject_duplicate_controls(self):
        self.data["controls"].append(copy.deepcopy(self.data["controls"][0]))
        with self.assertRaises(InputError): self.result()
    def test_reject_unknown_control(self):
        self.data["risks"][0]["required_controls"]=["CTL-999"]
        with self.assertRaises(InputError): self.result()
    def test_reject_invalid_risk_score(self):
        self.data["risks"][0]["impact"]=6
        with self.assertRaises(InputError): self.result()
    def test_open_action_blocks_reduction(self):
        a=self.data["actions"][3];a["status"]="open";a["closed_on"]=None
        self.assertFalse(self.result()["risks"][0]["reduction_allowed"])
    def test_stale_approval(self):
        self.data["risks"][0]["approval"]["approved_on"]="2026-11-20"
        self.assertFalse(self.result()["risks"][0]["reduction_allowed"])
    def test_wrong_approver(self):
        self.data["risks"][0]["approval"]["reviewer"]="Risk Owner"
        self.assertEqual(self.result()["risks"][0]["reported_score"],16)
    def test_early_closure_rejected(self):
        self.data["actions"][3]["closed_on"]="2026-11-30"
        self.assertEqual(self.result()["actions"][3]["status"],"closure_unverified")
    def test_non_synthetic_rejected(self):
        self.data["synthetic"]=False
        with self.assertRaises(InputError): self.result()
    def test_html_escape(self):
        self.data["scenario"]="<script>alert(1)</script>"
        report=render_report(self.result())
        self.assertNotIn("<script>",report);self.assertIn("&lt;script&gt;",report)
    def test_report_scroll_regions_are_keyboard_focusable(self):
        report=render_report(self.result())
        self.assertEqual(report.count('tabindex="0" role="region" aria-label="'),3)
    def test_csv_safety(self):
        for text in ("=1+1","+x","-x","@x","  =1","\tX"):
            self.assertTrue(csv_value(text).startswith("'"))
    def test_report_outputs(self):
        output=Path(self.temp.name)/"output"
        export(self.result(),output)
        self.assertEqual(sorted(p.name for p in output.iterdir()),["actions.csv","assessment.json","controls.csv","report.html","risks.csv"])
        self.assertEqual(json.loads((output/"assessment.json").read_text())["summary"],self.result()["summary"])

if __name__=="__main__":unittest.main()
