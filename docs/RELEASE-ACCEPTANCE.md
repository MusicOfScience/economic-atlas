# Release acceptance status — 13 December 2026

Feature freeze. Active application: Visual RC2. No new scientific modules.

## Verified during repository audit
- All 3,750 historical CSV rows match the embedded story data.
- Fresh retrieval of Maddison blob 20f183dfe47ab9205a3d21c0356b42514277ece1: all 11,460 qualifying source rows; all 3,600 top-50 GDP values, ranks and coverage counts match the committed CSV. This was recalculated in the connected environment, not an independent local Python run.
- Fresh retrieval of WDI mirror blob fd2ead1af4f58f01c11e0e673156ebccf6514ba8: all 150 top-50 rankings and rounded GDP values match. Coverage: 197, 195 and 185 positive nonaggregate economy observations in 2023, 2024 and 2025. Official WDI extract remains outstanding.
- The active application is unchanged (Git blob ed5d3ed8a9d238bf99fda4ad0bf0fc48b8ab6422). A local run on those exact bytes passed offline Chromium regression at 1440×1000 and 390×844, exercising all 75 years, top-50 toggle, keyboard year navigation, rank/GDP/share views, country selection, nominal/PPP view, three future scenario rules, geopolitical view and archive; no page errors or horizontal overflow. Annual changes were dispatched programmatically for speed. No local WebKit executable was available.

## Automated tests
Run `python tests/data_audit.py` for embedded-data regression. Run with `--source` to independently verify the raw Maddison mirror bytes and reproduce the panel. Install Playwright 1.51.0 and the respective browsers to run `python tests/browser_smoke.py --engine chromium` or `--engine webkit`. The workflow runs these checks on relevant pushes and PRs and on manual dispatch. Raw-source checks are now mandatory, and the verified Maddison file is passed to browser jobs via a one-day private Actions artifact. CI run [49077297826](https://github.com/MusicOfScience/economic-atlas/actions/runs/49077297826) passed all three jobs, including Chromium and WebKit at both 1440×1000 and 390×844; confirmed from job logs. The next workflow revision requires raw-byte verification of both historical mirrors and full browser CSV import/export on each engine. In run [49077523454](https://github.com/MusicOfScience/economic-atlas/actions/runs/49077523454), the data job passed: both raw Git blob hashes matched, and 3,600 Maddison plus 150 WDI ranks and magnitudes were independently reproduced in Python. Chromium passed both full import/export tests (3,600 value comparisons and 11,460-row export per viewport); WebKit timed out waiting for the full CSV import. The prior WebKit visual-only tests remain valid. A follow-up patch adds a FileReader fallback for the mirror importer and runs browser tests on a normal loopback HTTP origin with external requests blocked; explicit failure diagnostics added. Awaiting confirmation. Linux WebKit is a useful engine check, not certification of physical iOS Safari.

## Remaining gates
- Official WDI, WEO and UN demographic data reconciliation (see ATLAS-RELEASE-RC2.md).
- Raw-byte source audit passed for both pinned historical mirrors; full browser import/export passed Chromium, WebKit failed and is under retest.
- Cross-engine smoke tests passed; expanded raw-source import/export tests passed Chromium but WebKit requires a successful retest. Comprehensive accessibility review, real Safari/iOS and online source import remain open.
- Private deployment with access control verified before publication. No deployment configured in this change. A Netlify project search returned no matching site; an explicitly private new target and verified access controls are required before any upload. A private GitHub repository alone does not protect a hosted website.
- Final release/tag only after documented gates pass.

No public deployment, license selection, or repository visibility change.
