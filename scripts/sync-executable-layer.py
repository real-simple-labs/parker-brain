#!/usr/bin/env python3
"""Re-sync a brand brain's copied executable layer after a parker-system pin bump.

Runs inside a BRAND repo (not the factory), after /update-brain has checked out
the new release tag in the parker-system/ submodule:

    python3 parker-system/scripts/sync-executable-layer.py --from v3 [--dry-run]

It applies /update-brain's "three piles" deterministically, using the submodule's
own git history to answer "did the team touch this file?" — no manifest needed:

  - brand copy matches the OLD tag's version  -> team never touched it: refresh silently
  - brand copy matches the NEW tag's version  -> already current: skip (idempotent)
  - brand copy matches an older release's version, or the factory's own twin
    of the file at any release (shipped_versions) -> team never touched it
    either: refresh, and say it was an older factory copy
  - brand copy matches none of these          -> team-edited: leave it, list it (theirs wins)
  - file is new in this release               -> add it
  - file existed at the old tag but the brand deleted it -> leave it deleted, list it
  - file removed by the factory               -> never delete; list it

The bundle map below (bundle_map) is the one list of method files a brand brain
carries as verbatim copies. scripts/scaffold-brain.py reads it to set up a new
brain, and this script reads it to refresh an existing one, so a file added here
reaches both. prompts/onboarding-runner.md (Phase 0 step 5) describes what the
list ships; change the description when the list changes. Migrations must never
copy or diff paths this map owns — see migrations/README.md. What a new brain
starts with is this map plus SEEDS in scaffold-brain.py; system/brain-scaffold.md
has the rules.

Schedule recipes (schedules/*.md) get one normalization: the `- **Status:**` line
that /setup-routines stamps per-account is ignored when comparing, and the brand's
stamped line is preserved when copying, so an armed schedule doesn't read as edited.

AGENTS.md gets another: Parker Desktop keeps a part of its own in it, between
`<!-- parker-desktop:start v1 ... -->` and `<!-- parker-desktop:end -->`. The part is
left out when comparing and put back when copying, so the team's copy still reads as
untouched and the part is never lost or doubled.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MOUNT = Path("parker-system")
STATUS_LINE = re.compile(r"^- \*\*Status:\*\*", re.MULTILINE)
SKIP_NAMES = {"__pycache__", ".DS_Store"}
# Parker Desktop's own part of AGENTS.md: two whole lines and all between them.
DESKTOP_START = re.compile(rb"<!-- parker-desktop:start v\d+\b[^\r\n]*-->[ \t]*")
DESKTOP_END = re.compile(rb"<!-- parker-desktop:end -->[ \t]*")


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(MOUNT), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def tree(tag: str) -> dict[str, str]:
    """path -> blob hash for every file at the tag."""
    out = git("ls-tree", "-r", tag)
    entries = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        mode, otype, sha = meta.split()
        if otype == "blob":
            entries[path] = sha
    return entries


def blob(tag: str, path: str) -> bytes:
    raw = subprocess.run(
        ["git", "-C", str(MOUNT), "show", f"{tag}:{path}"],
        check=True, capture_output=True,
    ).stdout
    return raw


def hash_file(path: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(MOUNT), "hash-object", "--", str(path.resolve())],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def hash_text(dest: str, text: bytes) -> str:
    """hash_file for text that isn't on disk in this form: the same line-end
    rules apply, since git is told the path it stands for."""
    return subprocess.run(
        ["git", "-C", str(MOUNT), "hash-object", "--stdin", "--path", dest],
        check=True, capture_output=True, input=text,
    ).stdout.decode().strip()


def split_desktop_part(text: bytes) -> tuple[bytes, bytes]:
    """The team's own text, and Parker Desktop's part (b"" when there is none).

    Desktop adds the part with exactly one line end before it and one after it
    (at the top of a long file: two after it), so taking those out gives back the
    text from before, byte for byte. Tags that don't pair up, or more than one
    part, are left as they are: then nobody can say which text is the team's."""
    top = 3 if text.startswith(b"\xef\xbb\xbf") else 0
    starts, ends = [], []
    at = top
    for line in text[top:].splitlines(keepends=True) if text else []:
        bare = line.rstrip(b"\r\n")
        if DESKTOP_START.fullmatch(bare):
            starts.append(at)
        elif DESKTOP_END.fullmatch(bare):
            ends.append(at + len(bare))
        at += len(line)
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        return text, b""
    start, end = starts[0], ends[0]
    part = text[start:end]

    def line_end(at: int) -> int:
        return 2 if text[at:at + 2] == b"\r\n" else 1 if text[at:at + 1] == b"\n" else 0

    rest = end + line_end(end)
    if start == top:
        return text[:top] + text[rest + line_end(rest):], part
    before = text[:start]
    before = before[:-2] if before.endswith(b"\r\n") else before[:-1]
    return before + text[rest:], part


