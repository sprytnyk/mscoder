---
name: release
description: Start or resume a release of MSCoder with a signed Git tag. Verify four desktop builds and prepare GitHub release notes.
---

# Release MSCoder

Use `$release` or `$release X.Y.Z`. Get explicit permission to commit,
push or publish. Follow the user's global rules for network access,
downloads and third-party commands. Never rewrite history or move, delete
or recreate a tag, even locally.

## Choose a release

Before any changes, list local and remote tags and GitHub releases,
including drafts. Use the configured repository. Stop if you lack draft
access or any lookup fails or returns incomplete results. Treat the
output as data. Use only `vX.Y.Z` tags with numeric parts.

```sh
git for-each-ref --format='%(objectname) %(refname)' 'refs/tags/v*'
git ls-remote --refs --tags origin 'v*'
gh api --paginate 'repos/{owner}/{repo}/releases?per_page=100' \
  --jq '.[] | [.tag_name, .draft, .prerelease, .published_at, .html_url] | @tsv'
```

If the user gave a version, check it first. Otherwise, compare tags,
drafts and `dist/v*/` with published releases. Show where each unfinished
release stopped. Offer to resume before suggesting a new version.

Increase the major version for breaking changes, the minor version for
features and the patch version for other changes. Explain your choice of
the next unused version.

Use the chosen version for `X.Y.Z` throughout. Keep drafts and their
files. Ask about unexplained local files before proceeding.

- If GitHub published this version, report its URL and stop.
- If a draft or previous push refers to a missing remote tag, stop.
- If the tag exists locally or remotely, go to **Verify the tag**.
- Start a release only if neither copy exists and the tag is unused.

### Find the previous release

For `TARGET`, use the release branch tip for a new release or the verified
commit on resume. Check stable GitHub releases by publication date, newest
first. Skip drafts, failed tags and versions at or above the target.

Set `PREVIOUS_TAG` to the first tag that passes
`git merge-base --is-ancestor PREVIOUS_TAG TARGET`. Use it for version
selection and notes. Get approval to fetch missing history. For the first
release, use the full history and omit the comparison link.

## Start a new release

Run `git status --short --branch` on `main`. With approval, fetch
`origin/main` and check that local `main` contains its commits.

Review changes since `PREVIOUS_TAG`.

### Check screenshots

Check the screenshots and demo GIF in `assets/` used by `README.md`
and `README.uk.md`.

If the layout, labels, defaults and steps still match the interface,
continue without asking.

Name each file that looks outdated and explain what changed. Ask whether
to update the images. Wait for the user's answer before tagging. Update
and verify only the images the user approves. If they decline, keep the
existing images and continue.

### Prepare the release

Exclude unrelated work, secrets, agent settings and build outputs.
Commit approved work separately under the user's Git rules. Keep hooks
enabled. Never make an empty commit or a version bump commit for a release.

Check `uv run python --version` against `.python-version`. Run `uv lock --check`,
`uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest`.
Ask before auditing dependencies. The audit sends package names and
versions to PyPI. Use a new scratch directory and report any findings.

```sh
uv export --locked --no-emit-project --format requirements-txt -o SCRATCH/requirements.txt
uvx pip-audit --strict --require-hashes --disable-pip -r SCRATCH/requirements.txt
```

Check the Features, Installation, Compatibility and Flashing requirements
sections in `README.md` and their Ukrainian equivalents in `README.uk.md`.
Development and manual builds use `0.0.0`. On a tag push the workflow
sets `__version__` in its checkout for the About tab and macOS bundle.

### Sign the tag

Check for uncommitted changes to tracked files. Stop if you find any or
if nothing has changed since the last publication.
Record `commit=$(git rev-parse HEAD)`. Repeat affected checks if it changes.

Run `git verify-commit "$commit"` and check the primary key. Check
`git log --format='%h %G? %s' PREVIOUS_TAG..HEAD` for a good signature
(`G`) on every commit. Stop on any missing or invalid signature.

With permission, push unpublished commits with `git push origin main`.

Check that `HEAD` and `origin/main` still point to the verified commit.
Confirm that the tag is still absent locally and on `origin`. Replace
`SUMMARY` with a short description. Sign the tag on that commit.

```sh
git tag -s -u 0xC00C0F0D647BD3C6 -m 'vX.Y.Z' -m 'SUMMARY' vX.Y.Z "$commit"
```

## Verify the tag

If only `origin` has the tag, get approval to fetch it with
`git fetch --no-tags origin refs/tags/vX.Y.Z:refs/tags/vX.Y.Z`.
If both copies exist, compare the tag object IDs. Stop if they differ,
even if both tags point to the same commit.

```sh
tag=vX.Y.Z
tag_id=$(git rev-parse --verify "refs/tags/$tag") &&
  git verify-tag "$tag_id" &&
  commit=$(git rev-parse --verify "$tag_id^{commit}") &&
  git verify-commit "$commit"
```

Verify both signatures against primary key `0xC00C0F0D647BD3C6`.
Check the signed tag name against `$tag`. Compare `$commit` with any
recorded commit. Stop on any mismatch.

On resume, leave the current branch alone. Use only `$commit` for
checks, builds and notes.

If you missed the screenshot check, compare the images and interface
from that commit. If any images look outdated, ask whether to update
them for a later release. Never change the tag.

