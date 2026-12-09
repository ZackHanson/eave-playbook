"""Standard-library integrity tests for the eave-playbook repository."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"
PLAYBOOK_PATH = REPO_ROOT / "AGENT-PLAYBOOK.md"
ISSUE_TEMPLATE_PATH = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "problem_report.md"

PUBLIC_DOCS = [
    README_PATH,
    PLAYBOOK_PATH,
    ISSUE_TEMPLATE_PATH,
]

ALL_DOCS = [
    *PUBLIC_DOCS,
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "AgentHandbook.md",
]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


class PlaybookIntegrityTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        for path in ALL_DOCS:
            with self.subTest(path=path.relative_to(REPO_ROOT).as_posix()):
                self.assertTrue(path.is_file(), f"Missing required file: {path}")

    def test_local_markdown_links_resolve(self) -> None:
        link_pattern = re.compile(r"!?\[[^\]]+\]\(([^)]+)\)")
        for doc in ALL_DOCS:
            content = _strip_code_blocks(_read_text(doc))
            for match in link_pattern.finditer(content):
                raw_target = match.group(1).strip()
                if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = raw_target.split("#", 1)[0].strip()
                if not target_path:
                    continue
                resolved = (doc.parent / target_path).resolve()
                with self.subTest(doc=doc.name, target=raw_target):
                    self.assertTrue(
                        resolved.exists(),
                        f"Broken local link '{raw_target}' in {doc.name}",
                    )

    def test_readme_links_playbook_and_has_no_em_or_en_dashes(self) -> None:
        readme = _read_text(README_PATH)
        self.assertIn("(AGENT-PLAYBOOK.md)", readme)
        self.assertIn(
            "https://raw.githubusercontent.com/ZackHanson/eave-playbook/main/AGENT-PLAYBOOK.md",
            readme,
        )
        self.assertNotIn("\u2014", readme, "README.md must not contain em dashes")
        self.assertNotIn("\u2013", readme, "README.md must not contain en dashes")

    def test_playbook_version_header_and_size_guard(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        match = re.search(
            r"^\*\*Playbook version:\s*(\d{4}-\d{2}-\d{2}\.\d+)\*\*$",
            playbook,
            flags=re.MULTILINE,
        )
        self.assertIsNotNone(match, "Valid '**Playbook version: YYYY-MM-DD.N**' header required")
        lf_bytes = len(playbook.replace("\r\n", "\n").encode("utf-8"))
        self.assertLessEqual(
            lf_bytes,
            35 * 1024,
            f"AGENT-PLAYBOOK.md should stay under 35 KiB to avoid fetch truncation (got {lf_bytes} bytes)",
        )
        self.assertIn("Download this raw file to a temporary local file", playbook)

    def test_sequential_numbered_phases_done_when_and_section_refs(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        prose = _strip_code_blocks(playbook)
        phase_matches = list(re.finditer(r"^##\s+(\d+)\.\s+.+$", prose, flags=re.MULTILINE))
        self.assertGreaterEqual(len(phase_matches), 6, "Expected numbered phases in AGENT-PLAYBOOK.md")

        numbers = [int(m.group(1)) for m in phase_matches]
        expected = list(range(1, len(numbers) + 1))
        self.assertEqual(numbers, expected, f"Phases must be sequential 1..N, found {numbers}")

        for idx, match in enumerate(phase_matches):
            start = match.end()
            end = phase_matches[idx + 1].start() if idx + 1 < len(phase_matches) else len(prose)
            body = prose[start:end]
            with self.subTest(phase=numbers[idx]):
                self.assertIn(
                    "**Done when:**",
                    body,
                    f"Phase {numbers[idx]} must include a '**Done when:**' gate",
                )

        valid_sections = set(expected)
        for m in re.finditer(r"\bsection\s+(\d+)\b", prose, flags=re.IGNORECASE):
            num = int(m.group(1))
            self.assertIn(num, valid_sections, f"Invalid section reference: {m.group(0)}")

        for m in re.finditer(r"\bsections\s+(\d+)\s*(?:-|–|and)\s*(\d+)\b", prose, flags=re.IGNORECASE):
            first, second = int(m.group(1)), int(m.group(2))
            self.assertIn(first, valid_sections, f"Invalid section reference: {m.group(0)}")
            self.assertIn(second, valid_sections, f"Invalid section reference: {m.group(0)}")
            self.assertLessEqual(first, second, f"Out-of-order section range: {m.group(0)}")

    def test_issue_template_matches_playbook_problem_report_fields(self) -> None:
        template = _read_text(ISSUE_TEMPLATE_PATH)
        playbook = _read_text(PLAYBOOK_PATH)

        template_fields = re.findall(r"^\*\*([^*\n]+?):\*\*", template, flags=re.MULTILINE)
        self.assertTrue(template_fields, "Expected bold field labels in problem_report.md")
        self.assertNotIn("digest", template.lower(), "Removed SHA-256 digest should not linger in issue template")

        report_blocks = re.findall(
            r"```text\s*\n(Title:.*?)```",
            playbook,
            flags=re.DOTALL,
        )
        self.assertEqual(len(report_blocks), 1, "Expected one problem report preview block in AGENT-PLAYBOOK.md")

        playbook_fields = [
            m.group(1).strip()
            for m in re.finditer(r"^([A-Za-z][A-Za-z0-9 /()-]+):", report_blocks[0], flags=re.MULTILINE)
            if m.group(1).strip() != "Title"
        ]
        self.assertEqual(
            playbook_fields,
            template_fields,
            "Problem report fields in AGENT-PLAYBOOK.md must match .github/ISSUE_TEMPLATE/problem_report.md",
        )
        self.assertIn("https://github.com/ZackHanson/eave-playbook/issues", playbook)

    def test_canonical_yaml_and_index_jsonl_examples_match(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        md_blocks = re.findall(r"```markdown\s*\n(.*?)```", playbook, flags=re.DOTALL)
        self.assertEqual(len(md_blocks), 1, "Expected one canonical Markdown transcript example")
        transcript = md_blocks[0]

        fm_match = re.match(r"^---\n(.*?)\n---\n", transcript, flags=re.DOTALL)
        self.assertIsNotNone(fm_match, "Canonical transcript example must start with YAML frontmatter")
        frontmatter = fm_match.group(1)

        for required_key in (
            "schema_version:",
            "recording_id:",
            "status: unreviewed",
            "captured_at_local:",
            "captured_at_utc:",
            "date_source:",
            "duration_seconds:",
            "language:",
            "local_audio_ref:",
            "source_files:",
            "speakers:",
            "pipeline:",
            "embedder:",
            "quality_flags:",
        ):
            with self.subTest(frontmatter_key=required_key):
                self.assertIn(required_key, frontmatter)

        json_blocks = re.findall(r"```json\s*\n(.*?)```", playbook, flags=re.DOTALL)
        self.assertEqual(len(json_blocks), 1, "Expected one index.jsonl example block")
        entry = json.loads(json_blocks[0].strip())
        self.assertIn(f'recording_id: {entry["recording_id"]}', frontmatter)
        self.assertEqual(entry["status"], "unreviewed")
        self.assertIn(f'captured_at_local: "{entry["captured_at_local"]}"', frontmatter)
        self.assertRegex(entry["captured_at_local"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
        self.assertIn(f'date_source: {entry["date_source"]}', frontmatter)
        self.assertIn(f'duration_seconds: {entry["duration_seconds"]}', frontmatter)
        self.assertIn("partial_unmatched_speakers", entry["quality_flags"])
        self.assertIn("partial_unmatched_speakers", frontmatter)
        self.assertIn("[overlap]", transcript)
        self.assertIn(entry["recording_id"][:12], entry["path"])

    def test_cli_commands_in_prose_exist_in_cli_block(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        cli_blocks = re.findall(r"```text\s*\n(eave setup.*?)```", playbook, flags=re.DOTALL)
        self.assertEqual(len(cli_blocks), 1, "Expected one CLI summary block in Section 6")

        defined_cmds = {
            m.group(1)
            for m in re.finditer(r"^eave\s+([a-z][a-z0-9-]*)\b", cli_blocks[0], flags=re.MULTILINE)
        }
        self.assertIn("start", defined_cmds)
        self.assertIn("report-problem", defined_cmds)
        self.assertIn("uninstall", defined_cmds)

        prose = _strip_code_blocks(playbook)
        referenced_cmds = {
            m.group(1)
            for m in re.finditer(r"`eave\s+([a-z][a-z0-9-]*)\b", prose)
        }
        missing = sorted(referenced_cmds - defined_cmds)
        self.assertEqual(missing, [], f"CLI commands referenced in prose missing from CLI block: {missing}")

    def test_crisp_defaults_and_no_removed_bureaucracy(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        for forbidden in (
            "YAML or TOML",
            "```powershell",
            "setup receipt",
            "activation manifest",
            "owner_local",
            "tabletop",
            ".github/ISSUE_TEMPLATE/problem_report.md",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, playbook)

        for anchor in (
            "setup-state.json",
            "status: unreviewed",
            "Unknown date",
            "handed_off_to_sync_folder",
            "127.0.0.1",
            "eave report-problem",
            "eave uninstall",
            "System.Speech",
            "sherpa-onnx",
            "connect_ex",
            "getaddrinfo",
            "completed_stages",
            "RUNBOOK.md",
        ):
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, playbook)

    def test_no_private_leaks_in_public_docs(self) -> None:
        leak_patterns = [
            re.compile(r"C:\\Users\\", re.IGNORECASE),
            re.compile(r"C:/Users/", re.IGNORECASE),
            re.compile(r"(?<![A-Za-z0-9_])/Users/[A-Za-z0-9._-]+"),
            re.compile(r"(?<![A-Za-z0-9_])/home/[A-Za-z0-9._-]+"),
            re.compile(r"\beave-bo\b", re.IGNORECASE),
            re.compile(r"\b(?:ghp|gho|github_pat|hf)_[A-Za-z0-9_]{12,}\b"),
            re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,})\b"),
        ]
        for doc in PUBLIC_DOCS:
            text = _read_text(doc)
            for pattern in leak_patterns:
                with self.subTest(doc=doc.name, pattern=pattern.pattern):
                    self.assertIsNone(
                        pattern.search(text),
                        f"Potential private leak matching '{pattern.pattern}' in {doc.name}",
                    )

    def test_no_trailing_whitespace(self) -> None:
        files_to_check = [*ALL_DOCS, Path(__file__).resolve()]
        for path in files_to_check:
            lines = _read_text(path).splitlines()
            offenders = [
                idx for idx, line in enumerate(lines, start=1) if line != line.rstrip(" \t")
            ]
            with self.subTest(path=path.relative_to(REPO_ROOT).as_posix()):
                self.assertEqual(
                    offenders,
                    [],
                    f"Trailing whitespace in {path.name} on lines: {offenders}",
                )


if __name__ == "__main__":
    unittest.main()
