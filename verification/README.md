# Publisher reconciliation

This separate read-only workflow compares the frozen release with direct publisher endpoints. It records source URL, retrieval timestamp, SHA-256 and field-level differences. It never changes application inputs. A failed comparison or unavailable source is not a pass.

- WDI: direct World Bank API, with nonaggregate metadata; rounded top-50 ranks and magnitudes.
- IMF: live DataMapper PPPGDP and NGDPD, 2026/2031. Live results are not evidence of the exact October 2026 vintage unless that vintage can be independently established. The archived October workbook remains required.
- UN: WPP 2024 medium-variant original bulk CSV endpoints, July population totals and 15–64 age groups. The comparison allows only published rounding tolerances; adjusted working-age observations may differ. No silent replacement.

Artifacts are kept for seven days in the private repository Actions run. The original Atlas sources and all release gates remain intact.