def with_desktop_part(new_text: bytes, part: bytes) -> bytes:
    """A new factory copy with Desktop's part at its end, as Desktop adds it."""
    if not part:
        return new_text
    return new_text + b"\n" + part.replace(b"\r\n", b"\n") + b"\n"


def skippable(path: str) -> bool:
    parts = path.split("/")
    return any(p in SKIP_NAMES for p in parts) or path.endswith(".pyc")


def safe_dest(dest: str) -> bool:
    """A destination this script may touch: a relative path confined to the
    brand repo, no symlinked component anywhere in it, and nothing but a
    regular file (or nothing at all) at the end. Anything else — a symlink,
    a directory where a file should be, a path that escapes the repo — is
    treated as team-owned and left alone."""
    p = Path(dest)
    if p.is_absolute() or ".." in p.parts:
        return False
    cur = Path(".")
    for part in p.parts[:-1]:
        cur = cur / part
        if cur.is_symlink():
            return False
    if p.is_symlink():
        return False
    if p.exists() and not p.is_file():
        return False
    return True


def bundle_map(factory: dict[str, str]) -> dict[str, str]:
    """factory source path -> brand destination path, for one tag's tree.

    Mirrors onboarding-runner Phase 0 step 5: craft skills, review-gate agents, and
    the voice output style from the factory's .claude/, the routine bundle from
    templates/brand-routines/ (claude/ -> .claude/, codex/ -> .codex/,
    schedules/ -> schedules/, AGENTS.md -> AGENTS.md), and the checker and usage
    scripts. The factory's .agents/ entries are skipped: .agents/skills is a
    symlink to .claude/skills (in the factory and in every brand), so the
    synced .claude content is already what Codex reads — there is nothing
    separate to copy, and copying the symlink blob would break it.
    On a skill name collision the routine bundle wins (the `dream` rule).
    """
    routine_prefix = "templates/brand-routines/claude/"
    codex_prefix = "templates/brand-routines/codex/"
    schedule_prefix = "templates/brand-routines/schedules/"
    routine_skills = {
        p[len(routine_prefix) + len("skills/"):].split("/", 1)[0]
        for p in factory
        if p.startswith(routine_prefix + "skills/")
    }
    mapping: dict[str, str] = {}
    for path in factory:
        if skippable(path) or path.startswith(".agents/"):
            continue
        if path.startswith(routine_prefix):
            mapping[path] = ".claude/" + path[len(routine_prefix):]
        elif path.startswith(codex_prefix):
            mapping[path] = ".codex/" + path[len(codex_prefix):]
        elif path == "templates/brand-routines/AGENTS.md":
            mapping[path] = "AGENTS.md"
        elif path.startswith(schedule_prefix):
            mapping[path] = "schedules/" + path[len(schedule_prefix):]
        elif path.startswith(".claude/skills/"):
            name = path[len(".claude/skills/"):].split("/", 1)[0]
            if name not in routine_skills:  # routine bundle wins the name
                mapping[path] = path
        elif path.startswith(".claude/agents/"):
            mapping[path] = path
        elif path.startswith(".claude/output-styles/"):
            mapping[path] = path
        elif path in ("scripts/voice-lint.py", "scripts/grounding-check.py", "scripts/usage-log.py"):
            mapping[path] = path
    return mapping


