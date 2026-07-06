# waverate ASO proposal — 2026-07-02 (keyword-replacement cycle per docs/algorythm.md)

Scored per docs/algorythm.md: Score = Popularity*2 - Difficulty*0.8 + Relevance*10 + Intent*10 + CombinationValue*8 + RankSignal (Applyra traffic normalized *0.35 to the doc's 10-35 popularity band). Keep >=70, test 50-69, replace <50; ranked winners protected; <=30% of the field replaced per cycle.

Data: Sonar live ranks (12 tracked storefronts) + Applyra tracked metrics, autocomplete and keyword inspections (all 19 locales). Appfigures rank feed down (400 granularity); Sonar competitor scan skipped (daily quota). 7 new storefront locales (it, pl, tr, vi, th, id, zh-Hant) get initial metadata from discovery.

| Locale | Title/Sub | Keywords | Replaced | Rationale |
|---|---|---|---|---|
| en-US | 28/30 · 30/30 | 99/100 OK | out: calc, money, trip, vacation | replaced 4/19 (21%): **calc** (28), **money** (36), **trip** (48), **vacation** … |
| en-CA | 29/30 · 29/30 | 97/100 OK | out: vacation, trip, money, calc | replaced 4/17 (24%): **vacation** (38), **trip** (~40), **money** (~35), **calc*… |
| es-ES | 30/30 · 29/30 | 98/100 OK | out: viaje, real, peso | replaced 3/15 (20%): **viaje** (d74, score ~30), **real** (d70 — 'real' traffic … |
| es-MX | 30/30 · 28/30 | 100/100 OK | out: viaje, monedas | replaced 2/14 (14%): **viaje** (d80, score ~28) and **monedas** (KEI 0.48 modera… |
| de-DE | 25/30 · 28/30 | 97/100 OK | out: preise | replaced **preise** (score ≈17: relevance 1, intent 1, unranked, KEI 1.1 measure… |
| fr-FR | 23/30 · 30/30 | 96/100 OK | out: billet, cours, vacances | replaced 3/13 (23%): **billet** (relevance 1, KEI 1.25 measured), **cours** (d87… |
| fr-CA | 27/30 · 29/30 | 88/100 OK | out: billet, argent, vacances | replaced 3/13 (23%): **billet** (d69, relevance 1 — banknote/ticket ambiguity), … |
| pt-BR | 29/30 · 25/30 | 100/100 OK | out: viagem, turismo, peso | replaced 3/16 (19%): **viagem** (KEI 0.81, d68), **turismo** (0.98, d59), **peso… |
| ru | 25/30 · 30/30 | 96/100 OK | out: converter, история | replaced 2/16 (13%): **converter** (latin word in RU store, score ~49, KEI 1.17 … |
| ja | 20/30 · 17/30 | 81/100 OK | out: 旅行, グラフ | replaced 2/20 (10%): **旅行** (d81/t100, score ~41 — broad travel, §7 high-pop/hig… |
| ko | 16/30 · 17/30 | 71/100 OK | out: 해외 | replaced 1/20 (5%): **해외** (score ~30: d67, unranked, KEI 0.84 — 해외결제 carries th… |
| zh-Hans | 14/30 · 16/30 | 91/100 OK | out: 旅游 | replaced 1/23 (4%): **旅游** (d80/t96, score ~39 — broad travel; 出国换汇 #6 already o… |
| zh-Hant | 15/30 · 14/30 | 55/100 OK | out: — | **匯率查詢** KEI 2.27 (d30/t68) and **貨幣轉換** 1.72 (t100) — top TW opportunities… |
| th | 25/30 · 26/30 | 72/100 OK | out: — | **เรทเงิน** KEI 1.94 (d35/t68) and **แลกเงิน** 1.78 (d37/t66) — top measured TH … |
| tr | 24/30 · 29/30 | 74/100 OK | out: — | **lira** KEI 2.4 (d35/t84), **euro** 1.79 (t100), **sterlin** 1.62 (d45/t73) — t… |
| id | 24/30 · 29/30 | 61/100 OK | out: — | **dolar** KEI 1.55 (d47/t73) top single; rupiah/ringgit/baht/won/yen regional cu… |
| pl | 21/30 · 29/30 | 62/100 OK | out: — | **funt** KEI 2.9 (d29/t84) and **frank** 2.15 (d39/t84) are the standout PL oppo… |
| vi | 25/30 · 28/30 | 49/100 OK | out: — | **tỷ giá usd** KEI 2.86 (d21/t60) — title's 'tỷ giá' + keyword 'usd' form the ph… |
| it | 23/30 · 28/30 | 83/100 OK | out: — | initial set built from Applyra IT discovery: **euro** KEI 1.67 (t100), **sterlin… |

Per-locale detail + reasoning traces in this folder. Leak check: leak_warnings.md
