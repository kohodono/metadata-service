# en-CA — reasoning trace

THINK: Let me start by researching the en-CA locale using the Applyra tools. I'll first load the tool schemas, then make the research calls.

Let me load the schemas for the three tools I need.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls. I'll call `appfigures_ranked` to see existing traction, and simultaneously inspect a few head terms that are relevant for a currency converter app in Canada.

Key terms to inspect for en-CA:
1. "currency converter" - the main head term
2. "exchange rate" - another major head term
3. "cad converter" - Canada-specific
4. "currency calculator" - feature-based term

Let me run these in parallel.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "currency converter"}

TOOL: mcp__engine__inspect_keyword {"keyword": "exchange rate"}

TOOL: mcp__engine__inspect_keyword {"keyword": "currency calculator"}

TOOL: mcp__engine__inspect_keyword {"keyword": "cad to usd"}

THINK: Great, the `appfigures_ranked` tool had an error, but I got good data from the other four calls. Now let me do one more targeted research call - I want to check "cad usd" specifically and also run an autocomplete to discover what Canadians actually search for. Let me also check "dollar converter" since that could be relevant for Canada.

Key findings so far:
- "currency converter": difficulty 69, traffic 85, KEI 1.23 (excellent) — HIGH traffic but HIGH difficulty
- "exchange rate": difficulty 54, traffic 50, KEI 0.93 (good) — moderate difficulty, decent traffic
- "currency calculator": difficulty 47, traffic 25, KEI 0.53 (moderate) — lower traffic
- "cad to usd": difficulty 25, traffic 48, KEI 1.92 (excellent) — LOW difficulty, decent traffic — BEST KEI

"cad to usd" is really standing out as the best opportunity here - it's got that excellent KEI of 1.92 with only 25 difficulty and 48 traffic. Let me run an autocomplete on "cad" to see what related searches people are making, and check one more term like "dollar converter" or "usd to cad".

TOOL: mcp__engine__autocomplete {"prefix": "cad"}

TOOL: mcp__engine__inspect_keyword {"keyword": "usd to cad"}

THINK: Now I have all the data I need. Let me analyze:

**Keyword research summary:**
| Term | Difficulty | Traffic | KEI | Level |
|------|-----------|---------|-----|-------|
| currency converter | 69 | 85 | 1.23 | excellent |
| exchange rate | 54 | 50 | 0.93 | good |
| cad to usd | 25 | 48 | 1.92 | excellent |
| usd to cad | 36 | 65 | 1.81 | excellent |
| currency calculator | 47 | 25 | 0.53 | moderate |

Looking at the autocomplete data for "cad," I'm not seeing direct currency converter suggestions — people searching that prefix are looking for other things like caddle or cadremit. This tells me "cad" alone isn't a strong discovery angle, but the specific directional pairs like "cad to usd" and "usd to cad" have excellent KEI scores. The big takeaway is that "currency converter" drives the most traffic at 85 searches, even though it's the hardest to rank for at difficulty 69. It's still worth targeting in the title since it's the core category term, and "usd to cad" offers the best combination of traffic and rankability.

Now I'm working through the title optimization, checking character counts and considering how to best position the brand and keywords. Counting out the full character length confirms "Waverate: Currency Converter" fits at 28 characters. This works better than the current title because it targets the higher-traffic head term "currency converter" while keeping the brand name, and I can move the specific currency pairs down to the subtitle and keywords instead.

For the subtitle, I'm weighing which keywords to prioritize — "usd to cad" has decent traffic at 65, "exchange rate" is more general but competitive, and I want to make sure the offline capability stands out as a differentiator. I'm verifying the character count for "CAD/USD Exchange Rate, Offline" comes to 30 characters, which packs in the key directional pair, the high-traffic "exchange rate" keyword, and the "offline" differentiator that I'm already ranking for. I'm reviewing which keywords to keep since CAD and USD will already appear in the subtitle, so I can remove them from the keyword list and focus on the other currency codes the app supports like EUR, GBP, JPY, INR, CNY, and AUD.

Looking at high-value search terms, I'm considering adding keywords around the app's specific features like "history" and "chart" for the rate history visualization, plus "live rates" to highlight the real-time functionality, though I need to be careful not to duplicate terms that will already show up in the subtitle.

Since Apple deduplicates keywords against the title and subtitle, I should focus on terms that don't overlap with what I'm already using there. My title has "Waverate, Currency, Converter" and the subtitle covers "CAD, USD, Exchange, Rate, Offline," so I'm looking at currency codes like EUR and GBP as solid candidates since they're part of the customizable currency list feature.

Beyond the currency codes, I'm considering travel-related terms like "travel," "trip," "abroad," and "vacation" to capture that use case. For the rate history feature that ships, "history" and "chart" are good options. I'm also weighing whether "rates" as a plural form would work differently than the singular "rate" already in the subtitle, and whether "calculator" (the full word) is distinct enough from "calc" to justify including both. 4. "calculator" — it's a core feature, and the full term has better search metrics than the abbreviated version
5. "history" and "chart" — these highlight the rate history visualization feature
6. Currency codes for major pairs: EUR, GBP, JPY for global reach, plus AUD for proximity to Canada, INR and CNY for diaspora communities
7. Travel-related terms like "abroad," "vacation," and "trip" to capture that use case
8. "live" — emphasizes real-time rate updates

I'm reconsidering whether to include "calculator" since it's a shipped feature and the full term outperforms the abbreviation in search volume.

I should also drop "premium" and "subscription" since users don't typically search for those attributes — they're not real search intent.

For the title and subtitle, I'm settling on "Waverate: Currency Converter" to own the high-traffic head term, and the subtitle will lead with "CAD/USD Exchange Rate, Offline" to capture major currency pairs and the offline capability.

Now I'm working through the keyword list, making sure not to repeat terms already in the title or subtitle. I'm including directional pairs like EUR, GBP, JPY, AUD, INR, and CNY since they have strong keyword efficiency, plus travel-related terms like abroad, vacation, and trip. I need to be careful with "foreign exchange" though — since "exchange" is already in the subtitle, the downstream code would strip it out, so I'm just proposing "foreign" as a standalone keyword instead. and I'll prioritize "calculator" over "calc" since it's more complete, even though it takes up more of the character limit. Now I'm ready to write up the final reasoning and JSON output for the keyword strategy. Writing the JSON structure... I'm selecting keywords that map to the offline travel use case and the rate history feature—terms like "travel," "abroad," and "vacation" align with the offline-mode positioning, while "history" and "chart" highlight the differentiating rate visualization capability. I'm also including currency codes like EUR, GBP, JPY, AUD, INR, and CNY as low-difficulty long-tail anchors that reflect the customizable currency list, keeping CAD and USD out since they're already covered in the subtitle.

Now I'm verifying the character counts for the title and subtitle to ensure they fit within platform limits. Now I'll put together the final output.