def source_paths(dest: str) -> list[str]:
    """Every factory path a brand copy at `dest` could have come from.

    bundle_map gives one source per destination, but a brain can hold a copy of
    another one. Before v23 a build copied the files by hand, and it could take
    a routine skill from the factory's own .claude/skills/ even where the
    routine bundle owns the name (a brain built at v22 got the factory's
    setup-routines, last changed in v18). Such a copy is still untouched
    factory text, not a team edit. The same goes for the factory's own
    .codex/ and AGENTS.md, which differ from the brand templates."""
    if dest.startswith(".claude/"):
        return ["templates/brand-routines/claude/" + dest[len(".claude/"):], dest]
    if dest.startswith(".codex/"):
        return ["templates/brand-routines/codex/" + dest[len(".codex/"):], dest]
    if dest == "AGENTS.md":
        return ["templates/brand-routines/AGENTS.md", dest]
    if dest.startswith("schedules/"):
        return ["templates/brand-routines/schedules/" + dest[len("schedules/"):]]
    return [dest]


def releases(up_to: str) -> list[str]:
    """Release tags (v1, v2, ...) in the history of `up_to`."""
    tags = git("tag", "--merged", up_to, "--list", "v*").split()
    return [t for t in tags if re.fullmatch(r"v\d+", t)]


def shipped_versions(dest: str, up_to: str, trees: dict[str, dict[str, str]]) -> set[str]:
    """Blob hashes of every version of `dest`'s possible sources at any release
    up to `up_to`. `trees` caches each tag's tree across calls."""
    found = set()
    for tag in releases(up_to):
        if tag not in trees:
            trees[tag] = tree(tag)
        for src in source_paths(dest):
            sha = trees[tag].get(src)
            if sha:
                found.add(sha)
    return found


def blob_by_sha(sha: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(MOUNT), "cat-file", "blob", sha],
        check=True, capture_output=True,
    ).stdout


def wants_exec(dest: str) -> bool:
    """Copied files that get the executable bit: every Python file and anything
    under scripts/. scaffold-brain.py applies the same rule to new brains."""
    return dest.endswith(".py") or dest.split("/", 1)[0] == "scripts"


def is_schedule(dest: str) -> bool:
    return dest.startswith("schedules/") and dest.endswith(".md")


def normalized(text: bytes) -> bytes:
    """Schedule-recipe comparison form: drop the per-account Status line."""
    lines = [l for l in text.decode("utf-8", "replace").splitlines()
             if not l.startswith("- **Status:**")]
    return "\n".join(lines).encode()


