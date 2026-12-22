"""python3 tools/test_check_docs.py"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True               # leaves no __pycache__ in the repository
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs  # noqa: E402

GITHUB = "https://github.com/DeteCam"


class CheckDocs(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, path, text=""):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def check(self, text, folder="docs"):
        self.write(f"{folder}/README.md", text)
        errors, warnings, _, skipped = check_docs.check(check_docs.Repository(self.root / folder))
        return [line for _, line, _ in errors], [line for _, line, _ in warnings], dict(skipped)

    def test_anchors_are_those_of_github(self):
        text = "# 1. 무엇을 · 왜\n## `head_link.py` 쓰기\n## [배선표](a.md)의 **핀**\n## 끝\n## 끝\n```\n# no heading\n```\n"
        self.assertEqual(check_docs.anchors(text), {"1-무엇을--왜", "head_linkpy-쓰기", "배선표의-핀", "끝", "끝-1"})

    def test_links_inside_the_repository(self):
        self.write("docs/design/결정 하나.md", "# 이유\n")
        self.write("docs/images/a_(1).png")
        good = ("[a](design/결정%20하나.md#이유) [b](<design/결정 하나.md>) ![c](images/a_(1).png \"title\") [d](design/)\n"
                "[e](#제목) [f](/images) [g](https://example.com/x) [h](mailto:a@example.com) [i][ref]\n\n"
                "[ref]: design/\n<img src=\"images/a_(1).png\">\n\n# 제목\n"
                "`[no](link)` <!-- [no](link) -->\n```\n[no](link)\n```\n"
                f"[own]({GITHUB}/docs/blob/main/design/) [old]({GITHUB}/docs/blob/e8bee7b/gone.md)\n")
        self.assertEqual(self.check(good), ([], [], {}))
        bad = (f"[a](gone.md)\n![b](images/gone.png)\n[c](#없음)\n[d](design/결정%20하나.md#없음)\n[e](../ai/README.md)\n"
               f"<img src=\"gone.png\">\n[g]({GITHUB}/docs/blob/main/gone.md)\n[h]: gone.md\n")
        self.assertEqual(self.check(bad)[0], [1, 2, 3, 4, 5, 6, 7, 8])

    def test_links_to_another_repository_only_warn(self):
        self.write("receiver_rd/hardware/배선표.md", "# 핀\n")
        text = (f"[a]({GITHUB}/receiver/blob/main/hardware/배선표.md#핀)\n[b]({GITHUB}/receiver/tree/main/hardware)\n"
                f"[c]({GITHUB}/receiver/blob/main/gone.md)\n[d]({GITHUB}/receiver/blob/main/hardware/배선표.md#없음)\n"
                f"[e]({GITHUB}/papers/blob/main/README.md)\n")
        self.write("docs_rd/README.md", text)
        errors, warnings, _, skipped = check_docs.check(check_docs.Repository(self.root / "docs_rd", "docs"))
        self.assertEqual((errors, [line for _, line, _ in warnings], skipped), ([], [3, 4], {"papers": 1}))

    def test_text_that_must_not_be_published(self):
        text = ("cd /home/somebody/work\nhttps://example.com/home/somebody/a.pdf\n/home/pi/capture\nC:\\Users\\somebody\n"
                "CLAUDE.md\nCo-authored-by: Copilot\n")
        self.assertEqual(self.check(text)[0], [1, 4, 6])

    def test_exit_code_and_marks_for_github(self):
        self.write("docs/README.md", "[a](gone.md)\n")
        shown = io.StringIO()
        with mock.patch.dict(os.environ, GITHUB_ACTIONS="true"), contextlib.redirect_stdout(shown):
            self.assertEqual(check_docs.main([str(self.root / "docs")]), 1)
        self.assertIn("::error file=README.md,line=1::", shown.getvalue())
        self.write("docs/README.md", "# 제목\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_docs.main([str(self.root / "docs")]), 0)


if __name__ == "__main__":
    unittest.main()
