"""Run with: python3 .github/scripts/test_mutation_summary.py"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("summary", Path(__file__).with_name("mutation-summary.py"))
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def mutation(status, index):
    return f"""<mutation status="{status}">
      <sourceFile>Greeting.java</sourceFile><mutatedClass>net.demo.Greeting$Builder</mutatedClass>
      <mutatedMethod>build</mutatedMethod><methodDescription>()V</methodDescription>
      <lineNumber>1</lineNumber><mutator>M</mutator><indexes><index>{index}</index></indexes>
    </mutation>"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ReadPitTest(unittest.TestCase):
    def test_should_keep_best_status_under_owning_module_when_mutant_is_reported_twice(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            write(root / "domain/src/main/java/net/demo/Greeting.java", "")
            # "bootstrap" sorts first: neither the first nor the last report read must simply win
            reports = {
                "bootstrap": [("SURVIVED", 1), ("KILLED", 2), ("NO_COVERAGE", 3), ("RUN_ERROR", 4)],
                "domain": [("KILLED", 1), ("SURVIVED", 2), ("SURVIVED", 3), ("NO_COVERAGE", 4)],
            }
            for module, mutants in reports.items():
                body = "".join(mutation(*m) for m in mutants)
                write(root / module / "target/pit-reports/mutations.xml", f"<mutations>{body}</mutations>")

            groups = summary.read_pit(root)

            self.assertEqual(["domain"], list(groups))
            self.assertEqual(["Killed", "Killed", "Survived", "No coverage"], [m["status"] for m in groups["domain"]])


if __name__ == "__main__":
    unittest.main()