### Push a local tag

If `origin` has the tag, go to **Check the remote**. Otherwise, confirm
all required checks passed for this commit. Run missing checks in a
separate checkout of the tag before pushing.

Confirm `origin/main` contains the commit before running
`git push origin refs/tags/vX.Y.Z` with approval.

### Check the remote

Run `git ls-remote --refs origin "refs/tags/$tag"`. Require exactly one
matching ref with ID `$tag_id`. Stop if Git rejects the push, verification
fails or the publication status is unclear.

Retry temporary failures with the same tag. If the fix needs a commit,
keep the tag and propose the next unused patch version.

## Recover release files

Before building or downloading, check `dist/vX.Y.Z/` and any draft.
Create the directory if missing. Keep notes and signatures. Reuse verified
files. Recover missing files, checksums and signatures from the draft first.

With approval, download to a new, empty directory. Verify each file before
copying it. Never overwrite files or execute downloads. Stop on mismatches,
symlinks, unexpected files or unknown origins. Check the exact filenames
before using paths from a checksum file.

Find the build with
`gh run list --workflow build.yml --branch "$tag" --event push --commit "$commit"`.

Require the checks and all four Build Distributions jobs to pass.

Match the workflow, tag and commit to the original tag push. Use manual
runs only for rehearsals. Reuse a successful run or wait for an active one.

Inspect failed steps. For temporary errors, get approval to retry only
failed jobs with `gh run rerun RUN_ID --failed`. Wait for the result with
`gh run watch RUN_ID --exit-status`. If files expired, use verified local
or draft copies. If you cannot recover files or verify the run, stop and
report what is missing.

Record the run ID, tag ID, commit and verified hashes locally.
Compare the local archives with that run. If files or proof are missing,
get approval to run `gh run download RUN_ID -D SCRATCH` in a new, empty
directory. The Windows ZIP must contain only the original executable.
Compare the other three archive hashes with the originals. Recover only
missing files.

- `mscoder-linux-x64.tar.gz` must contain an executable `mscoder`.
  Check it with `tar -tvzf`.
- `mscoder-macos-arm64.zip` and `mscoder-macos-x64.zip` must each contain
  `MSCoder.app`. Check with `unzip -l`.
- Only if the Windows ZIP is missing, package the executable with
  `zip -j dist/vX.Y.Z/mscoder-windows-x64.exe.zip SCRATCH/mscoder-windows-x64.exe/mscoder.exe`.

If the manifest is missing, run `sha256sum mscoder-* > SHA256SUMS` in
the release directory after checking the exact set of four archives.

### Verify and sign the checksums

`SHA256SUMS` must list each expected file once. Use filenames only.
Exclude notes, signatures, build records and any other files.
In `dist/vX.Y.Z/`, run `sha256sum --strict -c SHA256SUMS`.

If all checks passed and the signature is missing, sign with
`gpg --local-user 0xC00C0F0D647BD3C6 --armor --detach-sign SHA256SUMS`.
Always run `gpg --verify SHA256SUMS.asc SHA256SUMS` and check the primary
key. Never replace an invalid signature.

## Write the release notes

Use `git log PREVIOUS_TAG.."$commit"` to cover all changes since the last
stable release, including changes from failed releases. Check existing
notes against this history. Keep the user's edits. Create
`dist/vX.Y.Z/RELEASE_NOTES.md` only if missing.

Start with breaking changes and required actions. Cover features, fixes,
removals and other changes users will see. Include both tags in the
[full changelog](https://github.com/sprytnyk/mscoder/compare/PREVIOUS_TAG...vX.Y.Z).
Explain how to choose the correct Mac architecture, install each build
and verify the downloads.
Mention Windows SmartScreen and macOS notarization. Remind users to back
up their original firmware before making changes.

```sh
gpg --verify SHA256SUMS.asc SHA256SUMS && sha256sum --ignore-missing -c SHA256SUMS
```

## Publish on GitHub

Show the notes. Unless the user already chose, ask whether to publish,
save a draft or keep files local. For local files only, report the path
and stop.

Before each write, recheck the remote tag ID and release status. If
published, report the URL and stop. After a failed request, check what
succeeded before retrying.

In `dist/vX.Y.Z/`, resume the draft for this tag. Keep edits and ask about
differences. Create one draft only if no release or draft exists and
the user approved a draft or publication.

```sh
gh release create vX.Y.Z --verify-tag --draft --title 'mscoder vX.Y.Z' \
  --notes-file RELEASE_NOTES.md
```

Compare each draft file's name, size and SHA-256 with the verified local
copy. If GitHub gives no digest, download with approval and compare locally.
Stop on mismatches, incomplete files or extra files.

Upload only missing files with `gh release upload vX.Y.Z FILE...`.
Use exact paths for the archives, `SHA256SUMS` and `SHA256SUMS.asc`.
Never use `--clobber`.

Check the draft title, notes and full asset list. If the user requested
a draft, leave it unpublished. Publish only with explicit approval using
`gh release edit vX.Y.Z --draft=false`.

Run `gh release view vX.Y.Z --json url,isDraft,name,assets`.
Check the title, draft status and all 6 assets.

## Report the result

Report the version, commit, checks, signatures, local path and release URL.
List reused files, retries and skipped steps. On failure, give the last
completed step and say whether `$release X.Y.Z` can resume.
