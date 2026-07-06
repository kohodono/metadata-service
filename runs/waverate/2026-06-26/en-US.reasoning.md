# en-US — reasoning trace

THINK: Let me start by researching this locale. I need to:
1. Call `appfigures_ranked` to see existing traction
2. Inspect plausible head terms with `inspect_keyword`
3. Optionally use `autocomplete`

Let me first load the tool schemas and then make the calls.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make all the initial research calls in parallel - appfigures_ranked and inspect the main head terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "currency converter"}

TOOL: mcp__engine__inspect_keyword {"keyword": "exchange rate"}

TOOL: mcp__engine__inspect_keyword {"keyword": "currency calculator"}

TOOL: mcp__engine__inspect_keyword {"keyword": "travel money converter"}

THINK: The `appfigures_ranked` call failed. The Applyra tools are now available. Let me run one autocomplete call to discover more terms, and also inspect one more keyword. The ranked data failed, so I'll work with what I have.

Let me do an autocomplete on "currency" to discover more terms users actually search for in en-US.

Current data:
- "currency converter": difficulty 79, traffic 75, KEI 0.95 (good) — high competition but high traffic
- "exchange rate": difficulty 56, traffic 55, KEI 0.98 (good) — better ratio, solid traffic
- "currency calculator": difficulty 56, traffic 37, KEI 0.66 (good) — lower traffic but same difficulty as exchange rate
- "travel money converter": difficulty 44, traffic 21, KEI 0.48 (moderate) — low difficulty but low traffic too

I have enough data to work with now. Let me check a few more keywords that leverage the app's features — maybe "live exchange rates" or "rate history" since it has charts, and "offline currency converter" since that's a key differentiator.

Now I'm running autocomplete on "currency" and looking at what "offline currency" brings up.

TOOL: mcp__engine__autocomplete {"prefix": "currency"}

TOOL: mcp__engine__inspect_keyword {"keyword": "offline currency converter"}

THINK: Now I have enough data to make my decisions. Let me analyze:

**Head term analysis:**
- "currency converter": difficulty 79, traffic 75, KEI 0.95 (good) — very competitive but high traffic. Currently in the title.
- "exchange rate": difficulty 56, traffic 55, KEI 0.98 (good) — BEST KEI, much lower difficulty for similar-ish traffic. Strong choice.
- "currency calculator": difficulty 56, traffic 37, KEI 0.66 (good) — same difficulty as exchange rate but lower traffic
- "travel money converter": difficulty 44, traffic 21, KEI 0.48 (moderate) — low difficulty but low traffic
- "offline currency converter": difficulty 52, traffic 10, KEI 0.19 (low) — not worth owning in the title/subtitle, though "offline" is a keyword differentiator

Looking at the autocomplete data, I see "currency converter for travel" confirms travel intent is real, and competitors are using framings like "currency exchange: converter" and compound terms like "currency converter calculator." The key insight emerging is that "exchange rate" has the highest KEI at 0.98, making it the strongest opportunity.

Comparing the two main terms: "exchange rate" has difficulty 56 while "currency converter" sits at difficulty 79 but with only slightly more traffic. The strategy should be owning "currency converter" in the title since it's the primary head term with the highest traffic, then using "exchange rate" in the subtitle for its superior KEI, while surfacing "offline" and "live" as differentiators.

The current metadata already nails this — the title "Waverate: Currency Converter" and subtitle "Exchange Rates: Live & Offline" are both within character limits and perfectly aligned with the keyword strategy. I'm noticing the keyword field uses abbreviations like "calc" instead of the full word "calculator," and I'm missing some opportunities—the app has rate history features that aren't represented in the keywords, so adding "calculator" and "history" would better capture what the tool actually offers.

Looking at what else could work: "charts" for the visualization feature, "conversion" as a variant of "converter," "historical" for the time-series data, "multi-currency" for the customizable list, and "international" for the travel angle. I'm avoiding "forex" and "fx" since those veer into trading territory which is off-limits, and "rate tracker" feels honest for an app that displays historical charts without push notifications.

