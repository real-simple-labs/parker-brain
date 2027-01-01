# v50 — Parker Desktop's part of AGENTS.md survives an update (2027-01-01)

Parker Desktop is going to keep a short part of its own in a brain's `CLAUDE.md` and `AGENTS.md`: how syncing works, where an assistant sees what waits for the person, and who has access to which folder. The part sits between two lines, `<!-- parker-desktop:start v1 ... -->` and `<!-- parker-desktop:end -->`, and everything outside them is the team's.

## What shipped

- **The re-sync knows the part.** `sync-executable-layer.py` compares `AGENTS.md` with the released versions without the part, so a copy nobody edited still refreshes. The new copy gets the same part back at its end. Without this, every brain with the part would have kept its old `AGENTS.md` for good, listed as the team's own edit.
- **So does the repair.** `scaffold-brain.py init --restore-copies` puts `AGENTS.md` back around the part.
- **When the tags don't pair up**, or there are two parts, nothing is taken out: an update leaves the file alone as the team's, and `--restore-copies` puts the released file back, as it does with every edited copy.
- **A file that holds only the part** is not a copy of ours. A team that deleted `AGENTS.md` doesn't get it back from an update. `init --restore-copies` puts back missing files, this one too, and keeps the part.

The brain's `CLAUDE.md` needs nothing. No script compares it with a release. `propagate-to-brand-brains.sh` refreshes its own marked block there and, in a flat brain, the `parker-system/` paths; the part has neither. Migrations change exact sentences or add a paragraph at the end.

## Migration

`migrations/v50.md` has no step. An update to an older release than v50 still sees the part as an edit and leaves `AGENTS.md` alone; the update to v50 catches up.
