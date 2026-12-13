# Economic Atlas — 1.0 RC1 (13 December 2026)

**Status: release candidate, not production-ready v1.0. Feature freeze in force.**

## Run
Open `economic-atlas-1.0-rc1.html` in a desktop or mobile browser. No installation or internet connection is required for embedded observations. The historical source import and live retrieval controls require a compatible browser and, for remote retrieval, network access. On iOS a local preview may not execute JavaScript; use a browser that supports local HTML or serve the file as a static site. No external deployment has been performed.

## Coverage and source boundaries
- 1951–2022: 3,600 annual top-50 ranks for available Maddison Project economies (fixed territories, overlapping former-state aggregates excluded). Embedded GDP magnitudes for 1951 and 2022 only, in billions of constant 2011 international dollars. Source: https://github.com/datasets/gdp-per-capita-long-run ; blob SHA 20f183dfe47ab9205a3d21c0356b42514277ece1. Missing observations not inferred.
- 2023–2025: World Bank WDI NY.GDP.MKTP.PP.CD, current international dollars, via https://github.com/open-source-modelling/IMF_GDP_pipeline/blob/main/data/processed/gdp_ppp_wide.csv ; blob SHA fd2ead1af4f58f01c11e0e673156ebccf6514ba8. Ranks computed from unrounded values, magnitudes rounded to nearest billion in exported snapshot. 197/195/185 available non-aggregate economies in 2023/24/25. Taiwan not included. Not a continuous comparable magnitude series with Maddison; the three WDI lists are separate.
- 2026/2031: secondary IMF WEO October 2026-derived snapshots; direct official reconciliation not completed.
- Through 2050: conditional scenarios, not calibrated predictions. Demographic and working-age estimates come from secondary tables. No probabilities or overall geopolitical scores.
- Critical minerals: IEA Global Critical Minerals Outlook 2025 individual mineral profiles (CC BY 4.0). 2021/24 estimates, 2030/40 conditional STEPS projections. Intentional fixed vintage; the 2026 Outlook is newer. Top-three supplier share is concentration, not substitutability or power.
- Historical research studies are selectively sampled exploratory analyses, not causal estimates or validated geopolitical forecasts.

## Release gates (all must pass before v1.0)
1. **Historical completeness**: acquire exact pinned Maddison source bytes, independently recompute full panel and match existing rank records, embed all 3,600 top-50 GDP magnitudes; preserve missingness and fixed territory definitions. Verify WDI 2023–25 data against official data or independently authenticated extract; disclose coverage and source breaks.
2. **Recent source verification**: reconcile embedded 2026 and 2031 GDP values and coverage against a versioned official IMF WEO extract. Audit secondary demographic data and all main-view units. No silent splicing or unsupported precision.
3. **Release regression and packaging**: execute full source imports and exports, all primary scenario controls, independent arithmetic checks, missing/invalid data behaviour, keyboard access, mobile layout, offline and online fallback, and versioned source manifest. Test at least Chromium and Safari/WebKit (or explicitly restrict browser support). No unresolved critical data or interaction defects. Deliver static package, source ledger, reproduction scripts and release notes.

No additional research questions or visual modules are release gates. Research on technology substitution, sanctions, causal power conversion and probabilistic forecasts is deferred. If required source bytes remain inaccessible, obtain those files from the user rather than doing more speculative research. No final production status until tests actually pass.

## Tests in this iteration
`atlas-rc1-test-results.txt` records the completed checks. `atlas-rc1-test.py` is the Playwright smoke test (requires Python Playwright and Chromium; executable path is configured for the execution environment). The browser was offline. Source downloads, full end-to-end imports, Safari/WebKit and all legacy module regressions were not tested in this iteration. The historical acquisition script pins a Git blob SHA, but downloading and independent local reproduction remain blocked here. No claims of complete validation.

## Reproduction
Run `python atlas-build-rc1.py` alongside the preserved `economic-atlas-v17.html` and `economic-atlas-weo-snapshots.csv` to rebuild RC1. Run `python atlas-acquire-historical.py --source maddison-original.csv` with the exact pinned source file to create a full historical panel and top-50 magnitude CSV. This does not itself embed the full panel into RC1. The source CSV can also be loaded using the application's Maddison mirror import. Existing research scripts and derived CSVs are included as supporting materials; they are not a complete independent audit of every historical result.
