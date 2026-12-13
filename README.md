# The Economic Atlas

An interactive, visual-first observatory of the changing distribution of economic resources, 1951–2025, with conditional scenarios to 2050 and evidence on geopolitical power.

**Current status: Visual RC2 — release candidate, not production-ready v1.0.**

## Run locally

Open `index.html` in a modern browser, or serve this repository as a static site. The application embeds its principal data and research modules; remote source-import functions may require internet access. No build step is required.

For a private device test, download the `economic-atlas-private-preview` artifact from a successful [Atlas release checks run](https://github.com/MusicOfScience/economic-atlas/actions). The [device acceptance checklist](docs/DEVICE-ACCEPTANCE.md) includes Mac and local iPhone testing. The preview is not a public deployment or v1.0 certification.

## Scope

- Historical annual top-50 GDP rankings and magnitudes, 1951–2025.
- Contemporary nominal and purchasing-power-parity comparisons.
- Adjustable conditional economic scenarios to 2050.
- Separate financial, technological, institutional, military and supply-chain indicators, not a composite geopolitical power score.
- Research evidence, source descriptions and supporting tables.

## Data interpretation

The 1951–2022 Maddison series uses constant 2011 international dollars and reconstructed territories; 2023–2025 World Bank-derived observations use current international dollars and different coverage. These are not a seamless monetary series. Contemporary GDP values are reconciled to the supplied October 2026 IMF CSV: 572 requested-year values, 8 confirmed 2025 fallbacks and 5 confirmed missing 2031 values. Conditional scenario assumptions are not forecasts. See verification/imf-csv-provenance.json. Conditional scenarios are not calibrated forecasts. Missing observations are not zero.

## v1.0 acceptance gates

- Independent source and calculation reconciliation.
- Release-wide regression testing, including actual data imports and exports, keyboard accessibility and Safari/WebKit compatibility.
- Versioned source manifest and final release documentation.

Feature freeze remains in effect. Research extensions are deferred until after release.

## Repository

Private development repository. No public deployment or software license is implied by this initial commit.
