# V14.4 corrections (G01–G06) — editorial + public artifact release

Limited editorial improvements (independent review) and public-repository
synchronization. No new experiments, hypotheses, platforms, or restructuring; frozen
protocols, results, title, highlights, and contributions unchanged.

**G01 — iptables-nft.** Added a Limitations paragraph: iptables-nft (the iptables CLI
compiled onto the nftables kernel backend) was not evaluated; we measured
iptables-legacy (x_tables) and native nftables, whose measurements do not establish
iptables-nft performance. Recorded as a matrix limitation, not a measured result.

**G02 — Enforcement-ordering scope.** The hardware-OpenFlow comparison (§9) is now
restricted to the six measured Linux configurations; P1 is positioned as a carefully
measured, statistically bounded baseline rather than a universal property of Linux
software enforcement; and the unresolved Open vSwitch asynchronous-revalidation case
is noted.

**G03 — Operational checklist.** Added a checklist to the discussion covering
drop-before-flush verification, rule ordering/priority, idempotency, concurrent
update coordination, safe removal of temporary drop rules, and independent
verification — each tagged [measured] or [engineering], with an explicit statement
that concurrency safety, multi-tenant isolation, and idempotency were not
experimentally established.

**G04 — Artifact accessibility.** Reproduction instructions, software requirements,
and integrity-check commands are in the README; upload steps for the public
repository are in `GITHUB_UPLOAD_INSTRUCTIONS.md`.

**G05 — Consistency.** Figure/table callouts, supplement references, and repetition
checked against the exported DOCX and PDF; protocol deviations, negative findings,
and qualifications preserved.

**G06 — Public repository.** The repository at
https://github.com/Dr-Bashar-Uni-Hub/EviGuard is public (visibility independently
verified via the GitHub API by the author). The README now presents the V14 study as
the principal contribution (six configurations, 3,800 recorded / 3,792
protocol-compliant trials, principal findings and limitations); a versioned `v14.0`
release descriptor (`RELEASE_V14.md`) and upload instructions are included; earlier
EviGuard work is preserved as history, not deleted. The manuscript, cover letter, and
README now use the public Data Availability statement. Note: the V14 artifacts must
be uploaded to the (currently old-content) public repository before submission for
that statement to be accurate — see `GITHUB_UPLOAD_INSTRUCTIONS.md`.
