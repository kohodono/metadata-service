# Baseline snapshot — 2026-07-03 (pre-upload)

Captured after the three post-run keyword passes (intent-rebalance → final-polish → cross-locale dedupe), BEFORE uploading metadata to ASC. This is the 'before' picture for the 14-day measurement cycle.

## App Analytics (ASC)

- API status: **blocked** — both ASC keys (currency-converter Marketing key and aso-service analytics key) get 403 on `analyticsReportRequests`; creating the one-time ONGOING report request requires an **Admin** role key. `analytics_baseline.json` is written but has empty metrics with the error recorded.
- Fix: issue an Admin API key once, run `collect_asc_analytics_snapshot(ensure_report_request=True)` (or `aso analytics init`) one time; subsequent runs can read the ongoing reports.
- Manual reference point (App Analytics UI, period ending 2026-07-01): impressions 2.15K, product page views 95, first-time downloads 38, redownloads 2, conversion 2.2% daily avg, updates 19, proceeds $4, IAP 7, D7 download-to-paid 2.63%, D35 5%. Earlier point (~2026-06-09): impressions 1.27K, page views 69, downloads 27, CVR 2.71%. Use directionally; the ONE_TIME_SNAPSHOT report request will backfill exact daily history via API once initialized with an Admin key.

## Keyword rank baseline (Sonar live + Applyra protection data)

Per-term baseline lives in each locale JSON under `measurement.terms` (rank/kei/traffic/difficulty per term, roles retained/removed/added vs the FINAL proposed field). Summary:

| locale | terms | retained | removed | added | ranked now | ranked terms (rank) |
|---|---|---|---|---|---|---|
| de-DE | 16 | 13 | 1 | 2 | 1 | rubel (#34) |
| en-CA | 25 | 9 | 8 | 8 | 1 | inr (#131) |
| en-US | 25 | 13 | 6 | 6 | 0 | — |
| es-ES | 17 | 12 | 3 | 2 | 1 | cotizacion (#126) |
| es-MX | 18 | 10 | 4 | 4 | 1 | cuesta (#77) |
| fr-CA | 18 | 7 | 6 | 5 | 0 | — |
| fr-FR | 17 | 10 | 3 | 4 | 0 | — |
| id | 16 | 0 | 0 | 16 | 0 | — |
| it | 13 | 0 | 0 | 13 | 0 | — |
| ja | 21 | 18 | 2 | 1 | 3 | 外貨換算 (#43), 通貨コンバータ (#83), ユーロ円 (#91) |
| ko | 20 | 18 | 2 | 0 | 8 | 위안 (#63), 해외결제 (#25), 원달러 (#35), 달러원 (#33), jpy (#131), 환전수수료 (#7), 호주달러 (#10), 캐나다달러 (#4) |
| pl | 15 | 0 | 0 | 15 | 0 | — |
| pt-BR | 20 | 13 | 3 | 4 | 0 | — |
| ru | 19 | 14 | 2 | 3 | 8 | рубль (#89), тенге (#23), лира (#4), иена (#57), юань (#7), бат (#21), франк (#97), фунт (#22) |
| th | 16 | 0 | 0 | 16 | 0 | — |
| tr | 18 | 0 | 0 | 18 | 0 | — |
| vi | 14 | 0 | 0 | 14 | 0 | — |
| zh-Hant | 22 | 0 | 0 | 22 | 0 | — |
| zh-Hans | 26 | 21 | 2 | 3 | 8 | 出国换汇 (#6), 日元 (#123), 英镑 (#156), 港元 (#54), 多币种 (#100), 澳元 (#18), 印度卢比 (#4), 离线汇率 (#49) |

Ranked-app search terms known from run research (sonar_ranked): en-US 'waverate' #3, brand phrase #1; es-MX 'waverate: dólar hoy y divisas' #1, 'cuesta' #77, 'tipo de cambio' #116, 'cotización' #171; en-CA/fr-CA 'inr' #131 (CA storefront).

## Source availability at capture time

- Sonar: OK (live ranks per storefront; daily quota reset)
- Applyra: OK (protection/tracked data; 102 inspections today across passes)
- Appfigures ranked terms: unavailable — `GET /aso -> 400 Granularity not allowed for account` (plan limitation, same as morning run)
- ASC Analytics API: 403 (key permissions, see above)

## Next steps per algorithm

1. Upload proposed metadata to ASC (manual, App Store Connect).
2. `aso mark-applied --app waverate --run 2026-07-02` — verifies ASC == proposal via GET, flips lifecycle to applied, re-freshes baseline at the applied moment.
3. Earliest check 2026-07-10, recommended `aso measure` on **2026-07-17** (observation_days=14) → writes measurement_after / analytics_after + report.