The title "Waverate: Currency Converter" is solid—it hits the primary search term and keeps the brand front and center. For the subtitle, I'm weighing "Exchange Rates: Live & Offline" against alternatives like "Live Rates, Calculator & Charts" to see which combination of keywords works best. It's tough to fit "calculator" or "charts" into a 30-character limit while keeping the subtitle meaningful. Let me recount some of these options more carefully to see if I miscalculated the character counts. "Live Rates, Offline Calculator" fits at exactly 30 characters and captures the key concepts of live pricing, offline functionality, and the calculator tool itself. While it drops "exchange," the term is lengthy and the subtitle already covers exchange rate functionality elsewhere. I'm noticing "offline" appears in both the subtitle and keywords, which is redundant. Also, "calc" is an abbreviation when "calculator" would be the fuller, more searchable term. Let me review the keyword field more carefully to optimize what's actually there. I'm at 98 characters total with the current keyword set, so I need to find space for improvements. Removing "offline" since it's already in the subtitle would free up 8 characters, and I could use that to upgrade "calc" to something more descriptive, though the math gets tight on what I can actually fit. I should add "calculator", "history", "charts", "conversion", and "multi" to the keywords since they're not covered by the title or subtitle. For currency codes, I'm keeping the top tier ones like USD, EUR, GBP, JPY and the second tier like CAD, AUD, INR, CNY since they're valuable for specific conversion searches, though I need to evaluate whether all of them fit within the character limit. Calculating character counts for each keyword with commas to see where I land in the field limit... I should reconsider which currencies to keep for the US market specifically. MXN for Mexico would actually be quite relevant for US travelers, but it's not currently in my list. For the character count, I could drop SGD, YEN, or INR to make room, though INR represents a huge market. CNY is also important for China, but MXN might be more practical for US users given Mexico's proximity and travel frequency. Now I'm checking that my keyword list doesn't overlap with the title and subtitle — "Waverate," "Currency," "Converter," "Exchange," "Rates," "Live," and "Offline" are all clear. The title "Waverate: Currency Converter" is strong despite the high difficulty score, so I'll keep it and now I'm weighing whether to adjust the subtitle or explore alternative title options. I'm checking the character counts for these options — Option B runs 31 characters, which exceeds the limit, and Option C also hits 31. Option D starts with "Exchange Rate Calculator, Live" but gets cut off mid-word, so I need to see how that one actually plays out. Now I need to figure out which keywords to add since "calculator" moves to the subtitle. With "offline" as a base keyword, I'm looking at about 95 characters and have room for a few more terms. Adding "mxn" or "yen" would bring me to 99 characters, staying within the limit.

I'm weighing whether to include MXN since Mexico is the top US travel destination, or stick with "yen" since it's a more natural search term people would actually type. Let me also reconsider the subtitle itself—keeping "Exchange Rates: Live & Offline" at 30 characters would free up different keywords than other options. I'm reconsidering whether "Exchange Rate Calculator, Live" reads well as marketing copy—the "Live" at the end feels a bit tacked on. Let me explore "Live Exchange Rate & Calculator" instead, which flows more naturally and still captures both the freshness signal and the calculator intent.

Actually, "Live Exchange Rate Calculator" works perfectly at 29 characters—it hits the limit, includes the "live" differentiator, covers the high-intent "exchange rate" keyword, and incorporates "calculator" all in one clean phrase. The subtitle works well because it hits the strongest search term for exchange rates while adding calculator as a secondary intent, and "live" sets it apart from offline-only competitors. Now I'm locking in the final metadata: the title stays as "Waverate: Currency Converter" and the subtitle becomes "Live Exchange Rate Calculator," then I'm building out the keywords list with offline as the top differentiator, followed by money, travel, history, chart, and trip to cover the main use cases and features.

I'm calculating character counts to fit everything within limits—the currency codes (USD, EUR, GBP, JPY, CAD, AUD, INR, CNY) plus yen as the natural English variant all fit within the 99-character budget. Finally, I'm double-checking that none of these keywords overlap with what's already in the title and subtitle to avoid redundancy. I'm rejecting "fx" since it's too close to the off-limits forex term. Now let me verify the character counts for the subtitle and title before generating the JSON output. "exchange rate" is actually the stronger play here with a KEI of 0.98 and difficulty of 56, making it more achievable than "currency converter." Adding "calculator" captures that second search intent with solid metrics, while "live" signals freshness without eating up another keyword slot. I'm moving "offline" down to keywords to avoid redundancy and freeing up space in the subtitle. For keywords, I'm including "offline," the rate history and chart features that aren't currently surfaced, the major currency codes for long-tail queries, and "yen" as the natural English term for JPY conversions. I'm testing whether swapping out "yen" for "conversion" keeps me under the character limit, but adding the longer keyword pushes the total over 100 characters, so I'd need to drop additional currency codes to make room.

I'll stick with my current keyword list at 99 characters since it's already optimized. Between "history" and "chart," I'm prioritizing "history" higher because historical rate data is a stronger differentiator for the product. I've also identified some keywords to avoid like "forex," "trading," and "crypto" since they imply features or regulatory concerns that don't apply here.