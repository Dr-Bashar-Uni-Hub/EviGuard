# Uploading the V14 package to github.com/Dr-Bashar-Uni-Hub/EviGuard

The repository is public, but it still holds the earlier EviGuard DHCP/nftables
material. These steps publish the final V14 study as the principal contribution
**without deleting** the earlier work, and create a verifiable `v14.0` release.

> The paper's Data Availability statement says these materials are publicly
> available. That becomes true only after you complete the upload below. Do not
> submit the manuscript until this is done and verified.

## 0. Prerequisites

- `git` installed and authenticated to GitHub (SSH key or a personal access token).
- This package extracted locally (the folder that contains this file).

## 1. Preserve the existing work as history

Tag the current repository contents so the earlier research is kept:

```bash
git clone git@github.com:Dr-Bashar-Uni-Hub/EviGuard.git
cd EviGuard
git tag pre-v14-archive        # snapshot of the current (DHCP/nftables) state
git push origin pre-v14-archive
```

Optionally move the old top-level files into `legacy/` in a commit rather than
deleting them, so `main` can present V14 while history and the `legacy/` folder keep
the previous evidence.

## 2. Add the V14 package to the repository root

Copy the contents of this package (everything beside this file) into the clone,
keeping the folder layout (`preregistration/`, `harness/`, `results/`, `results_tcp/`,
`results_u2/`, `figures/`, `submission/`, the `CORRECTIONS_*.md`, `README.md`,
`RELEASE_V14.md`, `SHA256SUMS`, `RAW_TREE_SHA256`, `MANIFEST_SHA256`, `LICENSE`).

```bash
# from inside the clone, with the V14 package at ../EviGuard_V14
cp -r ../EviGuard_V14/* .
```

The included `README.md` is written to present the V14 study as the principal
contribution; it will become the repository landing page.

## 3. Verify integrity before committing

```bash
sha256sum -c SHA256SUMS        # expect: all OK (316 files)
sha256sum -c RAW_TREE_SHA256   # expect: all OK (8,560 files)
```

If anything fails, re-copy the affected files; do not edit the manifests by hand.

## 4. Commit and push

```bash
git add -A
git commit -m "Add final V14 Computer Networks reproducibility package"
git push origin main
```

## 5. Create the versioned release

```bash
git tag v14.0
git push origin v14.0
```

Then, on GitHub, draft a release from the `v14.0` tag titled
"EviGuard V14 — Computer Networks reproducibility snapshot" and paste the summary
from `RELEASE_V14.md`. Record the `MANIFEST_SHA256` value in the release notes so
reviewers can verify the snapshot.

## 6. Final check

- Open the repository landing page and confirm the V14 `README.md` is shown.
- Confirm the `v14.0` release lists the archive and the manifest hash.
- Confirm the earlier work is still reachable (via the `pre-v14-archive` tag or the
  `legacy/` folder).

Once this is done and verified, the manuscript, cover letter, supplementary material,
and README are consistent with a publicly available repository, and the submission
package is ready.
