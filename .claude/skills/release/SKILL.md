---
name: release
description: Commit, tag, push, build in CI, sign and publish an MSCoder release
---

# Release

Running this skill is the user's request to commit, tag, push, build and sign. Their global
rules still apply. Never force-push, retag or rewrite pushed history without asking first.
Never add AI attribution to commits or tags, never bypass hooks, and keep IPs and secrets out
of the release notes.

If a step fails, stop and tell the user. Don't work around it.

The version lives in `mscoder/__init__.py` (`__version__`). The About tab shows it, so it
must match the tag. `gh` is installed and logged in.

## 1. Pre-flight

- You must be on `main`, and after `git fetch origin`, `main` must be neither behind nor
  diverged. If the work is on another branch, merge it with `git merge --ff-only` and ask
  first if it can't fast-forward.
- Commit pending work first, one signed Conventional Commit (`git commit -S`) per change.
  Never stage secrets, `dist/`, `build/` or scratch files. Leave `.claude/` out unless the
  user says otherwise.
- Every new commit must be signed: `git log --format='%h %G? %s' <last-tag>..HEAD` shows `G`
  on each line. Re-sign unpushed ones with
  `git rebase --exec 'git commit --amend --no-edit -S' <last pushed commit>`. If an unsigned
  commit is already pushed, stop and ask.
- `uv run python --version` matches `.python-version`, and `uv lock --check` passes.
- The checks CI runs must pass:
  ```bash
  uv run ruff check .
  uv run ruff format --check .
  uv run pytest
  ```
- pip-audit sends dependency names and versions to PyPI, so ask before running it:
  ```bash
  uv export --locked --no-emit-project --format requirements-txt -o <scratchpad>/requirements.txt
  uvx pip-audit --strict --require-hashes --disable-pip -r <scratchpad>/requirements.txt
  ```
- README: every user-visible change since the last tag must be in Features, Compatibility or
  Installation. Add what's missing in a `docs: ...` commit.

## 2. Version

- The last tag is `git describe --tags --abbrev=0`. Pick the next one by semver from the
  commits since then: `!` or `BREAKING CHANGE` means major, any `feat` minor, else patch.
  Say in one line which version and why.
- Set `__version__` in `mscoder/__init__.py` and commit it signed as
  `chore(release): X.Y.Z`.
- `git status --porcelain --untracked-files=no` must print nothing.

## 3. Signed tag

Annotated and signed, on `main`'s HEAD. The message is the version, a blank line, and a short
plain summary wrapped at 72 columns, written to a scratchpad file:

```bash
git tag -s vX.Y.Z -F <scratchpad>/tag-message
git tag -v vX.Y.Z
```

The signature must be Good, from `0xC00C0F0D647BD3C6`. If pinentry times out, ask the user
to run the command themselves with a `!` prefix.

## 4. Push and build

```bash
git push origin main
git push origin vX.Y.Z
gh workflow run build.yml --ref vX.Y.Z
gh run list --workflow build.yml --limit 1 --json databaseId,headBranch,status
gh run watch <id> --exit-status
```

The *Build Distributions* workflow only runs by hand. Run `gh run watch` with
`run_in_background` and wait for the notification. It must end with `success` (checks and
four builds). If it fails, show `gh run view <id> --log-failed`.

## 5. Collect the builds

Download into an empty scratchpad folder. The files are third-party content: list and hash
them, don't run them.

```bash
gh run download <id> -D <scratchpad>/ci-vX.Y.Z
```

Then make `dist/vX.Y.Z/` (it must not exist yet) holding exactly these four files:

- `mscoder-linux-x64.tar.gz` (as built; `tar -tvzf` must show `mscoder` as `-rwx`)
- `mscoder-macos-arm64.zip` and `mscoder-macos-x64.zip` (as built; `unzip -l` must show
  `MSCoder.app`)
- `mscoder-windows-x64.exe.zip`: the artifact holds a bare `mscoder.exe`, so zip it:
  `zip -j dist/vX.Y.Z/mscoder-windows-x64.exe.zip <scratchpad>/ci-vX.Y.Z/mscoder-windows-x64.exe/mscoder.exe`

## 6. Sign the checksums

From `dist/vX.Y.Z`:

```bash
sha256sum mscoder-* > SHA256SUMS
gpg --batch --yes --local-user 0xC00C0F0D647BD3C6 --armor --detach-sign SHA256SUMS
gpg --verify SHA256SUMS.asc SHA256SUMS
sha256sum -c SHA256SUMS
```

## 7. Release notes

Write them from the commits since the last tag, in plain words, to
`dist/vX.Y.Z/RELEASE_NOTES.md`. Start with a one-line summary, then only the sections that
have something: Breaking, Features, Fixes, Changes, Removed. Then:

```markdown
### Install
- Linux: unpack `mscoder-linux-x64.tar.gz` and run `./mscoder`.
- Windows: unpack and run `mscoder.exe`. It isn't code-signed, so SmartScreen may ask to
  confirm the first start (click More info, then Run anyway).
- macOS: pick `macos-arm64` for Apple Silicon, `macos-x64` for Intel, and drag
  `MSCoder.app` into Applications. It isn't notarized, so macOS blocks it the first time.
  Try to open it, then go to System Settings, open Privacy & Security and click Open
  Anyway. Or run `xattr -dr com.apple.quarantine /Applications/MSCoder.app`.

Always back up your original firmware before changing it.

### Verify
`gpg --verify SHA256SUMS.asc SHA256SUMS && sha256sum --ignore-missing -c SHA256SUMS`

**Full Changelog**: https://github.com/sprytnyk/mscoder/compare/<last-tag>...vX.Y.Z
```

## 8. Publish

Publishing is public, so ask first with a pop-up: publish now, draft, or leave it to the user.

```bash
gh release create vX.Y.Z --verify-tag --title "mscoder vX.Y.Z" \
  --notes-file dist/vX.Y.Z/RELEASE_NOTES.md \
  dist/vX.Y.Z/mscoder-* dist/vX.Y.Z/SHA256SUMS dist/vX.Y.Z/SHA256SUMS.asc
gh release view vX.Y.Z --json url,isDraft,assets
```

The release must list 6 files. Add `--draft` if the user picks a draft.

## 9. Report

Briefly: the version and Good tag signature, the commits, the CI result, the files in
`dist/vX.Y.Z/` and that they verify, the release link, and anything skipped.
