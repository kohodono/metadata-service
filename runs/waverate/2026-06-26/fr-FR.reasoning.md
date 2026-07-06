# fr-FR — reasoning trace

THINK: Let me start by researching the fr-FR locale. I'll call the three tools in the right order:
1. First, get the ranked keywords for this app
2. Then inspect key head terms in French
3. Optionally use autocomplete

Let me start with appfigures_ranked and some key inspections in parallel.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me call appfigures_ranked and inspect key head terms in parallel.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "convertisseur de devises"}

TOOL: mcp__engine__inspect_keyword {"keyword": "taux de change"}

TOOL: mcp__engine__inspect_keyword {"keyword": "calculatrice devises"}

TOOL: mcp__engine__inspect_keyword {"keyword": "monnaie convertisseur"}

THINK: The appfigures_ranked call failed due to an account issue. But the applyra MCP tools are now available! Let me use those instead. Let me run one more inspect for a key term and also an autocomplete to discover more French terms. I have good data already:

- "taux de change": difficulty 52, traffic 75, KEI 1.44 (excellent) ← clear winner
- "convertisseur de devises": difficulty 51, traffic 8, KEI 0.16 (low)
- "calculatrice devises": difficulty 24, traffic 8, KEI 0.33 (low)
- "monnaie convertisseur": difficulty 55, traffic 8, KEI 0.15 (low)

"taux de change" is clearly dominating with 75 traffic compared to just 8 for the others. I should run an autocomplete on that term to find related keywords, and maybe inspect one more variant like "change monnaie" or "convertisseur monnaie" before I check my API budget.

TOOL: mcp__engine__autocomplete {"prefix": "taux de change"}

TOOL: mcp__engine__inspect_keyword {"keyword": "convertisseur monnaie"}

THINK: Now I have a good picture. Let me analyze all the data:

**Keyword research summary (fr-FR):**

| Term | Difficulty | Traffic | KEI | Level |
|------|-----------|---------|-----|-------|
| taux de change | 52 | 75 | 1.44 | excellent |
| convertisseur monnaie | 54 | 56 | 1.04 | excellent |
| convertisseur de devises | 51 | 8 | 0.16 | low |
| calculatrice devises | 24 | 8 | 0.33 | low |
| monnaie convertisseur | 55 | 8 | 0.15 | low |

The standout opportunities are clear: "taux de change" dominates with 75 monthly searches and a strong KEI of 1.44, making it the primary target. "Convertisseur monnaie" follows as a solid secondary option with 56 searches and a KEI of 1.04. The remaining variations all have minimal traffic despite reasonable difficulty scores, so they're not worth prioritizing.

Looking at autocomplete suggestions, I see "taux de change des devises" as a natural long-tail extension, and country-specific variations like "dinar tunisien taux de change" could work as secondary keywords. The "monde entier" angle suggests positioning around global coverage. I'm ruling out anything related to forex or trading widgets since those fall outside the product scope.

Now examining the current metadata — the title "Waverate: Convertisseur" is too generic and misses the high-traffic "taux de change" term (75 searches). The subtitle is already maxed out at 30 characters, so I need to work within tight constraints. The strategy is to anchor the title on "taux de change" since it's the dominant search intent, but I'm running into a character limit problem with the 30-character title cap.

Looking at the options: "Waverate: Taux de Change" fits at 24 characters and captures the primary keyword, which should help with indexing. The brand name should stay since it's already recognized. For the subtitle, I want to incorporate "convertisseur monnaie" (traffic 56, KEI 1.04) since that's the secondary high-value term.

I'm testing different subtitle combinations with the offline/travel angle. "Convertisseur monnaie & voyage" works at 30 characters, though "voyage" feels a bit weak. I need to find the right balance between keyword relevance and staying under the character limit while avoiding redundancy with the title. I need to find a subtitle under 30 characters that includes either "convertisseur" or "monnaie" to capture that second keyword with 56 searches, plus "hors-ligne" to highlight the offline feature, and ideally one more element like "voyage" or "graphique". Let me test different combinations to stay within the character limit while avoiding word repetition with the main title. ors on "taux" and "change" are already covered in the title, so I shouldn't repeat them in the keywords field. The subtitle "Convertisseur monnaie & voyage" captures the main conversion and travel use cases at exactly 30 characters. For the remaining keyword slots, I should focus on terms like "devise" and "calculatrice" that aren't already in the title or subtitle but still represent relevant search intent.

However, I'm realizing that "hors-ligne" (offline capability) is a major differentiator that isn't covered yet. Let me explore whether the subtitle should emphasize this feature instead—something like "Cours en direct, hors-ligne & voyage" to ensure the offline functionality is prominent. I'm weighing whether to prioritize "convertisseur monnaie" with its strong traffic score of 56 in the subtitle, or keep "hors-ligne" as a feature descriptor. Since the subtitle gets indexed for search, putting the high-traffic term there would boost ranking more effectively than relegating it to keywords. I'll go with "Convertisseur monnaie & voyage" as the subtitle.

For keywords, I'm keeping the honest descriptors like devise, calculatrice, graphique, and historique. Currency codes like USD, EUR, and yen aren't in the title or subtitle, so they're worth including even though I can't confirm current rankings. I'll add hors-ligne, cours, and other relevant terms to round out the keyword field.

Looking at what else makes sense: billet works for the cash/banknote angle, vacances and étranger capture the travel use case, and the new features like abonnement, liste, and personnaliser are honest differentiators. From autocomplete research, "monde" could be a solid keyword for worldwide coverage, though I'm being selective about very specific currency names and regional terms.

Now I'm checking the title length — "Waverate: Taux de Change" comes to 24 characters, which fits comfortably under the 30-character limit.

For the subtitle, I'm going with "Convertisseur monnaie & voyage" at exactly 30 characters. This pulls the second-best performing search term while adding "voyage" to signal the travel use case and differentiate from generic converters. The keywords I'm prioritizing next avoid repeating any words from the title or subtitle, starting with offline capability as a key differentiator, then currency-related terms like devise and devises, followed by calculator functionality. I need to prioritize these keywords by impact and relevance. Offline capability is a strong differentiator, so that goes first, followed by the core currency terms and calculator feature. The travel context and premium features round out the list, with individual currency codes as lower priority since they're less distinctive. I'm reconsidering whether "convertir" as a verb form is worth including since "convertisseur" is already in the subtitle — they're different word forms that Apple likely indexes separately, so "convertir" could capture additional search traffic. For "monde," it feels too generic for a currency converter app, so I'm leaning toward dropping it and keeping "abonnement" instead, though that's also borderline since users probably don't search for subscription features in this context.

I need to be careful about what I exclude — crypto, bitcoin, forex, trading, and stocks are all off-limits, as are money transfer terms, push notifications, widgets, and watch app features. I noticed "taux de change sur le forex" in the autocomplete suggestions, but I absolutely can't use "forex" since it's restricted. The North African French-speaking searches like "dinar tunisien" are interesting signals, but those long-tail terms are too specific to justify including.

Writing the JSON output now...