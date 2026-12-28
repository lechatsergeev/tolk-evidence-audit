# Tolk evidence audit — numerical companion

This repository verifies the aggregation, Tables 3–5, and the reported bootstrap interval of *Where evidence is lost in an offline assistant*. It cannot rerun the language models, independently regrade their answers, or establish that the original model judges were fair. The numerical labels are observations from selected, open engineering evaluations rather than population estimates. The adapted system did not pass its quality gate.

## Reproduce

Python 3.9+ (standard library only). From the repository root:

```sh
python3 scripts/reproduce_tables.py
```

Expected final line: `PASS: main numerical results match the paper. No model or raw text was used.` Verify the data and paper bytes using `sha256sum -c SHA256SUMS.txt` (Linux) or `shasum -a 256 -c SHA256SUMS.txt` (macOS).

The 63 paired turns come from 20 dialogues in two open evaluation collections. A is the bare model; B activates a FINAL-only LoRA. The grouped evaluation contains 17 vs 20 full answers and 1 vs 1 wholly full dialogues. The interval is a descriptive 90% dialogue-cluster percentile bootstrap [−12.12, +20.63] percentage points, not independent evidence of a benefit. The script also checks the three-by-three grade matrix, common-applicability adverse flags, overlaps, equal-dialogue weighting, leave-one-dialogue-out sensitivity, initial two-turn prefixes, answer lengths, paired timing ratios, aggregate rater agreement and expert-selection coverage. The latter is a different experiment; never pool its counts with 63 turns.

- `paper/Tolk_Astra_6.3.2.pdf`: latest anonymous-format review manuscript, without private revision identifiers. Publicly associating this companion with the project is not a guarantee of anonymous peer review. It is not a peer-reviewed publication.
- `data/adapter_v2_turns.csv`: 63 anonymized pairs, no original text or private test identifiers.
- `data/adapter_v2_runtime.csv`: per-turn elapsed seconds and first-token seconds; no raw traces or device identifiers. Peak RSS remains an aggregate in the paper (not a per-turn measurement).
- `data/panel_matrix.csv`: aggregate pre-arbitration categorical agreement, rather than individual judge keys.
- `data/coverage.csv`: separate expert-selection coverage counts.
- `data/table3.csv`–`table5.csv`: reference tables from the manuscript.
- `data/synthetic_format_demo.jsonl`: entirely fabricated examples; never scored.
- `docs/`: data definitions and rating protocol summary.

The numerical release reproduces the specified recent trial; it intentionally does not distribute V40's row-level outcomes, historical source excerpts, full model outputs, prompts, grading keys, weights or unreleased benchmark data. Anonymized dialogue labels retain a stable ordering for the seeded bootstrap. They are not original task IDs.

## Citation and licenses

See `CITATION.cff`. No DOI has been minted in this package yet; use the versioned repository release until an archive record is confirmed. Code is MIT (`LICENSE-CODE`); data, documentation and the manuscript are CC BY 4.0 (`LICENSE-DATA`), excluding third-party works referenced bibliographically. Citation metadata describes the companion artifact, not a claim about the human authorship of the anonymous manuscript.
