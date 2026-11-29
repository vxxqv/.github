"""Verify the Markdown that public repositories inherit from this account."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]
POLICIES = ("CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "SECURITY.md", "SUPPORT.md")
TEMPLATES = ROOT / ".github" / "ISSUE_TEMPLATE"


class CommunityDefaultsTests(unittest.TestCase):
    def test_inherited_policies_and_pull_request_template_have_content(self):
        for relative in (*POLICIES, ".github/PULL_REQUEST_TEMPLATE.md"):
            with self.subTest(file=relative):
                content = (ROOT / relative).read_text(encoding="utf-8")
                self.assertRegex(content, r"(?m)^#{1,6} \S+")
                self.assertGreater(len(content.splitlines()), 2)

    def test_issue_templates_have_distinct_names_and_nonempty_bodies(self):
        templates = sorted(TEMPLATES.glob("*.md"))
        self.assertTrue(templates, "No Markdown issue templates found")
        names = set()
        for template in templates:
            with self.subTest(file=template.name):
                lines = template.read_text(encoding="utf-8").splitlines()
                self.assertTrue(lines and lines[0] == "---", "Missing YAML front matter")
                self.assertIn("---", lines[1:], "Unterminated YAML front matter")
                end = lines.index("---", 1)
                fields = yaml.safe_load("\n".join(lines[1:end]))
                self.assertIsInstance(fields, dict)
                for key in ("name", "about"):
                    self.assertIsInstance(fields.get(key), str, key)
                    self.assertTrue(fields[key].strip(), key)
                name = fields["name"].strip().casefold()
                self.assertNotIn(name, names, "Duplicate issue template name")
                names.add(name)
                self.assertTrue(any(line.strip() for line in lines[end + 1:]), "Missing issue body")

    def test_local_markdown_links_resolve(self):
        documents = (*ROOT.glob("*.md"), *(ROOT / ".github").rglob("*.md"))
        for path in documents:
            text = path.read_text(encoding="utf-8")
            for destination in re.findall(r"\[[^\]\n]+\]\(([^\s)]+)\)", text):
                url = urlsplit(destination)
                if url.scheme or url.netloc or not url.path:
                    continue
                local = path.parent / unquote(url.path)
                with self.subTest(file=path.relative_to(ROOT), link=destination):
                    self.assertTrue(local.exists(), "Relative link target is missing")
