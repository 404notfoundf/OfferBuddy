from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tayama-admission.yml"
REGISTRY = ROOT / "gates" / "registry.yml"
TAYAMA_COMMIT = "8c0351056771ae5dff4d1d72b5e00cbb771dbd7d"


class TayamaAdmissionContractTest(unittest.TestCase):
    def test_workflow_keeps_admission_untrusted_and_read_only(self):
        text = WORKFLOW.read_text(encoding="utf-8").replace("\r\n", "\n")

        self.assertIn("on:\n  pull_request:", text)
        self.assertNotIn("pull_request_target", text)
        self.assertIn("permissions:\n  contents: read\n", text)
        self.assertNotIn("CURSOR_API_KEY", text)
        checkouts = text.count("uses: actions/checkout@v4")
        self.assertEqual(checkouts, 2)
        self.assertEqual(text.count("persist-credentials: false"), checkouts)

    def test_tayama_source_action_and_artifact_contract_are_pinned(self):
        text = WORKFLOW.read_text(encoding="utf-8").replace("\r\n", "\n")

        self.assertIn("repository: 404notfoundf/TayamaAgent", text)
        self.assertIn(f"ref: {TAYAMA_COMMIT}", text)
        self.assertIn(
            f"uses: 404notfoundf/TayamaAgent/.github/actions/tayama-ci@{TAYAMA_COMMIT}",
            text,
        )
        self.assertIn("operation: admission", text)
        self.assertIn(
            "artifact-name: tayama-admission-${{ github.run_id }}-${{ github.run_attempt }}",
            text,
        )

    def test_release_gates_run_real_tests_and_require_signoff(self):
        text = REGISTRY.read_text(encoding="utf-8").replace("\r\n", "\n")

        self.assertIn('test: "python -m unittest discover -s tests"', text)
        self.assertIn(
            "  - id: unit-test\n"
            "    modes: [admission, release]\n"
            "    runner: script\n"
            "    required: true",
            text,
        )
        self.assertIn(
            "  - id: human-signoff\n"
            "    modes: [release]\n"
            "    runner: human\n"
            "    required: true",
            text,
        )


if __name__ == "__main__":
    unittest.main()
