# Private device acceptance — Economic Atlas

This is a release candidate, not a certified v1.0 release. The archive contains only the standalone application, this checklist and a manifest identifying the exact tested commit and app hash. The GitHub Actions artifact is available to authenticated repository users; it is not a public site.

## Mac

Download and extract the preview ZIP. Open index.html in Safari or Chrome. If the browser will not execute the local file correctly, use the local HTTP method below. Core charts and embedded data need no internet; online source imports do.

## iPhone on a trusted home network

For a local-only test, first extract the preview into a folder containing only the three preview files. On the Mac, open Terminal in that folder. If Python 3 is installed, run:

    python3 -m http.server 8765 --bind YOUR_MAC_LOCAL_IP

Replace YOUR_MAC_LOCAL_IP with the Mac's actual local network IP address (System Settings > Wi-Fi > Details > TCP/IP). On the iPhone connected to the same Wi-Fi, open Safari at http://YOUR_MAC_LOCAL_IP:8765/index.html. This server has no password or TLS; only use a trusted private network, do not expose or forward the port, and stop it with Control-C immediately after testing. Never serve the full repository this way. This is not the permanent protected hosting solution. Do not enable public sharing.

## Acceptance checklist

Record device, OS/browser version, commit from manifest.json, date, pass/fail and any problems. Use the actual physical iPhone for the mobile items. A Linux WebKit viewport test does not substitute for it.

- [ ] Opens with the chart visible and no horizontal page overflow; navigation works.
- [ ] Historical year control moves between 1951, 2022 and 2025; labels distinguish the source break.
- [ ] Select a country and switch Rank, Real GDP and Top-50 share. The selected country, values and chart agree.
- [ ] Scenario controls respond to growth and momentum assumptions; no probability or certainty is implied.
- [ ] Select an economy in geopolitical comparisons; research archive opens and closes.
- [ ] Rotate device, zoom to 200%, check labels and touch targets; no essential controls lost.
- [ ] With VoiceOver, check headings, links, selected-state announcements, labels for sliders and chart descriptions. Chart values must be obtainable from accessible text or data tables.
- [ ] On Mac, Tab/Shift-Tab through navigation and controls; focus remains visible and moves logically; scrollable research tables can be reached.
- [ ] With reduced motion enabled, ensure animations can be stopped and no unexpected motion interferes.
- [ ] Import the pinned Maddison CSV in the research archive; verify data and export work. An invalid CSV must leave previously loaded values intact.
- [ ] Optional online source controls: confirm successful retrieval where endpoint permits; record blocked endpoints and verify previous data survives failure.

Do not mark failed or unperformed items as passed. A successful checklist is evidence of tested behaviour, not a blanket WCAG certification. IMF workbook verification and production access protection remain separate requirements. No public hosting has been configured.
