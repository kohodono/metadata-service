# es-ES — reasoning trace

THINK: Let me research the es-ES locale for this currency converter app. I'll start by checking what keywords the app already ranks for, then inspect some head terms to understand the landscape.

Let me first load the tool schemas for the Applyra tools.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls. I'll call appfigures_ranked to see existing traction, and simultaneously inspect a few head terms in Spanish for the es-ES locale.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "conversor de divisas"}

TOOL: mcp__engine__inspect_keyword {"keyword": "calculadora de divisas"}

TOOL: mcp__engine__inspect_keyword {"keyword": "cambio de moneda"}

THINK: The appfigures_ranked call failed due to account limitations. The Applyra MCP server has now connected with additional tools. Let me now inspect a couple more key terms and run an autocomplete to discover what Spanish users actually search for. I'll inspect "tipo de cambio" (exchange rate in Spanish - very common term in Spain) and "conversor moneda", and run autocomplete on "conversor" to discover terms.

TOOL: mcp__engine__inspect_keyword {"keyword": "tipo de cambio"}

TOOL: mcp__engine__inspect_keyword {"keyword": "conversor moneda"}

TOOL: mcp__engine__autocomplete {"prefix": "conversor"}

THINK: Now I have all the data I need. Let me analyze what I've found:

## Research Summary

### Head Term Performance (es-ES):
| Keyword | Difficulty | Traffic | KEI | Level |
|---------|------------|---------|-----|-------|
| conversor de divisas | 46 | 22 | 0.48 | moderate |
| calculadora de divisas | 31 | 8 | 0.26 | low |
| cambio de moneda | 34 | 9 | 0.26 | low |
| tipo de cambio | 38 | 25 | 0.66 | good |
| conversor moneda | 45 | 54 | 1.20 | excellent |

The autocomplete data reveals some strong opportunities, particularly "conversor moneda" which shows excellent metrics with high traffic and a strong KEI score. I'm also seeing variations like "conversor moneda gratis" and "conversor divisas" appearing in search suggestions, indicating there's real demand for these terms.

Looking at the performance comparison, "conversor moneda" is clearly the top performer with 54 monthly searches and a KEI of 1.2, making it the most efficient target. "Tipo de cambio" serves as a solid secondary option with lower difficulty and decent traffic. The term "conversor de divisas" that's currently in the title underperforms relative to its difficulty level, so there's an opportunity to optimize by shifting focus toward "conversor moneda" instead.

For the title, I'm weighing whether to use "Conversor Moneda" or "Conversor de Moneda" — the first variant without "de" matches the exact high-performing keyword, while the second adds a preposition that might dilute the match but could feel more natural in Spanish. I'm comparing the current subtitle against "Tipo de cambio" which has decent search traffic. I could go with "Tipo de cambio y offline" at 24 characters to capture the rate-checking intent while highlighting the offline feature, or stretch it to "Tipo de cambio en tiempo real" at 29 characters for more emphasis on real-time updates, though I need to be careful not to repeat words already in the title. I'm settling on "Tipo de cambio y modo offline" as the subtitle since it captures the high-value search term "tipo de cambio" that isn't already in the title, while keeping "offline" as a key differentiator for the app.

Now I'm reviewing which keywords to keep in the metadata — I want to avoid repeating words already in the title and subtitle, so I'm filtering out conversor, moneda, tipo, cambio, offline, and the connecting words. The remaining keywords like usd, eur, peso, dolar, historial, and grafico are all feature-relevant and worth keeping since they're indexed well and represent actual functionality.

I'm also considering adding "divisas" back since it's no longer in the title, and it appears in autocomplete searches. While "tipo" is technically free now that I've changed the title, it's such a common word that including it separately from the phrase "tipo de cambio" wouldn't add much value.

Looking at other currency-related terms worth including: "corona" for the Scandinavian and Czech currencies, "franco" for Swiss franc, and potentially "moneda extranjera" as a broader search term. I'm hesitant about "gratis" since it's more about pricing than a feature, though it does appear in autocomplete searches.

For the keyword ordering, I should prioritize the most searched and relevant terms, making sure "divisas" gets included since it pairs well with "conversor" in the title and appears in autocomplete suggestions. I need to drop "moneda" from the keywords since it's going into the title, so the final list should be: usd, eur, peso, dolar, historial, grafico, calculadora, cotizacion, libra, yuan, tasa, viaje, real, yen.

Now I'm prioritizing which keywords to keep, starting with "divisas" since it's no longer locked in the title and helps with search rankings for common phrases like "conversor divisas." Then "cotizacion" as a high-intent Spanish term for exchange rates, followed by "tasa" for the common phrase "tasa de cambio," and keeping the feature-related terms like "historial," "calculadora," and "grafico" since they honestly represent what the app offers. "Viaje" captures the travel use case, and "euro" is the natural language form.

I'm adding currency codes and names like "eur," "usd," "dolar," "libra," "yen," "yuan," "peso," and "real" to cover what people actually search for, though "euro" and "eur" are somewhat redundant. Since the keyword field has a 100-character limit, I need to order these by priority and let the packing logic decide what fits.

For the subtitle, I'm choosing "Tipo de cambio y modo offline" over alternatives like "Divisas, historial y offline" because "tipo de cambio" is a strong head term with solid search traffic and good keyword efficiency, it doesn't repeat words from the title, and it highlights the offline feature as a differentiator for users browsing the app.

I'm being careful about what to exclude from keywords—crypto, forex, trading, transfers, alerts, and smartwatch features are all off-limits since they're either absent or uncertain. I'm keeping "real" in the keywords despite it being both a currency name and a common Spanish adjective, since Apple should contextualize it properly. Now I'm ready to format the final JSON output with the title "Waverate: Conversor Moneda".