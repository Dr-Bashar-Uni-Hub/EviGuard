# V14.3 corrections (C01–C07) — editorial synchronization

Final editorial sync after inspection of the exported DOCX files. No new experiments,
hypotheses, platforms or restructuring. Verified in the exported DOCX and PDF.

**C01 — Trial accounting.** Sections 3 and the Table 5 lead/caption now distinguish
3,800 *recorded* trials from 3,792 *protocol-compliant* trials (eight fixed-rate
trials violate the frozen sender-gap criterion). The full-data results are preserved;
a new Supplement S8 reports the protocol-compliant (n = 3,792) analysis alongside the
full data: P1 Clopper–Pearson upper limits (3.62–3.69%, post-return still 0), P2
slopes and 95% CIs (iptables 2.131, nftables 0.627, ipset 0.009, eBPF 0.001) with
contrasts and the equivalence classification unchanged, and P2c medians (shift ≤ 0.012
ms). Every confirmatory conclusion is identical.

**C02 — Protocol deviation.** Corrected: the frozen protocol *explicitly permits*
replacing measurement-invalid trials. The reason none were replaced is that the eight
violations were discovered retrospectively, after the campaign had closed — not a
prohibition. Section 4 and Supplement S7 now state this.

**C03 — Supplement.** Removed "directly evidencing that an in-flight reply re-creates
the entry after a drop-free flush"; the supplement now uses the qualified
interpretation (supports the mechanism but does not independently prove the
deletion-then-recreation sequence).

**C04 — Causal attribution.** Abstract: "a difference that follows directly from the
underlying data structure" → "a difference consistent with the underlying data
structures and their associated update paths." Sections 2/5/7 now separate the
measured ordering from the proposed kernel-level explanation ("We attribute the
ordering to the kernel's synchronous update path — a proposed explanation, not a
measured fact"). The nominal 0.1 ms probe spacing is no longer described as a fixed
measurement-resolution guarantee anywhere (it is stated as nominal, with a tail,
cross-referencing Supplement S7).

**C05 — Manifest counts.** Supplement S5 no longer reports "45 files"; it explains
that SHA256SUMS covers the 316 curated distribution files and RAW_TREE_SHA256 covers
the 8,560 raw per-trial capture files, both verifying with no mismatch — consistent
with the README and the manuscript.

**C06 — Statistical terminology.** The power discussion at the null boundary is
corrected: at these sample sizes even a zero count cannot reject H0: p ≥ 0.01, so the
test has essentially no power there. The Family-B bootstrap p-values are described as
empirical estimates bounded by the 20,000-resample resolution (each below 5×10⁻⁵ as an
empirical upper bound; Holm-adjusted empirical bounds below 1.5×10⁻⁴), not exact
p-values, in both the manuscript and Supplement S2.

**C07 — Cover letter.** Now discloses the eight retrospectively identified exclusion
violations and that the sensitivity and protocol-compliant (n = 3,792) analyses leave
every conclusion unchanged; qualifies the zero-forwarding findings by their
observation windows (drop-then-flush: 0 of 600 over the ~1 s post-procedure window);
and describes the probe spacing as nominal rather than a guaranteed resolution.

Unchanged, as required: title, the five highlights, scientific contributions,
experimental records, figures, and repository structure.
