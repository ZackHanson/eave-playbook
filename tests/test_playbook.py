"""Standard-library integrity tests for the eave-playbook repository."""

from __future__ import annotations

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

PLAYBOOK_RAW_URL = (
    "https://raw.githubusercontent.com/ZackHanson/eave-playbook/main/AGENT-PLAYBOOK.md"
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
    def test_required_files_exist_and_no_split_field_guide(self) -> None:
        for path in ALL_DOCS:
            with self.subTest(path=path.relative_to(REPO_ROOT).as_posix()):
                self.assertTrue(path.is_file(), f"Missing required file: {path}")
        self.assertFalse(
            (REPO_ROOT / "FIELD-GUIDE.md").exists(),
            "Playbook should stay a single self-contained AGENT-PLAYBOOK.md without FIELD-GUIDE.md",
        )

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
        self.assertIn(PLAYBOOK_RAW_URL, readme)
        self.assertNotIn("FIELD-GUIDE.md", readme)
        self.assertNotIn("everyday ai", readme.lower())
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
            "choice cards",
            "plain-language summary",
            "RUNBOOK.md",
            "never silently switch modes",
            "safe to unplug",
            "plain local folder",
            "Recognize familiar voices (default: Yes)",
            "Real-world gotchas (when relevant)",
            "Send playbook issues back to the repo",
            "GitHub CLI",
            "https://github.com/ZackHanson/eave-playbook/issues/new",
        ):
            with self.subTest(required=required):
                self.assertIn(required, playbook)

        self.assertNotIn("everyday ai", playbook.lower())

        for removed_ceremony in (
            "FIELD-GUIDE.md",
            "Non-negotiable guardrails",
            "Basic safety defaults",
            "OS credential store",
            "zero outbound network calls",
            "setup receipt",
            "activation manifest",
            "setup-state.json",
            "owner_local",
            "tabletop",
            "**Done when:**",
            "unreviewed",
            "under 120 words",
            "cloud-synced",
            "OneDrive",
            "iCloud",
        ):
            with self.subTest(removed_ceremony=removed_ceremony):
                self.assertNotIn(removed_ceremony, playbook)

    def test_playbook_keeps_key_real_world_gotchas(self) -> None:
        playbook = _read_text(PLAYBOOK_PATH)
        for anchor in (
            "32-bit float WAVs",
            "TX1",
            "volume serial/UUID",
            "silent/noise",
            "Capture dates",
            "Speaker 1",
        ):
            with self.subTest(gotcha=anchor):
                self.assertIn(anchor, playbook)

    def test_issue_template_matches_playbook_issue_fields(self) -> None:
        template = _read_text(ISSUE_TEMPLATE_PATH)
        playbook = _read_text(PLAYBOOK_PATH)

        template_fields = re.findall(r"^\*\*([^*\n]+?):\*\*", template, flags=re.MULTILINE)
        self.assertTrue(template_fields, "Expected bold field labels in problem_report.md")

        section_match = re.search(
            r"^## Send playbook issues back to the repo\n(.*?)(?:^## |\Z)",
            playbook,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(section_match, "Expected 'Send playbook issues back to the repo' section")
        playbook_fields = re.findall(
            r"^\s*-\s+\*\*([^*\n]+?):\*\*",
            section_match.group(1),
            flags=re.MULTILINE,
        )
        self.assertEqual(
            playbook_fields,
            template_fields,
            "Issue fields in AGENT-PLAYBOOK.md must match .github/ISSUE_TEMPLATE/problem_report.md",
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
