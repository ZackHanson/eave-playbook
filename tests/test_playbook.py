"""Standard-library integrity tests for the eave-playbook repository."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"
PLAYBOOK_PATH = REPO_ROOT / "AGENT-PLAYBOOK.md"
FIELD_GUIDE_PATH = REPO_ROOT / "FIELD-GUIDE.md"
ISSUE_TEMPLATE_PATH = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "problem_report.md"

PUBLIC_DOCS = [
    README_PATH,
    PLAYBOOK_PATH,
    FIELD_GUIDE_PATH,
    ISSUE_TEMPLATE_PATH,
]

ALL_DOCS = [
    *PUBLIC_DOCS,
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "AgentHandbook.md",
]

PLAYBOOK_RAW_URL = (
    "https://raw.githubusercontent.com/ZackHanson/eave-playbook/main/AGENT-PLAYBOOK.md"
)
FIELD_GUIDE_RAW_URL = (
    "https://raw.githubusercontent.com/ZackHanson/eave-playbook/main/FIELD-GUIDE.md"
)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def _github_slug(heading: str) -> str:
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug)
    return slug


def _heading_slugs(markdown: str) -> set[str]:
    prose = _strip_code_blocks(markdown)
    return {
        _github_slug(m.group(1))
        for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", prose, flags=re.MULTILINE)
    }


class PlaybookIntegrityTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        for path in ALL_DOCS:
            with self.subTest(path=path.relative_to(REPO_ROOT).as_posix()):
                self.assertTrue(path.is_file(), f"Missing required file: {path}")

    def test_local_markdown_links_and_anchors_resolve(self) -> None:
        link_pattern = re.compile(r"!?\[[^\]]+\]\(([^)]+)\)")
        slug_cache: dict[Path, set[str]] = {}
        for doc in ALL_DOCS:
            content = _strip_code_blocks(_read_text(doc))
            for match in link_pattern.finditer(content):
                raw_target = match.group(1).strip()
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                path_part, _, anchor = raw_target.partition("#")
                resolved = doc.resolve() if not path_part else (doc.parent / path_part).resolve()
                with self.subTest(doc=doc.name, target=raw_target):
                    self.assertTrue(
                        resolved.exists(),
                        f"Broken local link '{raw_target}' in {doc.name}",
                    )
                    if anchor and resolved.suffix.lower() == ".md":
                        if resolved not in slug_cache:
                            slug_cache[resolved] = _heading_slugs(_read_text(resolved))
                        self.assertIn(
                            anchor,
                            slug_cache[resolved],
                            f"Broken anchor '#{anchor}' targeting {resolved.name} from {doc.name}",
                        )

    def test_readme_links_and_has_no_em_or_en_dashes(self) -> None:
        readme = _read_text(README_PATH)
        self.assertIn("(AGENT-PLAYBOOK.md)", readme)
        self.assertIn("(FIELD-GUIDE.md)", readme)
        self.assertIn(PLAYBOOK_RAW_URL, readme)
        self.assertNotIn("\u2014", readme, "README.md must not contain em dashes")
        self.assertNotIn("\u2013", readme, "README.md must not contain en dashes")

    def test_playbook_version_lean_size_and_core_pillars(self) -> None:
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
            14 * 1024,
            f"AGENT-PLAYBOOK.md should stay lean (<= 14 KiB) to avoid bloat/truncation (got {lf_bytes} bytes)",
        )

        for required in (
            "(FIELD-GUIDE.md)",
            FIELD_GUIDE_RAW_URL,
            "choice cards",
            "under 120 words",
            "everyday AI",
            "RUNBOOK.md",
            "Basic safety defaults",
            "Send playbook issues back to the repo",
            "gh issue create",
            "https://github.com/ZackHanson/eave-playbook/issues/new",
        ):
            with self.subTest(required=required):
                self.assertIn(required, playbook)

        for removed_ceremony in (
            "Non-negotiable guardrails",
            "OS credential store",
            "zero outbound network calls",
            "setup receipt",
            "activation manifest",
            "setup-state.json",
            "owner_local",
            "tabletop",
            "**Done when:**",
        ):
            with self.subTest(removed_ceremony=removed_ceremony):
                self.assertNotIn(removed_ceremony, playbook)

    def test_field_guide_structure_and_size(self) -> None:
        guide = _read_text(FIELD_GUIDE_PATH)
        lf_bytes = len(guide.replace("\r\n", "\n").encode("utf-8"))
        self.assertLessEqual(
            lf_bytes,
            22 * 1024,
            f"FIELD-GUIDE.md should stay concise (<= 22 KiB, got {lf_bytes} bytes)",
        )

        prose = _strip_code_blocks(guide)
        section_matches = list(re.finditer(r"^##\s+(\d+)\.\s+.+$", prose, flags=re.MULTILINE))
        self.assertGreaterEqual(len(section_matches), 5, "Expected numbered sections in FIELD-GUIDE.md")
        numbers = [int(m.group(1)) for m in section_matches]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

        for anchor in (
            "32-bit float",
            "TX1",
            "safe to eject",
            "sherpa-onnx",
            "status: unreviewed",
            "Unknown date",
            "handed_off_to_sync_folder",
            "Connection.backup",
        ):
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, guide)

        for removed_hardening in (
            "127.0.0.1:9",
            "CSRF",
            "0700",
        ):
            with self.subTest(removed_hardening=removed_hardening):
                self.assertNotIn(removed_hardening, guide)

    def test_canonical_yaml_and_index_jsonl_examples_match(self) -> None:
        guide = _read_text(FIELD_GUIDE_PATH)
        md_blocks = re.findall(r"```markdown\s*\n(.*?)```", guide, flags=re.DOTALL)
        self.assertEqual(len(md_blocks), 1, "Expected one canonical Markdown transcript example in FIELD-GUIDE.md")
        transcript = md_blocks[0]

        fm_match = re.match(r"^---\n(.*?)\n---\n", transcript, flags=re.DOTALL)
        self.assertIsNotNone(fm_match, "Canonical transcript example must start with YAML frontmatter")
        frontmatter = fm_match.group(1)

        for required_key in (
            "recording_id:",
            "status: unreviewed",
            "captured_at_local:",
            "date_source:",
            "duration_seconds:",
            "speakers:",
        ):
            with self.subTest(frontmatter_key=required_key):
                self.assertIn(required_key, frontmatter)

        json_blocks = re.findall(r"```json\s*\n(.*?)```", guide, flags=re.DOTALL)
        self.assertEqual(len(json_blocks), 1, "Expected one index.jsonl example block in FIELD-GUIDE.md")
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

    def test_issue_template_matches_field_guide_problem_report_fields(self) -> None:
        template = _read_text(ISSUE_TEMPLATE_PATH)
        guide = _read_text(FIELD_GUIDE_PATH)

        template_fields = re.findall(r"^\*\*([^*\n]+?):\*\*", template, flags=re.MULTILINE)
        self.assertTrue(template_fields, "Expected bold field labels in problem_report.md")

        report_blocks = re.findall(
            r"```text\s*\n(Title:.*?)```",
            guide,
            flags=re.DOTALL,
        )
        self.assertEqual(len(report_blocks), 1, "Expected one problem report template block in FIELD-GUIDE.md")

        guide_fields = [
            m.group(1).strip()
            for m in re.finditer(r"^([A-Za-z][A-Za-z0-9 /()-]+):", report_blocks[0], flags=re.MULTILINE)
            if m.group(1).strip() != "Title"
        ]
        self.assertEqual(
            guide_fields,
            template_fields,
            "Problem report fields in FIELD-GUIDE.md must match .github/ISSUE_TEMPLATE/problem_report.md",
        )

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
