"""Checks the Markdown files of one DeteCam repository.

    python3 check_docs.py FOLDER [--repo NAME=FOLDER ...]

FOLDER is a checkout of the repository. Links to other DeteCam repositories are looked up in checkouts beside it
(docs -> receiver, docs_rd -> receiver_rd) or in the folders given with --repo. Links to a repository that is not
there are counted, not judged: papers is private, so most readers cannot check it.

Errors (exit code 1): broken links inside the repository, paths of somebody's own computer, traces of AI tools.
Warnings: broken links into another repository. Pull requests of two repositories cannot be merged at the same moment.

Only the Markdown files have to be on disk. Which other files exist is asked from git, so a sparse checkout is enough.
"""
import argparse
import html
import os
import posixpath
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

OWNER = "DeteCam"
ON_GITHUB = re.compile(rf"https?://github\.com/{OWNER}/([\w.-]+)/(?:blob|tree|raw)/main"
                       r"(?:/([^#?]*))?(?:\?[^#]*)?(?:#(.*))?$", re.I)
RAW = re.compile(rf"https?://raw\.githubusercontent\.com/{OWNER}/([\w.-]+)/main/([^#?]*)()", re.I)

FENCE = re.compile(r"[\s>]*(?:[-*+]\s+|\d+[.)]\s+)*(`{3,}|~{3,})(.*)")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
COMMENT = re.compile(r"<!--.*?-->", re.S)
DESTINATION = r"(<[^<>\n]*>|[^\s()<>]*(?:\([^\s()]*\)[^\s()<>]*)*)"
INLINE_LINK = re.compile(r"\]\(\s*" + DESTINATION + r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)""")
REFERENCE = re.compile(r"^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(<[^<>\n]*>|\S+)", re.M)
HTML_TAG = re.compile(r"<(?:a|img|source|video)\b[^>]*>", re.S | re.I)
HTML_LINK = re.compile(r"""\b(?:href|src|poster)\s*=\s*["']([^"']+)["']""", re.I)
BARE_URL = re.compile(rf"(?<![(\"'=])https?://github\.com/{OWNER}/[^\s<>()\[\]\"'|`]+", re.I)
LINE_NUMBER = re.compile(r"L\d+(C\d+)?(-L?\d+(C\d+)?)?$")

HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$|^ {0,3}(\S.*)\n {0,3}(?:=+|-+)[ \t]*$"
                     r"|<h[1-6]\b[^>]*>(.*?)</h[1-6]>", re.M)
HTML_ANCHOR = re.compile(r"""<[a-z][^>]*?\b(?:id|name)\s*=\s*["']([^"']+)["']""", re.I)

# In a URL the folder "home" follows a host name, so the character before it decides.
LOCAL_PATH = re.compile(r"(?<![\w/.:%~-])(?:/home/(?!pi/)[\w.-]+|/Users/[\w.-]+|/mnt/[a-z]/Users)/"
                        r"|\b[A-Z]:\\+Users\\+", re.I)
AI_TOOLS = "claude|anthropic|chatgpt|openai|copilot|codex|gemini|cursor"
AI_TRACES = [
    re.compile(rf"co-authored-by:.*(?:{AI_TOOLS})", re.I),
    re.compile(rf"generated (?:with|by|using)\b.*(?:{AI_TOOLS})", re.I),
    re.compile(r"claude\.ai/|chatgpt\.com/|chat\.openai\.com/|@anthropic\.com|claude-session:", re.I),
    re.compile(r"(?<![\w-])(?:Claude|ChatGPT|Copilot|Codex|Gemini)(?![\w.-]*\.md)"),     # not the file name CLAUDE.md
]


# ---------------------------------------------------------------- the text of one file

def blank(match):
    return re.sub(r"[^\n]", " ", match[0])


def without_fences(text):
    """The text with fenced code blocks emptied. Line numbers stay the same."""
    lines, fence = [], None
    for line in text.split("\n"):
        found = FENCE.match(line)
        if fence:
            closed = found and found[1].startswith(fence) and not found[2].strip()
            fence = None if closed else fence
            lines.append("")
        elif found and not (found[1][0] == "`" and "`" in found[2]):
            fence = found[1]
            lines.append("")
        else:
            lines.append(line)
    return "\n".join(lines)


def slug(heading):
    """The anchor that GitHub gives a heading: rendered text, lower case, no punctuation, "-" for a space."""
    code = []

    def keep(match):
        code.append(match[2])
        return f"\0{len(code) - 1}\0"

    text = CODE_SPAN.sub(keep, heading)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\](?:\([^)]*\)|\[[^\]]*\])", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<!\w)_+(?=\S)|(?<=\S)_+(?!\w)", "", text)          # _emphasis_, but not snake_case
    text = html.unescape(re.sub("\0(\\d+)\0", lambda m: code[int(m[1])], text)).strip().lower()
    kept = (c for c in text if c in " -" or unicodedata.category(c)[0] in "LMN" or unicodedata.category(c) == "Pc")
    return "".join(kept).replace(" ", "-")


def anchors(text):
    text = without_fences(COMMENT.sub(blank, text))
    seen, result = Counter(), set(HTML_ANCHOR.findall(text))
    for match in HEADING.finditer(text):
        name = slug(next((group for group in match.groups() if group), ""))
        result.add(f"{name}-{seen[name]}" if seen[name] else name)
        seen[name] += 1
    return {anchor.lower() for anchor in result}


def links(text):
    """(line, destination) of every link and picture that GitHub would show."""
    text = CODE_SPAN.sub(blank, COMMENT.sub(blank, without_fences(text)))
    found = [(m.start(1), m[1]) for pattern in (INLINE_LINK, REFERENCE) for m in pattern.finditer(text)]
    for tag in HTML_TAG.finditer(text):
        found += [(tag.start() + m.start(1), m[1]) for m in HTML_LINK.finditer(tag[0])]
    known = {start for start, _ in found}
    found += [(m.start(), m[0].rstrip(".,:;!?*_~")) for m in BARE_URL.finditer(text)
              if m.start() not in known and m.start() - 1 not in known]
    for start, destination in sorted(found):
        destination = html.unescape(destination.strip("<>").strip())
        yield text.count("\n", 0, start) + 1, re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", destination)


# ---------------------------------------------------------------- repositories

def git(folder, *arguments):
    """Output of a git command, or None if this is no git checkout."""
    if not (Path(folder) / ".git").exists():
        return None
    done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True)
    return done.stdout.decode("utf-8", "surrogateescape") if done.returncode == 0 else None


class Repository:
    def __init__(self, folder, name=None):
        self.folder = Path(folder).resolve()
        origin = (git(self.folder, "remote", "get-url", "origin") or "").strip()
        self.name = (name or re.sub(r"\.git$", "", origin.rstrip("/")).rpartition("/")[2] or self.folder.name).lower()
        self.files = self._list_files()
        self.folders = {""}
        for file in self.files:
            while file := posixpath.dirname(file):
                self.folders.add(file)
        self._anchors = {}

    def _list_files(self):
        listed = git(self.folder, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        if listed is not None:
            deleted = git(self.folder, "ls-files", "-z", "--deleted") or ""
            return set(listed.split("\0")) - set(deleted.split("\0")) - {""}
        files = set()
        for folder, inner, names in os.walk(self.folder):
            inner[:] = [name for name in inner if name not in (".git", "node_modules")]
            files.update((Path(folder) / name).relative_to(self.folder).as_posix() for name in names)
        return files

    def markdown(self):
        return sorted(file for file in self.files if file.lower().endswith(".md") and (self.folder / file).is_file())

    def read(self, file):
        return (self.folder / file).read_text(encoding="utf-8", errors="replace")

    def problem(self, path, fragment):
        """What is wrong with a link to this place, or None."""
        path = posixpath.normpath(path).strip("/") if path.strip("/") else ""
        path = "" if path == "." else path
        if path == ".." or path.startswith("../"):
            return "저장소 밖을 가리키는 링크"
        if path not in self.files and path not in self.folders:
            return "없는 파일로 가는 링크"
        fragment = unquote(fragment or "").removeprefix("user-content-").lower()
        page = path if path in self.files else posixpath.join(path, "README.md")
        if not fragment or not page.lower().endswith(".md") or LINE_NUMBER.match(fragment.upper()):
            return None
        if page not in self._anchors:
            on_disk = page in self.files and (self.folder / page).is_file()
            self._anchors[page] = anchors(self.read(page)) if on_disk else None
        known = self._anchors[page]
        return "없는 절로 가는 링크" if known is not None and fragment not in known else None


def beside(repository, name):
    """The checkout of another repository next to this one, or None."""
    own = repository.folder
    for candidate in (own.name.lower().replace(repository.name, name, 1), name):
        folder = own.parent / candidate
        if folder != own and folder.is_dir() and any(folder.iterdir()):
            return Repository(folder, name)
    return None


# ---------------------------------------------------------------- the check

def check(repository, others=None):
    """Returns (errors, warnings, checked, skipped). The first two hold (file, line, message)."""
    others = dict(others or {})
    errors, warnings, checked, skipped = [], [], 0, Counter()
    for file in repository.markdown():
        text = repository.read(file)
        for number, line in enumerate(text.split("\n"), 1):
            if LOCAL_PATH.search(line):
                errors.append((file, number, "내 컴퓨터의 경로가 들어 있음"))
            if any(trace.search(line) for trace in AI_TRACES):
                errors.append((file, number, "AI 도구의 이름이나 흔적이 들어 있음"))
        for number, destination in links(text):
            target, elsewhere = repository, ON_GITHUB.match(destination) or RAW.match(destination)
            if elsewhere:
                name, path, fragment = elsewhere[1].lower(), unquote(elsewhere[2] or ""), elsewhere[3]
                if name != repository.name:
                    if name not in others:
                        others[name] = beside(repository, name)
                    target = others[name]
                    if target is None:
                        skipped[name] += 1
                        continue
            elif re.match(r"[a-z][a-z0-9+.-]*:|//", destination, re.I):
                continue                                                 # some other place on the internet
            else:
                path, _, fragment = destination.partition("#")
                path = unquote(path.partition("?")[0])
                if not path:
                    path = file
                elif not path.startswith("/"):
                    path = posixpath.join(posixpath.dirname(file), path)
            checked += 1
            problem = target.problem(path, fragment)
            if problem and target is repository:
                errors.append((file, number, f"{problem}: {destination}"))
            elif problem:
                warnings.append((file, number, f"{target.name} 저장소에 {problem}: {destination}"))
    return errors, warnings, checked, skipped


def show(level, file, line, message):
    print(f"{'오류' if level == 'error' else '경고'} {file}:{line}: {message}")
    if os.environ.get("GITHUB_ACTIONS") == "true":                       # marks the line in the pull request
        def escape(text, more=""):
            return "".join(f"%{ord(c):02X}" if c in "%\r\n" + more else c for c in text)
        print(f"::{level} file={escape(file, ':,')},line={line}::{escape(message)}")


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Checks the Markdown files of one DeteCam repository.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--repo", action="append", default=[], metavar="NAME=FOLDER",
                        help="checkout of another repository that is not beside this one")
    options = parser.parse_args(arguments)
    others = {}
    for given in options.repo:
        name, _, folder = given.partition("=")
        if not Path(folder).is_dir():
            parser.error(f"no such folder: {given}")
        others[name.lower()] = Repository(folder, name)
    if not options.folder.is_dir():
        parser.error(f"no such folder: {options.folder}")
    repository = Repository(options.folder)
    pages = repository.markdown()
    if not pages:
        parser.error(f"no Markdown files in {options.folder}")           # a wrong folder must not pass
    errors, warnings, checked, skipped = check(repository, others)
    for level, found in (("warning", warnings), ("error", errors)):
        for entry in found:
            show(level, *entry)
    unseen = ", ".join(f"{name} {count}개" for name, count in sorted(skipped.items()))
    print(f"{repository.name}: 문서 {len(pages)}개, 링크 {checked}개 확인. 오류 {len(errors)}건, 경고 {len(warnings)}건."
          + (f" 받아 두지 않아 건너뛴 링크: {unseen}." if unseen else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
