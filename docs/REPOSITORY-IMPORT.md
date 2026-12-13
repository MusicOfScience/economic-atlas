# Repository import

Active application: Visual RC2, unchanged. Files in data/ are derived snapshots and research results; source data licensing and verification are described in the release documentation. Files in research/ retain their original filenames and code. Several original scripts expect adjacent CSV files; copy the relevant data into a separate working directory alongside the scripts to reproduce. Do not treat the archived reports as new tests of Visual RC2.

Some library CSV exports normalize formatting and numeric representations. Larger datasets are recovered from embedded application JSON rather than claiming byte-identical recovery of original source files. The original 1951–2022 coverage column is not included in the reconstructed historical export. The original model-holdout detail table is not included; the backtest script is available to regenerate it with the archived data (bundled precision). Original source archives, binary packages and earlier screenshots are not included in this import. Do not publish or redistribute source data without checking original terms.

## Unrecovered files in this batch
- None among attempted reads.

## Inventory
- `docs/ATLAS-RELEASE-RC2.md` — Library text recovered; final newline normalized
- `archive/ATLAS-RELEASE-RC1.md` — Library text recovered; final newline normalized
- `tests/atlas-rc2-browser-results.txt` — Library text recovered; final newline normalized
- `tests/atlas-rc2-test-results.txt` — Library text recovered; final newline normalized
- `research/atlas-domain-analysis.py` — Library text recovered; final newline normalized
- `research/atlas-conflict-analysis.py` — Library text recovered; final newline normalized
- `research/atlas-lag-analysis.py` — Library text recovered; final newline normalized
- `research/atlas-geography-analysis.py` — Library text recovered; final newline normalized
- `research/atlas-acquire-historical.py` — Library text recovered; final newline normalized
- `research/atlas-quota-analysis.py` — Library text recovered; final newline normalized
- `research/atlas-research-pilots.py` — Library text recovered; final newline normalized
- `research/atlas-cow-pipeline.py` — Library text recovered; final newline normalized
- `research/economic-atlas-backtest.py` — Library text recovered; final newline normalized
- `data/atlas-weo-reconciliation.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-reserves-1999-2024.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-domain-comparison.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-geography-benchmarks.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-conflict-coverage.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-conflict-benchmarks.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-lag-correlations.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-lag-benchmarks.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-us-canada-trade-concentration.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-material-conversion-summary.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-quota-reform.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-australia-china-un-voting.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-institutional-representation.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-historical-share-pilot.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-wits-trade-pilot.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-geopolitical-observations.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-2026-nominal-ppp.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-working-age-scenarios.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-demographic-scenarios.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-scenarios-2050.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-weo-snapshots.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/economic-atlas-model-benchmarks.csv` — Library CSV table export; synthetic index removed; text formatting may differ from original
- `data/atlas-maddison-top50-full-magnitudes.csv` — Reconstructed from committed Visual RC2; 3600 ranks and magnitudes; original coverage column omitted
- `data/atlas-wdi-2023-2025-top50.csv` — Reconstructed from committed Visual RC2; 150 rows; separate source definition
- `data/atlas-mineral-concentration.csv` — Extracted from embedded storyData
- `data/economic-atlas-archive.csv` — Extracted from embedded archive; numeric precision as bundled; not byte-identical to original CSV
- `data/embedded/visual-rc2-story.json` — Exact logical contents of application JSON
- `data/embedded/lonPilot.json` — Extracted logical contents of application JSON
- `data/embedded/demographyData.json` — Extracted logical contents of application JSON
- `data/embedded/workingData.json` — Extracted logical contents of application JSON
- `data/embedded/nominalData.json` — Extracted logical contents of application JSON
- `data/embedded/gpData.json` — Extracted logical contents of application JSON
- `data/embedded/r11data.json` — Extracted logical contents of application JSON
- `data/embedded/r12data.json` — Extracted logical contents of application JSON
