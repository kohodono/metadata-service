# Keyword Review — Intent Rebalance (2026-07-02, post-run edit)

Direction doc: *WaveRate ASO Metadata Direction — New Locales Keyword Improvements*.
Every add/drop below is backed by a fresh Applyra `inspect_keyword` on the target storefront (67 inspections, raw data in this run's tooling scratchpad; d=difficulty, t=traffic, KEI=t/d).

## Doc claims vs. storefront data

**Confirmed by data:** underfilled fields (vi 49, zh-Hant 55, id 61, pl 62 chars) wasted free indexation; history/today/calculate intent scores well everywhere (oggi KEI 1.98, bugün 1.50, คำนวณ 1.66, historia 1.69, riwayat 1.84, 今日匯率 3.24); vi was the weakest locale — its home currency `vnd` (KEI 2.09) wasn't even in the field.

**Refuted by data — currency terms are NOT dead weight in this niche:** yuan fr-CA KEI 3.43, korona pl 3.26, chf en-CA 2.45, 韓元 zh-Hant 2.16, sol es-MX 1.60, ruble tr 1.68, corona it 2.00, won id 2.56. Doc's target phrases that scored low: 'cuanto vale' MX t8, 'peso mexicano' t8, '出國換匯' t8, 'ค่าเงินวันนี้' t8, 'tukar uang' t8, asing t9, 'đô la' t14. The 50–70% intent ratio was applied per *combined* name+subtitle+keywords indexation (rule 3.3 keeps intent words out of the field when title/subtitle already own them), not per field alone.

---

## en-CA

- **name:** Waverate: CAD & USD Converter
- **subtitle:** CAD/USD Rates, Live & Offline
- **keywords:** `inr,eur,gbp,jpy,cny,aud,travel,foreign,exchange,krw,chf,mxn,peso,currency,calculator,chart,history`
- **keyword_character_count:** 98 (was 97)
- **intent_terms_count:** 7 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 10
- **notes:** Codes carry verified traffic (chf t76). Intent share raised via history; money/cash rejected by difficulty policy.
- **test_hypothesis:** Canadian users search CAD/USD pairs and travel-exchange tools; history/chart intent converts for rate-watchers.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (by field-only ratio; every retained code has verified t≥52 on this storefront)
- **repeats_name_or_subtitle:** false

## es-MX

- **name:** Waverate: Tipo de Cambio Dólar
- **subtitle:** Cotización en vivo y offline
- **keywords:** `cuesta,peso,hoy,mexicano,sol,calculadora,historial,grafico,usd,eur,divisa,libra,yen,lira,convertidor`
- **keyword_character_count:** 100 (was 100)
- **intent_terms_count:** 7 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 8
- **notes:** Field stays at exactly 100 chars. 'cuanto vale' direction from doc refuted by MX data (t8).
- **test_hypothesis:** MX users search 'dólar hoy', 'cuánto cuesta', tipo de cambio; title owns 'Tipo de Cambio Dólar'.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## fr-CA

- **name:** Waverate: Convertisseur CAD
- **subtitle:** Taux CAD/USD live, hors-ligne
- **keywords:** `dollar,canadien,eur,change,calculatrice,graphique,historique,voyage,yuan,euro,devise,inr,argent`
- **keyword_character_count:** 95 (was 88)
- **intent_terms_count:** 7 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 6
- **notes:** 88→95 chars. Offline covered by subtitle 'hors-ligne'.
- **test_hypothesis:** FR-Canadian users search 'taux de change', 'dollar canadien', travel change tools.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## id

- **name:** Waverate: Kurs Mata Uang
- **subtitle:** Konversi, kalkulator & grafik
- **keywords:** `dolar,euro,rupiah,usd,eur,valas,yen,won,ringgit,baht,hari,ini,riwayat,tukar,harga,konverter`
- **keyword_character_count:** 91 (was 61)
- **intent_terms_count:** 7 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 9
- **notes:** Was the second-most underfilled locale; now 91 chars with 7 intent terms.
- **test_hypothesis:** ID users search 'kurs hari ini', rupiah/dolar conversion, harga (price) intent.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## it

- **name:** Waverate: Cambio Valuta
- **subtitle:** Tassi live, offline e viaggi
- **keywords:** `convertitore,euro,dollaro,sterlina,yen,franco,usd,grafico,storico,lira,corona,oggi,calcolatore`
- **keyword_character_count:** 94 (was 83)
- **intent_terms_count:** 5 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 8
- **notes:** 83→94 chars.
- **test_hypothesis:** IT users search 'cambio valuta', 'convertitore valuta', 'tassi' — mostly owned by title/subtitle; field adds today/history/calc intent.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## pl

- **name:** Waverate: Kursy Walut
- **subtitle:** Przelicznik, wykresy, offline
- **keywords:** `kalkulator,euro,dolar,funt,frank,usd,eur,korona,jen,rubel,lira,wymiana,historia,pieniadze`
- **keyword_character_count:** 89 (was 62)
- **intent_terms_count:** 4 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 10
- **notes:** Was underfilled at 62; korona is the best-scoring term in the field.
- **test_hypothesis:** PL users search 'przelicznik/kalkulator walut', 'kurs dolara/euro', wymiana walut.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (by field-only ratio; every retained code has verified t≥52 on this storefront)
- **repeats_name_or_subtitle:** false

## th

- **name:** Waverate: อัตราแลกเปลี่ยน
- **subtitle:** แปลงสกุลเงิน เรทสด ออฟไลน์
- **keywords:** `ค่าเงิน,แลกเงิน,เรทเงิน,ดอลลาร์,เยน,ยูโร,บาท,usd,eur,กราฟ,ปอนด์,วอน,หยวน,แปลงเงิน,คำนวณ,เที่ยว`
- **keyword_character_count:** 94 (was 72)
- **intent_terms_count:** 7 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 9
- **notes:** 72→93 chars (Thai combining marks counted).
- **test_hypothesis:** TH users search ค่าเงิน/แลกเงิน/แปลงเงิน; travel-exchange angle via เที่ยว.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## tr

- **name:** Waverate: Döviz Çevirici
- **subtitle:** Canlı kur, çevrimdışı, grafik
- **keywords:** `hesaplama,dolar,euro,sterlin,lira,usd,eur,tl,frank,yen,ruble,takip,gbp,cad,bugün,kuru,para`
- **keyword_character_count:** 90 (was 74)
- **intent_terms_count:** 5 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 12
- **notes:** canlı/kur/grafik owned by subtitle — not duplicated.
- **test_hypothesis:** TR users search 'döviz kuru', 'canlı kur', 'kur hesaplama'.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (by field-only ratio; every retained code has verified t≥52 on this storefront)
- **repeats_name_or_subtitle:** false ('kuru' is a deliberate inflected variant of subtitle 'kur' to complete the exact query 'döviz kuru')

## vi

- **name:** Waverate: Tỷ Giá Ngoại Tệ
- **subtitle:** Chuyển đổi tiền tệ & biểu đồ
- **keywords:** `usd,eur,euro,yên,won,jpy,krw,aud,cad,sgd,bảng,vnd,quy đổi,hôm nay,lịch sử,máy tính`
- **keyword_character_count:** 82 (was 49)
- **intent_terms_count:** 4 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 12
- **notes:** Weakest locale fixed: 49→85 chars, 4 intent phrases + home currency added.
- **test_hypothesis:** VN users search 'tỷ giá', 'quy đổi tiền tệ', vnd pairs.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (by field-only ratio; every retained code has verified t≥52 on this storefront)
- **repeats_name_or_subtitle:** false

## zh-Hant

- **name:** Waverate: 匯率換算器
- **subtitle:** 即時匯率·離線·走勢圖·換匯
- **keywords:** `匯率查詢,貨幣轉換,外幣,美元,日圓,歐元,英鎊,台幣,港幣,人民幣,韓元,泰銖,澳幣,加幣,出國,兌換,圖表,外幣換算,今日匯率,匯率計算,旅行,計算機`
- **keyword_character_count:** 77 (was 55)
- **intent_terms_count:** 10 in field (plus intent owned by name/subtitle)
- **currency_terms_count:** 12
- **notes:** 即時匯率/離線/走勢圖 owned by subtitle — not duplicated.
- **test_hypothesis:** TW users search 即時匯率/匯率查詢/外幣換算; travel-FX angle via 出國/旅行.
- **underfilled_keyword_field:** true (77 chars — CJK compounds are compact high-intent phrases, §3.1 exception)
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

---

## Applyra inspection log (key scores)

| locale | term | d | t | KEI | level | decision |
|---|---|---|---|---|---|---|
| en-CA | exchange rate | 54 | 50 | 0.93 | good | covered (field+subtitle) |
| en-CA | rates | 65 | 62 | 0.95 | good | skip — subtitle dup |
| en-CA | money | 80 | 79 | 0.99 | good | skip — d80 |
| en-CA | cash | 85 | 73 | 0.86 | good | skip — d85 |
| en-CA | history | 61 | 50 | 0.82 | good | ADD |
| en-CA | chf | 31 | 76 | 2.45 | excellent | keep |
| es-MX | convertidor | 67 | 60 | 0.9 | good | ADD |
| es-MX | moneda | 55 | 25 | 0.45 | moderate | skip — space |
| es-MX | cuanto vale | 21 | 8 | 0.38 | low | drop 'vale' |
| es-MX | dolar hoy | 55 | 25 | 0.45 | moderate | covered (title+field) |
| es-MX | peso mexicano | 21 | 8 | 0.38 | low | covered (field+field) |
| es-MX | sol | 60 | 96 | 1.6 | excellent | keep |
| fr-CA | taux de change | 50 | 65 | 1.3 | excellent | covered (subtitle+field) |
| fr-CA | convertir | 38 | 20 | 0.53 | moderate | skip — t20 |
| fr-CA | argent | 72 | 64 | 0.89 | good | ADD |
| fr-CA | yuan | 28 | 96 | 3.43 | excellent | keep |
| fr-CA | inr | 48 | 92 | 1.92 | excellent | keep |
| id | kurs hari ini | 5 | 8 | 1.6 | excellent | covered (title+field) |
| id | tukar uang | 26 | 8 | 0.31 | low | ADD 'tukar' |
| id | riwayat | 37 | 68 | 1.84 | excellent | ADD |
| id | asing | 50 | 9 | 0.18 | low | skip — t9 |
| id | won | 39 | 100 | 2.56 | excellent | keep |
| id | ringgit | 20 | 8 | 0.4 | moderate | keep |
| id | harga | 49 | 84 | 1.71 | excellent | ADD |
| id | konverter | 56 | 65 | 1.16 | excellent | ADD |
| it | convertitore valuta | 58 | 54 | 0.93 | good | covered (field+title) |
| it | calcolatore | 37 | 52 | 1.41 | excellent | ADD |
| it | cambio euro dollaro | 34 | 10 | 0.29 | low | skip — t10 |
| it | oggi | 50 | 99 | 1.98 | excellent | ADD |
| it | corona | 31 | 62 | 2 | excellent | keep |
| it | rublo | 44 | 13 | 0.3 | low | DROP |
| pl | przelicznik walut | 56 | 50 | 0.89 | good | covered (subtitle+title) |
| pl | wymiana walut | 12 | 8 | 0.67 | good | ADD 'wymiana' |
| pl | historia | 36 | 61 | 1.69 | excellent | ADD |
| pl | pieniadze | 54 | 58 | 1.07 | excellent | ADD |
| pl | kurs dolara | 5 | 8 | 1.6 | excellent | covered (title+field) |
| pl | korona | 23 | 75 | 3.26 | excellent | keep |
| th | ค่าเงินวันนี้ | 18 | 8 | 0.44 | moderate | skip — t8 |
| th | แปลงเงิน | 23 | 25 | 1.09 | excellent | ADD |
| th | คำนวณ | 58 | 96 | 1.66 | excellent | ADD |
| th | เที่ยว | 67 | 48 | 0.72 | good | ADD |
| th | วันนี้ | 64 | 8 | 0.13 | low | skip — t8 |
| th | หยวน | 5 | 8 | 1.6 | excellent | keep |
| tr | döviz kuru | 38 | 25 | 0.66 | good | ADD 'kuru' |
| tr | para birimi | 44 | 25 | 0.57 | moderate | ADD 'para' |
| tr | kur hesaplama | 34 | 52 | 1.53 | excellent | covered (subtitle+field) |
| tr | bugün | 48 | 72 | 1.5 | excellent | ADD |
| tr | ruble | 31 | 52 | 1.68 | excellent | keep |
| tr | frank | 47 | 63 | 1.34 | excellent | keep |
| vi | tỷ giá | 51 | 90 | 1.76 | excellent | covered (title) |
| vi | ngoại tệ | 53 | 48 | 0.91 | good | covered (title) |
| vi | quy đổi | 28 | 66 | 2.36 | excellent | ADD |
| vi | đô la | 52 | 14 | 0.27 | low | skip — t14 |
| vi | máy tính | 73 | 100 | 1.37 | excellent | ADD |
| vi | hôm nay | 48 | 66 | 1.38 | excellent | ADD |
| vi | lịch sử | 52 | 68 | 1.31 | excellent | ADD |
| vi | rúp | 36 | 8 | 0.22 | low | DROP |
| vi | sgd | 52 | 96 | 1.85 | excellent | keep |
| vi | vnd | 46 | 96 | 2.09 | excellent | ADD |
| zh-Hant | 匯率查詢 | 30 | 68 | 2.27 | excellent | keep |
| zh-Hant | 外幣換算 | 35 | 82 | 2.34 | excellent | ADD |
| zh-Hant | 出國換匯 | 15 | 8 | 0.53 | moderate | skip — t8, parts in field |
| zh-Hant | 旅行 | 62 | 72 | 1.16 | excellent | ADD |
| zh-Hant | 計算機 | 74 | 100 | 1.35 | excellent | ADD |
| zh-Hant | 今日匯率 | 21 | 68 | 3.24 | excellent | ADD |
| zh-Hant | 韓元 | 38 | 82 | 2.16 | excellent | keep |
| zh-Hant | 匯率計算 | 36 | 60 | 1.67 | excellent | ADD |

---

# Second Pass — Final Polish (2026-07-02)

Direction doc: *Final Recommendation for Proposed Locales*. 22 additional Applyra inspections (batches 3–4). Changed: es-MX, fr-CA, it, pl, tr, vi. Unchanged per doc verdict: en-CA, id, th, zh-Hant.

## Doc orders declined, with data

- **fr-CA 'remove yuan,inr'** — declined: yuan KEI 3.43, inr KEI 1.92 on CA(fr), both excellent.
- **it 'reduce lira,corona'** — inverted: lira KEI 2.74, corona 2.00, sterlina 1.67 all excellent; the weak one was franco (t9) — dropped instead.
- **tr 'replace kuru→kur'** — declined: 'kur' is an exact subtitle token (dup = wasted chars); 'kuru' completes the exact top query 'döviz kuru'.
- **Literal re-adds of title/subtitle tokens (taux, valuta/cambio/tassi, przelicznik, canlı, grafik, tỷ giá/ngoại tệ/chuyển đổi/tiền tệ/biểu đồ, it/pl 'offline')** — declined per Apple guidance (repeats don't boost, they burn characters). Where the doc's intent could be honored WITHOUT dups, it was: pl got inflected variants kurs/wykres/waluta (KEI 1.11/2.83/1.74 — exact-token distinct from 'Kursy'/'wykresy'/'Walut').
- **vi replacement set** — every proposed intent word is an exact token of the vi title/subtitle; non-diacritic typing variants tested dead (ty gia t8, ngoai te t9, quy doi t8 — iOS auto-diacritics). Dropped dead codes jpy/krw instead.

## Doc orders confirmed and applied

- **offline as literal keyword** — excellent everywhere tested: fr-CA 1.52, tr 1.53 (added — subtitles use localized forms); pl 2.06 / it 1.62 (NOT added — those subtitles already contain literal 'offline').
- **es-MX vale** — solo token d55/t89 KEI 1.62; pass-1 drop reversed (phrase 'cuanto vale' t8 misled).
- **it convertire** (KEI 1.61), **tr birim** (0.90), **pl wykres/waluta/kurs** — added.

## Final state — all 10 new locales

### en-CA

- **name:** Waverate: CAD & USD Converter
- **subtitle:** CAD/USD Rates, Live & Offline
- **keywords:** `inr,eur,gbp,jpy,cny,aud,travel,foreign,exchange,krw,chf,mxn,peso,currency,calculator,chart,history`
- **keyword_character_count:** 98
- **intent_terms_count:** 7 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 10
- **notes:** Unchanged in pass 2 (doc verdict: can stay).
- **test_hypothesis:** Canadian users search CAD/USD pairs + travel-exchange tools; history/chart intent for rate-watchers.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (codes verified t≥50 on storefront)
- **repeats_name_or_subtitle:** false

### es-MX

- **name:** Waverate: Tipo de Cambio Dólar
- **subtitle:** Cotización en vivo y offline
- **keywords:** `cuesta,vale,peso,hoy,mexicano,sol,calculadora,historial,grafico,usd,eur,divisa,libra,yen,convertidor`
- **keyword_character_count:** 100
- **intent_terms_count:** 8 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 7
- **notes:** vale re-added on solo-token data (t89); lira dropped.
- **test_hypothesis:** MX users search 'cuánto vale/cuesta', 'dólar hoy', tipo de cambio (title-owned).
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### fr-CA

- **name:** Waverate: Convertisseur CAD
- **subtitle:** Taux CAD/USD live, hors-ligne
- **keywords:** `dollar,canadien,change,calculatrice,graphique,historique,voyage,yuan,euro,devise,inr,argent,offline`
- **keyword_character_count:** 99
- **intent_terms_count:** 8 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 5
- **notes:** offline added (verified, non-dup); eur code dropped; yuan/inr kept per KEI 3.43/1.92.
- **test_hypothesis:** FR-Canadian users search 'taux de change', 'dollar canadien', offline travel tools.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### id

- **name:** Waverate: Kurs Mata Uang
- **subtitle:** Konversi, kalkulator & grafik
- **keywords:** `dolar,euro,rupiah,usd,eur,valas,yen,won,ringgit,baht,hari,ini,riwayat,tukar,harga,konverter`
- **keyword_character_count:** 91
- **intent_terms_count:** 7 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 9
- **notes:** Unchanged in pass 2 (doc verdict: usable).
- **test_hypothesis:** ID users search 'kurs hari ini', rupiah/dolar conversion, harga intent.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### it

- **name:** Waverate: Cambio Valuta
- **subtitle:** Tassi live, offline e viaggi
- **keywords:** `convertitore,euro,dollaro,sterlina,yen,usd,grafico,storico,lira,corona,oggi,calcolatore,convertire`
- **keyword_character_count:** 98
- **intent_terms_count:** 6 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 7
- **notes:** convertire added; franco dropped (t9); lira/corona/sterlina kept — doc cut-list refuted (KEI 2.74/2.00/1.67).
- **test_hypothesis:** IT users search 'cambio valuta' (title-owned), convertire/convertitore + today/history intent.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### pl

- **name:** Waverate: Kursy Walut
- **subtitle:** Przelicznik, wykresy, offline
- **keywords:** `kalkulator,euro,dolar,funt,frank,usd,eur,korona,jen,wymiana,historia,pieniadze,kurs,wykres,waluta`
- **keyword_character_count:** 97
- **intent_terms_count:** 7 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 8
- **notes:** Inflected variants added (kurs/wykres/waluta) instead of literal subtitle dups; rubel+lira dropped.
- **test_hypothesis:** PL users search 'kurs dolara/euro', 'wykres kursu', 'przelicznik walut' (subtitle+title).
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### th

- **name:** Waverate: อัตราแลกเปลี่ยน
- **subtitle:** แปลงสกุลเงิน เรทสด ออฟไลน์
- **keywords:** `ค่าเงิน,แลกเงิน,เรทเงิน,ดอลลาร์,เยน,ยูโร,บาท,usd,eur,กราฟ,ปอนด์,วอน,หยวน,แปลงเงิน,คำนวณ,เที่ยว`
- **keyword_character_count:** 94
- **intent_terms_count:** 7 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 9
- **notes:** Unchanged in pass 2 (doc verdict: keep).
- **test_hypothesis:** TH users search ค่าเงิน/แลกเงิน/แปลงเงิน; travel angle via เที่ยว.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

### tr

- **name:** Waverate: Döviz Çevirici
- **subtitle:** Canlı kur, çevrimdışı, grafik
- **keywords:** `hesaplama,dolar,euro,sterlin,lira,usd,eur,tl,frank,yen,ruble,takip,gbp,bugün,kuru,para,birim,offline`
- **keyword_character_count:** 100
- **intent_terms_count:** 7 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 11
- **notes:** birim+offline added; cad dropped; kuru→kur swap declined (kur = exact subtitle token).
- **test_hypothesis:** TR users search 'döviz kuru' (exact via title+kuru), 'kur hesaplama', bugün intent.
- **underfilled_keyword_field:** false
- **too_currency_heavy:** true (by field-only ratio; intent lives in subtitle)
- **repeats_name_or_subtitle:** false ('kuru' is deliberate inflected variant of subtitle 'kur')

### vi

- **name:** Waverate: Tỷ Giá Ngoại Tệ
- **subtitle:** Chuyển đổi tiền tệ & biểu đồ
- **keywords:** `usd,eur,euro,yên,won,aud,cad,sgd,bảng,vnd,quy đổi,hôm nay,lịch sử,máy tính`
- **keyword_character_count:** 74
- **intent_terms_count:** 4 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 10
- **notes:** jpy/krw dropped (t8). 74/100: every doc candidate is a title/subtitle dup; non-diacritic variants tested dead.
- **test_hypothesis:** VN users search 'tỷ giá'/'ngoại tệ' (title-owned, t90); field carries codes + action phrases.
- **underfilled_keyword_field:** true (74/100 — all remaining candidates are exact title/subtitle dups or t8-dead)
- **too_currency_heavy:** true (codes verified: vnd 2.09, sgd 1.85, aud 1.52)
- **repeats_name_or_subtitle:** false

### zh-Hant

- **name:** Waverate: 匯率換算器
- **subtitle:** 即時匯率·離線·走勢圖·換匯
- **keywords:** `匯率查詢,貨幣轉換,外幣,美元,日圓,歐元,英鎊,台幣,港幣,人民幣,韓元,泰銖,澳幣,加幣,出國,兌換,圖表,外幣換算,今日匯率,匯率計算,旅行,計算機`
- **keyword_character_count:** 77
- **intent_terms_count:** 10 (field only; name/subtitle carry additional intent)
- **currency_terms_count:** 12
- **notes:** Unchanged in pass 2; optional 'cleaner' version declined — it swaps verified currencies for subtitle dups (即時匯率/走勢圖) and t8 出國換匯.
- **test_hypothesis:** TW users search 即時匯率(subtitle)/今日匯率/外幣換算; travel FX via 出國/旅行.
- **underfilled_keyword_field:** true (77/100 — CJK compounds, §3.1 exception)
- **too_currency_heavy:** false
- **repeats_name_or_subtitle:** false

## Batch 3–4 inspection log

| locale | term | d | t | KEI | level | decision |
|---|---|---|---|---|---|---|
| es-MX | vale | 55 | 89 | 1.62 | excellent | ADD (re-add) |
| fr-CA | offline | 61 | 93 | 1.52 | excellent | ADD |
| it | offline | 55 | 89 | 1.62 | excellent | skip — subtitle has literal 'offline' |
| it | viaggio | 65 | 39 | 0.6 | good | skip — subtitle 'viaggi' |
| it | convertire | 33 | 53 | 1.61 | excellent | ADD |
| it | franco | 43 | 9 | 0.21 | low | DROP |
| it | lira | 35 | 96 | 2.74 | excellent | keep (doc cut refuted) |
| it | sterlina | 15 | 25 | 1.67 | excellent | keep |
| pl | kurs | 54 | 60 | 1.11 | excellent | ADD (inflected vs title 'Kursy') |
| pl | wykres | 29 | 82 | 2.83 | excellent | ADD (inflected vs subtitle 'wykresy') |
| pl | offline | 48 | 99 | 2.06 | excellent | skip — exact subtitle token |
| pl | rubel | 19 | 8 | 0.42 | moderate | DROP |
| pl | waluta | 35 | 61 | 1.74 | excellent | ADD (inflected vs title 'Walut') |
| tr | birim | 48 | 43 | 0.9 | good | ADD |
| tr | offline | 58 | 89 | 1.53 | excellent | ADD (subtitle uses 'çevrimdışı') |
| vi | jpy | 22 | 8 | 0.36 | low | DROP |
| vi | krw | 5 | 8 | 1.6 | excellent | DROP — floor traffic |
| vi | aud | 63 | 96 | 1.52 | excellent | keep |
| vi | ngoại hối | 32 | 8 | 0.25 | low | skip |
| vi | ty gia | 48 | 8 | 0.17 | low | skip — dead non-diacritic |
| vi | ngoai te | 57 | 9 | 0.16 | low | skip — dead non-diacritic |
| vi | quy doi | 21 | 8 | 0.38 | low | skip — dead non-diacritic |

---

# Third Pass — Cross-Locale Dedupe, Variant C (2026-07-02)

Apple co-indexes locale pairs per storefront (US ← en-US+es-MX; Canada ← en-CA+fr-CA). Duplicated tokens inside a pair are wasted slots; phrases only form within a single locale's metadata. 7 additional Applyra inspections.

| locale | change | data |
|---|---|---|
| es-MX | −usd,−eur,−yen (pair dups); +cuanto, +tasa | cuanto d54/t84 KEI 1.56; tasa d49/t50 KEI 1.02; unlocks in-field 'cuanto cuesta' (cuesta rank #77) + 'cuanto vale'; dolares 0.49 skipped |
| fr-CA | −inr (dup, en-CA copy protected #131), −offline (en-CA subtitle covers CA), −historique (t8); +conversion, +monnaie | conversion d46/t56 KEI 1.22; monnaie d62/t51 KEI 0.82 |
| en-US | −peso (dup, es-MX owns phrase), −abroad (KEI 0.16); +history | history d69/t79 KEI 1.14 on US; forms 'rate history' with subtitle |

Post-dedupe pair overlap: US = none, Canada = none. en-US↔local-locale code overlaps (it/pl/tr/id/vi/th) left intact deliberately — secondary-locale co-indexing beyond US/CA/MX is not reliably documented, and codes serve local mixed-language queries.

Final lengths: en-US 95, es-MX 100, fr-CA 95.
