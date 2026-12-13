# Release acceptance status — 13 December 2026

Feature freeze. Active application: Visual RC2. No new scientific modules.

## Verified during repository audit
- All 3,750 historical CSV rows match the embedded story data.
- Fresh retrieval of Maddison blob 20f183dfe47ab9205a3d21c0356b42514277ece1: all 11,460 qualifying source rows; all 3,600 top-50 GDP values, ranks and coverage counts match the committed CSV. This was recalculated in the connected environment, not an independent local Python run.
- The active application is unchanged.

## Automated tests
Run `python tests/data_audit.py` for embedded-data regression. Run with `--source` to independently verify the raw Maddison mirror bytes and reproduce the panel. Install Playwright 1.51.0 and the respective browsers to run `python tests/browser_smoke.py --engine chromium` or `--engine webkit`. The workflow runs these checks on pushes and PRs; manual dispatch can enable source verification. Initial CI execution is not yet certified. Linux WebKit is a useful engine check, not certification of physical iOS Safari.

## Remaining gates
- Official WDI, WEO and UN demographic data reconciliation (see ATLAS-RELEASE-RC2.md).
- Independent raw-byte source check and original source import.
- Successful new CI runs, comprehensive accessibility review, real Safari/iOS and online source import.
- Private deployment with access control verified before publication. No deployment configured in this change.
- Final release/tag only after documented gates pass.

No public deployment, license selection, or repository visibility change.
