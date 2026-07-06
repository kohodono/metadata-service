# fr-CA — reasoning trace

THINK: Let me research the fr-CA locale for this app. I need to:
1. Call `appfigures_ranked` to see existing traction
2. Inspect key head terms in French
3. Make decisions on title/subtitle/keywords

Let me start by loading the tool schemas and then making the research calls.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls - I'll call appfigures_ranked and inspect a few key French terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "convertisseur de devises"}

TOOL: mcp__engine__inspect_keyword {"keyword": "taux de change"}

TOOL: mcp__engine__inspect_keyword {"keyword": "calculatrice devise"}

THINK: The appfigures_ranked call failed due to account permissions. Let me now fire the second wave of research - I'll inspect a couple more key terms and run an autocomplete to discover what French-Canadian users actually search for. I already have strong signals:

- "taux de change" → difficulty 50, traffic 65, KEI 1.3 (excellent) — this is the top head term
- "convertisseur de devises" → difficulty 58, traffic 52, KEI 0.9 (good)
- "calculatrice devise" → difficulty 36, traffic 9, KEI 0.25 (low traffic, not worth targeting as head)
- "convertisseur monnaie" and "dollar canadien" are next on my list to check, along with an autocomplete on "taux de" to surface related variations

I've got about 3 tool calls left in my budget, so I'll prioritize the most promising terms.

TOOL: mcp__engine__inspect_keyword {"keyword": "convertisseur monnaie"}

TOOL: mcp__engine__autocomplete {"prefix": "taux de change"}

THINK: The autocomplete for "taux de change" only returned one result - the head term itself. Let me analyze what I have:

**Research summary:**
- "taux de change" → difficulty 50, traffic 65, KEI 1.3 (excellent) — best head term
- "convertisseur de devises" → difficulty 58, traffic 52, KEI 0.9 (good) — second best
- "convertisseur monnaie" → difficulty 50, traffic 10, KEI 0.2 (low) — niche
- "calculatrice devise" → difficulty 36, traffic 9, KEI 0.25 (low) — low traffic
- "taux de change" is clearly the winner with excellent KEI and solid traffic, so the title should pivot to feature this term directly. "Waverate: Taux de Change" fits well within character limits and captures the primary keyword.

For the subtitle, I need to work "convertisseur de devises" in since it won't appear in the title. The current subtitle works at exactly 30 characters, but I'm testing alternatives like "Devises & taux en temps réel" which comes in at 28 characters and emphasizes real-time conversion. Most other combinations either exceed the character limit or feel awkward, so I'm leaning toward keeping something concise that balances the secondary keyword with the offline feature. I'm realizing I need to be careful not to repeat words from the title in the subtitle or keywords. Since "convertisseur" is already a strong option for the subtitle, I should check whether it overlaps with what's in the title, and I'm second-guessing whether I should use it at all given that constraint. I'm testing different subtitle options to stay under the character limit. "Convertisseur de devises hors-ligne" runs too long at 34 characters, so I'm exploring alternatives like "Devises, graphiques, hors-ligne" to capture the key features while fitting the constraint. I see that "Devises, graphiques hors-ligne" fits exactly at 30 characters, but it doesn't include the "convertisseur" keyword. Let me try "Convertisseur & graphiques live" instead to capture that key term while staying within the character limit. "Convertisseur de devises live" works well at 29 characters and fully captures the currency converter concept, though I'm checking whether it overlaps too much with the title's "taux de change" keywords. That's still too long. Let me try "Convertisseur devises live" — that's 26 characters and captures the key terms without the extra prepositions, though it means losing the full phrase structure of "convertisseur de devises." "Convertisseur & graphiques offline" exceeds the character limit at 34 characters, so I'm reconsidering what's most essential to highlight in the subtitle.

