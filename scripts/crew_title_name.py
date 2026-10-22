"""docs-kit: whether this repo should be asked for a short session-title name.

WHY THIS EXISTS: every crew session title starts with the repo's name, and the
session list cuts long titles at the END, which is where the state word sits.
Measured 2026-10-06 (FEEDBACK-011, issue #7): on 44 executor titles the median
was 57 characters, and in long-wave-finder `long-wave-finder · ` alone was 19 of
them. `crew.title_name` replaces the folder name in titles (never in paths or
sidebar groups). crew-init asks for it in its interview and crew-update offers it
once; both read this report so the threshold and the proposal live in one place.

THE RULE, repeated in scripts/crew (which is stamped into repos and cannot import
this file) and held equal to it by crew_test.sh:
  a valid value is 1-10 characters, one line, no '·', no outer spaces;
  OR exactly the folder name, which is how a repo answers "keep the long name"
  so that crew-update stops offering. Anything else, scripts/crew ignores with a
  [name:title_name] note on stderr.
Only a folder name longer than 10 characters is worth asking about.

Usage:
  crew_title_name.py [REPO]                report; writes nothing
  crew_title_name.py --set <value> [REPO]  write crew.title_name, after the rule
Output:
  TITLE set <value>              the key is there and scripts/crew uses it
  TITLE bad <json>               the key is there and scripts/crew ignores it
  TITLE ask <folder> <proposal>  no key, and the folder is longer than 10
  TITLE short <folder>           no key, and the folder is short enough already
  [title:set] <value>            --set wrote it
  TITLE refused <why>            --set did not write
Exit 0; 1 when --set refused or could not write; 2 on usage.
"""
import json
import os
import re
import subprocess
import sys

LIMIT = 10


def folder(repo):
    """The main tree's folder name: what scripts/crew calls REPO."""
    try:
        out = subprocess.run(["git", "-C", repo, "worktree", "list", "--porcelain"],
                             capture_output=True, text=True, timeout=20).stdout
        for line in out.splitlines():
            if line.startswith("worktree "):
                return os.path.basename(line[len("worktree "):].rstrip("/"))
    except Exception:
        pass
    return os.path.basename(os.path.abspath(repo))


def valid(value, name):
    if not isinstance(value, str):
        return False
    if value == name:
        return True
    return (0 < len(value) <= LIMIT and value == value.strip()
            and "\n" not in value and "·" not in value)


def proposal(name):
    """Initials of the folder's words in capitals (long-wave-finder → LWF); a
    one-word name keeps its first ten characters, which still reads as a word."""
    words = [w for w in re.split(r"[^0-9A-Za-z]+", name) if w]
    if len(words) >= 2:
        return "".join(w[0] for w in words).upper()[:LIMIT]
    return (words[0] if words else name)[:LIMIT]


def main(argv):
    value = None
    rest = list(argv)
    if "--set" in rest:
        i = rest.index("--set")
        if i + 1 >= len(rest):
            print("usage: crew_title_name.py [--set <value>] [REPO]")
            return 2
        value = rest[i + 1]
        del rest[i:i + 2]
    if len(rest) > 1 or any(a.startswith("-") for a in rest):
        print("usage: crew_title_name.py [--set <value>] [REPO]")
        return 2
    repo = rest[0] if rest else "."
    path = os.path.join(repo, ".docs-kit.json")
    name = folder(repo)
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        data = json.loads(text)
    except Exception:
        text, data = "", {}
    crew = data.get("crew") if isinstance(data, dict) else None

    if value is None:
        if isinstance(crew, dict) and "title_name" in crew:
            v = crew["title_name"]
            if valid(v, name):
                print("TITLE set %s" % v)
            else:
                print("TITLE bad %s" % json.dumps(v, ensure_ascii=False))
        elif len(name) > LIMIT:
            print("TITLE ask %s %s" % (name, proposal(name)))
        else:
            print("TITLE short %s" % name)
        return 0

    if not isinstance(crew, dict):
        print("TITLE refused: no crew key in %s — crew-init writes it first" % path)
        return 1
    if not valid(value, name):
        print("TITLE refused: %s is not 1-%d characters on one line without '·' "
              "or outer spaces, nor the folder name" % (json.dumps(value, ensure_ascii=False), LIMIT))
        return 1
    canonical = json.dumps(data, indent=2, ensure_ascii=False) + "\n" == text
    crew["title_name"] = value
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    except Exception as e:
        print("TITLE refused: write failed: %s" % e)
        return 1
    print("[title:set] %s" % value)
    if not canonical:
        print("note: the file was not in 2-space JSON form, so other lines "
              "were re-indented too — read git diff before committing")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
