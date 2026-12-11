"""Check that the capstone's submission artifacts are committed and linked."""

import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REQUIRED_FILES = (
    "README.md",
    "app.py",
    "ai_evidence.py",
    "risk_sources.py",
    "capstone_model.py",
    "dcf.py",
    "exposure_baseline.py",
    "market_data.py",
    "optimizer.py",
    "portfolio_studio.py",
    "proforma.py",
    "workbench.py",
    "requirements.txt",
    ".gitignore",
    ".env.example",
    "docs/decision-memo.md",
    "docs/validation-and-ai-use.md",
    "docs/launch-post.md",
    "docs/transcript-video-1.txt",
    "docs/transcript-video-2.txt",
    "docs/transcript-video-3.txt",
    "submission-manifest.md",
)
EVIDENCE_FOLDERS = ("data", "output", "tests")
LOCAL_CREDENTIAL_FILES = (".env", ".env.local", ".streamlit/secrets.toml")
FINAL_LINKS = ("https://github.com/", "https://www.youtube.com/", "https://youtu.be/")
PLACEHOLDERS = re.compile(
    r"publication pending|access check pending|youtube url pending|staged locally|local submission package",
    re.IGNORECASE,
)


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )


def check_credential_files(tracked):
    problems = [
        f".gitignore does not exclude: {name}"
        for name in LOCAL_CREDENTIAL_FILES
        if git("check-ignore", "--no-index", "-q", "--", name).returncode != 0
    ]
    for name in sorted(tracked):
        path = Path(name)
        if (
            path.name == ".env"
            or (path.name.startswith(".env.") and path.name != ".env.example")
            or path.parts[-2:] == (".streamlit", "secrets.toml")
        ):
            problems.append(f"Local credential file tracked by Git: {name}")
    return problems


def main():
    problems = []
    required = [ROOT / name for name in REQUIRED_FILES]
    for folder in EVIDENCE_FOLDERS:
        files = [
            path for path in (ROOT / folder).rglob("*")
            if path.is_file() and not any(
                part.startswith(".") or part == "__pycache__"
                for part in path.relative_to(ROOT).parts
            )
        ]
        if files:
            required.extend(files)
        else:
            problems.append(f"Missing evidence in {folder}/")

    paths = []
    for path in required:
        name = path.relative_to(ROOT).as_posix()
        if not path.is_file() or path.stat().st_size == 0:
            problems.append(f"Missing or empty: {name}")
        else:
            paths.append(name)

    tracked = set(git("ls-files", "--", ".").stdout.splitlines())
    problems.extend(check_credential_files(tracked))
    changed = set(git("diff", "HEAD", "--name-only", "--relative", "--", ".").stdout.splitlines())
    present = set(paths)
    problems.extend(f"Uncommitted: {name}" for name in sorted((present - tracked) | (present & changed)))

    manifest = ROOT / "submission-manifest.md"
    if manifest.is_file():
        content = manifest.read_text(encoding="utf-8")
        if PLACEHOLDERS.search(content):
            problems.append("The manifest contains submission placeholders.")
        links = re.findall(r"\]\(<?([^\s)>]+)>?\)", content)
        if not links or any(not link.startswith(FINAL_LINKS) for link in links):
            problems.append("Use GitHub or YouTube URLs for manifest links.")
        videos = {link for link in links if link.startswith(FINAL_LINKS[1:])}
        if len(videos) != 3:
            problems.append("The manifest must link to three distinct YouTube videos.")
        if not any(link.startswith(FINAL_LINKS[0]) for link in links):
            problems.append("The manifest must link to the GitHub repository.")

    if problems:
        print("Submission checks incomplete")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("Committed files and manifest link format passed. Complete the external checks in docs/submission-checklist.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
