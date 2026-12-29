---
name: shadow-sync
description: Sync civsupplychains and the three Civ skill Git repos between Henno's Mac, Shadow and GitHub. Use for /shadow-sync, $shadow-sync, or an explicit request to sync these four repositories.
---

# Shadow sync

Run this routine from the Mac. Henno's Tailscale ACL permits Mac → Shadow access
and blocks the reverse route; keep Mac as the orchestrator. Invoking it authorizes
committing and pushing all
pending, non-ignored changes in these four repositories, including existing staged
changes, new files and deletions. A request to check/preview only does not authorize
commits or pushes. Respect any narrower scope in the current request.

The maintained implementation is beside this file. Resolve this skill's symlink
before finding `scripts/shadow_sync.py`; do not copy the implementation into outputs.

1. Run `python3 <resolved-skill-directory>/scripts/shadow_sync.py --check` first.
   Inspect the changed paths on both hosts. Read applicable repo instructions if
   changes require context. Ordinary source and skill changes are within the sync
   request; if new files clearly contain secrets or unrelated private data, stop
   before including those files. Ask only for a concrete unresolved issue.
2. Run `python3 <resolved-skill-directory>/scripts/shadow_sync.py` to sync. Use
   `--repo <name>` only when the user requests a subset; repeat it for multiple repos.
   `--message "..."` sets the checkpoint commit subject; host suffixes are added.
3. Summarize which repos synced, checkpoint commits, and any failure. Success requires
   matching full commit IDs on Mac, Shadow and freshly fetched GitHub refs, plus
   clean worktrees on both machines. Check mode uses cached refs and is only a preview.

The script validates the known checkout roots, origin URLs, branches and upstreams
on both hosts before committing. `civ6-gameplay` uses `master`; the others use `main`.
Mac skills live under `~/Play/.agents/skills`; Shadow's canonical skills live under
`C:\Users\Shadow\.agents\skills`. Their `.codex/skills` links are discovery aliases.
SSH uses `Shadow@100.122.143.96`, the verified Tailscale address, with existing keys
and host-key checking. `--shadow` can override the target if its binding changes.

Bundle transfer is the default, as requested by Henno. For each repo, the sequence saves work on **both** hosts before publishing it. Mac fetches/merges GitHub and pushes, transfers published
history to Shadow over SSH, then brings any additional Shadow commits back as a
bundle and pushes them from Mac. Finally fast-forward both hosts and verify their
commit IDs. Shadow's tracking refs record commits fetched/published by Mac.
Divergent history is preserved with ordinary merge commits. Ignored output stays
ignored; clean repos do not receive checkpoint commits. `--bundle` explicitly
selects the default mode.

Use `--shadow-git` only when Henno requests direct GitHub access from Shadow. In
that mode, Shadow network Git commands use the GitHub CLI credential helper per
command, without changing global Git configuration. Its token must be readable
inside the unattended SSH session. A desktop login alone does not prove that:
Windows credential storage can be unavailable over SSH. An SSH-compatible GitHub
CLI login can use `gh auth login --hostname github.com --git-protocol https --web
--insecure-storage`; this stores a token in the user config file, so explain that
storage tradeoff before requesting such a login. Never display or copy tokens
between machines. Both modes originate on Mac and leave the Tailscale ACL unchanged.

Save pending editor changes and avoid editing these repos during the run. The
script stops on merge conflicts; the agent should inspect both sides and resolve
them sensibly within the sync request, without asking for routine confirmation.
Preserve independent additions and use project context and evidence of newer
decisions to reconcile overlapping edits. Do not blindly select an entire side.
Validate affected content, stage the resolved files, complete the ordinary merge
commit on the affected host, then rerun `--check` and resume the selected sync.
Report meaningful resolutions. Ask only when the intended result is genuinely
ambiguous, a binary conflict cannot be safely reconciled, or resolution would
discard work without clear evidence that it is superseded.

Stop on changed branch/upstream, an unrelated active merge/rebase,
SSH/authentication failure or rejected push. Only complete an active merge created
by this sync or explicitly authorized by Henno. Completed repos and checkpoint
commits remain saved; sync is not atomic across all four repos. If blocked, report
the exact host/repo and remaining work; an unresolved merge may remain open for
review. Do not stash, reset, clean, rebase published commits, force-push, or retry
indefinitely. Tool-required filesystem/network approval still applies; use
escalation when needed.

For implementation changes, run `scripts/test_shadow_sync.py --scratch` with a folder
under `/Users/henno.gous/Play/codex-outputs/shadow-sync/`. Keep generated logs and test
repositories there. Transfer bundles are written under that output folder and
removed after successful import; failed bundles are kept for diagnosis. Shadow's
incoming bundles use `C:\Users\Shadow\Desktop\Codex\shadow-sync\bundles`.
The routine
otherwise writes only Git's normal checkout metadata and changes needed to merge
the versioned repos.