The key elements are the converter functionality, currency support, offline capability, and live/chart features. "Convertisseur devises live" fits within 26 characters with room to spare, though I could also explore "Convertisseur devises, offline" to emphasize the offline differentiator. The previous approach of using "/" as a separator in "Taux CAD/USD live, hors-ligne" was efficient at 30 characters, so I'm weighing whether to stick with that structure or pivot to something clearer. I'm reconsidering whether "offline" works for French-Canadian searches or if "hors-ligne" is the better choice for that market. Since fr-CA users would more naturally search for "convertisseur hors-ligne" or "taux de change hors-ligne," I should use that term instead. Let me recalculate the character count with "Convertisseur hors-ligne & devises"... "historique" is too long, so I'm testing shorter alternatives that still capture the key features. "Convertisseur devises, offline" fits at 30 characters and includes both the main function and the offline capability, while other options like "Devises • graphiques hors-ligne" are getting close but need character counting to verify they work. "Devises, graphiques hors ligne" fits perfectly at exactly 30 characters.

I'm realizing the real constraint though — I need "convertisseur" in there since it has strong keyword intent (KEI 0.9), but fitting that alongside "devises," "graphiques," and "hors ligne" within 30 characters is impossible. I need to prioritize what matters most for the search terms.

Let me test "Convertisseur devises hors ligne" to see if that works character-wise. the subtitle should emphasize what makes this tool unique rather than repeating the title's focus. I'm considering "Graphiques, hors-ligne, multidevise" but that's 35 characters — over the limit. I need to find a shorter way to highlight the key differentiators.

Let me finalize the metadata: the title is "Waverate: Taux de Change" at 24 characters, and the subtitle is "Convertisseur devises, offline" at 30 characters. For keywords, I'm avoiding words already used in the title and subtitle, then adding feature-specific terms like "dollar," "canadien," "cad," "usd," and "eur" since those currencies are actually shipping with the app.

Now I'm working through additional keywords that map to real features: "calculatrice" for the calculator functionality, "graphique" for the charts, "historique" for rate history tracking, and travel-related terms like "voyage" and "vacances" since those are actual use cases. I'm also considering "monnaie" as a synonym for currency, "hors-ligne" to emphasize the offline capability, "cours" as a French term for exchange rates, and "euro" as a specific currency option.

For the remaining currencies, I'm checking what actually ships — "yen" and "peso" are customizable options, "franc" for Swiss francs. I'm being careful to avoid terms already in the title or subtitle like "taux," "change," "convertisseur," and "devise" since those are already prominent in the app's metadata.

Now I'm reconsidering whether to include "graphique" — since it's not in my current subtitle proposal, it's fair game for keywords. Same with "historique" for the rate history feature. I'm building out a priority list starting with strong synonyms like "monnaie," then feature-specific terms like "calculatrice," "historique," and "graphique," plus the differentiator "hors-ligne" for offline capability, and "cours" as a common French term for exchange rates. I need to keep the existing keywords that are already performing well, but drop "change" since it's now in the title. For new additions, I'm prioritizing "monnaie" as a key synonym for currencies, plus "hors-ligne" to highlight the offline capability and "cours" as another way to express exchange rates.

Now I'm ordering all candidates by priority—starting with the new high-value terms, then the proven performers, and adding some currency-specific keywords like "euro" and "multidevise" toward the end. I'm staying within the 100-character limit and rejecting anything that crosses the honesty line like crypto or bitcoin. hors-ligne, calculatrice, historique, graphique, dollar, canadien, voyage, vacances, argent, euro, multidevise, cad, usd, eur, billet, yen, franc — these are my priority keywords covering offline functionality, calculation, travel context, and major currencies. I'm verifying the title character count is exactly 24, and the subtitle comes in at 30 characters as needed. Continuing through the rest of the keyword list to verify no duplicates, then reconsidering the subtitle phrasing since mixing "offline" with French feels slightly awkward, though it's still intelligible for bilingual fr-CA users. Dropping the comma would shorten it, but I'm still working through the character count to see if that helps. I'll capitalize "Taux de Change" for the title since that's more appropriate for an app name. So my final choices are "Waverate: Taux de Change" at 24 characters for the title and "Convertisseur devises, offline" at 30 characters for the subtitle. For keywords, I'm including currency-related terms like monnaie, cours, and hors-ligne, along with specific currencies and travel-related words, while excluding crypto and trading terms that don't fit the app's purpose.