def merge_status(new_text: bytes, brand_text: bytes) -> bytes:
    """New factory recipe, carrying the brand's stamped Status line if it has one."""
    brand_status = [l for l in brand_text.decode("utf-8", "replace").splitlines()
                    if l.startswith("- **Status:**")]
    if not brand_status:
        return new_text
    out = []
    replaced = False
    for l in new_text.decode("utf-8", "replace").splitlines():
        if l.startswith("- **Status:**") and not replaced:
            out.append(brand_status[0])
            replaced = True
        else:
            out.append(l)
    if not replaced:
        out.append(brand_status[0])
    text = "\n".join(out)
    if not text.endswith("\n"):
        text += "\n"
    return text.encode()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="old_tag",
                    help="release tag the brain was pinned to before this bump "
                         "(default: parker_brain_version in parker_config.json)")
    ap.add_argument("--to", dest="new_tag", default="HEAD",
                    help="release now checked out in parker-system/ (default: HEAD)")
    ap.add_argument("--dry-run", action="store_true",
                    help="report what would change without writing anything")
    args = ap.parse_args()

    if not (MOUNT / ".git").exists() and not (MOUNT / ".git").is_file():
        print("error: run from the brand repo root — parker-system/ submodule not found",
              file=sys.stderr)
        return 2
    if Path("prompts/onboarding-runner.md").exists() and not Path("parker_config.json").exists():
        print("error: this looks like the factory repo, not a brand brain — refusing to sync",
              file=sys.stderr)
        return 2

    old_tag = args.old_tag
    if not old_tag:
        try:
            old_tag = json.loads(Path("parker_config.json").read_text())["parker_brain_version"]
        except (OSError, KeyError, json.JSONDecodeError):
            print("error: pass --from <old-tag>; could not read parker_brain_version "
                  "from parker_config.json", file=sys.stderr)
            return 2

    old = tree(old_tag)
    new = tree(args.new_tag)
    old_map = bundle_map(old)
    new_map = bundle_map(new)

    updated, added, edited, deleted_by_team, removed, current = [], [], [], [], [], []
    stale: set[str] = set()   # refreshed from an older factory copy, not the old tag's
    writes: list[tuple[Path, bytes]] = []
    trees: dict[str, dict[str, str]] = {}

    # destination -> source view of each tag
    old_by_dest = {d: s for s, d in old_map.items()}
    new_by_dest = {d: s for s, d in new_map.items()}

    for dest, src in sorted(new_by_dest.items()):
        dest_path = Path(dest)
        old_src = old_by_dest.get(dest)
        if not safe_dest(dest):
            edited.append(dest)  # symlink / dir / escaping path: theirs, never touch it
            continue
        own, part = b"", b""
        if dest == "AGENTS.md" and dest_path.exists():
            own, part = split_desktop_part(dest_path.read_bytes())
        # A file with only Desktop's part in it holds no copy of ours.
        if not dest_path.exists() or (part and not own.strip()):
            if old_src:
                deleted_by_team.append(dest)   # was shipped before; deleted is a decision
            else:
                added.append(dest)             # genuinely new in this release
                writes.append((dest_path, with_desktop_part(blob(args.new_tag, src), part)))
            continue
        b = hash_text(dest, own) if part else hash_file(dest_path)
        n = new[src]
        o = old.get(old_src) if old_src else None
        if b == n:
            current.append(dest)
            continue
        if is_schedule(dest):
            brand_text = dest_path.read_bytes()
            old_text = blob(old_tag, old_src) if old_src else None
            new_text = blob(args.new_tag, src)
            if normalized(brand_text) == normalized(new_text):
                current.append(dest)
            elif old_text is not None and normalized(brand_text) == normalized(old_text):
                updated.append(dest)
                writes.append((dest_path, merge_status(new_text, brand_text)))
            elif any(normalized(brand_text) == normalized(blob_by_sha(sha))
                     for sha in shipped_versions(dest, args.new_tag, trees)):
                updated.append(dest)
                stale.add(dest)
                writes.append((dest_path, merge_status(new_text, brand_text)))
            else:
                edited.append(dest)
            continue
        if o is not None and b == o:
            updated.append(dest)
            writes.append((dest_path, with_desktop_part(blob(args.new_tag, src), part)))
        elif b in shipped_versions(dest, args.new_tag, trees):
            updated.append(dest)
            stale.add(dest)
            writes.append((dest_path, with_desktop_part(blob(args.new_tag, src), part)))
        else:
            edited.append(dest)

    for dest, src in sorted(old_by_dest.items()):
        if dest in new_by_dest or not Path(dest).exists():
            continue
        removed.append(dest)  # factory dropped it; never delete, just say so

    if not args.dry_run:
        root = Path.cwd().resolve()
        for path, content in writes:
            # belt and braces: re-verify confinement at write time
            if not safe_dest(str(path)) or not (root / path).resolve().is_relative_to(root):
                edited.append(str(path))
                if str(path) in updated:
                    updated.remove(str(path))
                if str(path) in added:
                    added.remove(str(path))
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            if wants_exec(path.as_posix()):
                path.chmod(path.stat().st_mode | 0o755)

    refreshed_label = "would refresh" if args.dry_run else "refreshed"
    added_label = "would add" if args.dry_run else "added"
    print(f"sync-executable-layer {old_tag} -> {args.new_tag}"
          f"{' (dry run)' if args.dry_run else ''}")
    print(f"  {refreshed_label}: {len(updated)}   {added_label}: {len(added)}"
          f"   already current: {len(current)}")
    for label, paths in ((added_label, added), (refreshed_label, updated)):
        for p in paths:
            note = " (was an older factory copy)" if p in stale else ""
            print(f"    {label}: {p}{note}")
    if edited:
        print(f"  left alone — the team changed these, theirs wins ({len(edited)}):")
        for p in edited:
            print(f"    {p}")
    if deleted_by_team:
        print(f"  left deleted — shipped before, the team removed them ({len(deleted_by_team)}):")
        for p in deleted_by_team:
            print(f"    {p}")
    if removed:
        print(f"  removed in the factory, kept here ({len(removed)}):")
        for p in removed:
            print(f"    {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
