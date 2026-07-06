# pt-BR — reasoning trace

THINK: Let me research the pt-BR locale for this currency converter app. I'll start by checking what keywords the app already ranks for, and then inspect some head terms to understand the competitive landscape.

Let me load the tool schemas first, then make the calls.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls in parallel - get ranked keywords and inspect the main head terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "conversor de moedas"}

TOOL: mcp__engine__inspect_keyword {"keyword": "câmbio"}

TOOL: mcp__engine__inspect_keyword {"keyword": "cotação de moeda"}

TOOL: mcp__engine__inspect_keyword {"keyword": "calculadora de moeda"}

THINK: Good data so far. Let me analyze what I have:

1. **conversor de moedas**: difficulty 59, traffic 48, KEI 0.81 (good) — This is the primary head term. Good balance.
2. **câmbio**: difficulty 66, traffic 52, KEI 0.79 (good) — High traffic but also higher difficulty.
3. **cotação de moeda**: difficulty 19, traffic 8, KEI 0.42 (moderate) — Lower traffic, easier to rank.
4. **calculadora de moeda**: difficulty 22, traffic 8, KEI 0.36 (low) — Not particularly promising.

The appfigures data didn't come through due to account restrictions. I need to explore some additional angles — terms like "conversor cambio," high-volume searches around "cotação dólar" or "dólar hoje," and variations like "converte moeda" or "conversor monetário." Looking at the current live keywords, I'm seeing patterns around valor, hoje, taxa, dolar, euro, and real that could help me discover more opportunities.

The full keyword set now includes iene, peso, libra, yuan, franco, historico, grafico, viagem, cambio, and turismo. The title "Waverate: Conversor de Moedas" and subtitle "Cotação ao vivo & offline" already cover some key terms, but I'm noticing a few gaps — "câmbio" (with proper accent) is a solid head term with 52 traffic and 66 difficulty that deserves better placement, and "calculadora" is a feature that's actually being shipped, so it should probably be represented somewhere in the metadata.

I've got about 2 tool calls left in my research budget, so I'm thinking of running one autocomplete search on "conversor" to uncover related terms people are actually searching for, then maybe one more targeted inspection on something like "calculadora câmbio" or "conversor moeda offline" to validate feature-specific keywords.

TOOL: mcp__engine__autocomplete {"prefix": "conversor"}

TOOL: mcp__engine__inspect_keyword {"keyword": "calculadora câmbio"}

THINK: Now I have all the data I need. Let me analyze and synthesize:

## Data Summary

**Keyword inspections:**
- **conversor de moedas**: difficulty 59, traffic 48, KEI 0.81 (good) ← best head term
- **câmbio**: difficulty 66, traffic 52, KEI 0.79 (good) ← high traffic but also hardest
- **cotação de moeda**: difficulty 19, traffic 8, KEI 0.42 (moderate) ← low traffic
- **calculadora de moeda** and **calculadora câmbio**: both have minimal traffic (8) and low KEI scores around 0.27-0.36

**Autocomplete for "conversor":**
- "conversor de moedas" dominates as the #1 result, confirming it's the primary search intent
- Other results are unrelated converters, so there's no direct currency competition in the autocomplete space

The appfigures ranking data didn't come through due to account limitations, so I'm working with the live keyword metrics I have.

### Head term decision:
**conversor de moedas** stands out as the strongest choice with a KEI of 0.81, reasonable traffic at 48, and difficulty at 59 — plus it's validated as the top autocomplete result. **câmbio** is a solid secondary option with slightly higher traffic (52) but also higher difficulty (66) and a comparable KEI of 0.79.

### Metadata review:
The title "Waverate: Conversor de Moedas" anchors the primary keyword well. The subtitle "Cotação ao vivo & offline" includes solid terms like "cotação" and "offline," though "ao vivo" is taking up character space without much SEO benefit beyond what "cotação" already covers. The keywords field has good coverage with terms like "valor," "taxa," "dolar," "euro," "real," and others, but "cambio" appears without the accent — Apple's search is typically accent-insensitive, but "câmbio" is the canonical spelling. I notice "calculadora" is missing even though it's a shipped feature, and while "turismo" and "viagem" are honest to the travel use case, the individual currency codes are long-tail terms that consume space. The history and chart features are well-represented with "historico" and "grafico."

For the title, "Waverate: Conversor de Moedas" is solid — "conversor de moedas" ranks highest in autocomplete with a strong KEI of 0.81, and the full title fits comfortably at 29 characters. I'm keeping it as is.

Now for the subtitle, I'm testing alternatives to "Cotação ao vivo & offline." The current version works at 25 characters, but "Câmbio, calculadora & offline" might perform better — it's exactly 29 characters and swaps "cotação" for "câmbio" (a more searchable term) while adding "calculadora" to highlight the calculator feature. acks all three key concepts nicely. Now I'm checking the character count to make sure it fits, and it comes to exactly 29 characters. Moving on to the keywords field, I need to review what's currently there and see if there's room to add or adjust anything. I need to be strategic about what goes where. Since "câmbio" will be in the new subtitle, I don't need it duplicated in keywords, which frees up space. I should add "cotação" to keywords instead since it won't appear in the revised subtitle anymore. Let me map out exactly what gets indexed: the title has Waverate, conversor, de, moedas, and the subtitle will have Câmbio, calculadora, and the ampersand. I should add "cotação" since it was in the old subtitle and has decent search traffic. I'm keeping the core currency and feature keywords, removing "cambio" since it's now covered by the subtitle, and doing a character count to make sure everything fits within the limit. I'm also considering broader search terms like "moeda estrangeira" for foreign currency searches and alternative phrasings like "conversor monetário," though some of these overlap with what's already in the subtitle. The challenge is balancing specificity with the character limit while capturing the main search intents users have. I'm counting the character length of my keyword list with commas to make sure it stays under the limit — it comes to 110 characters, which is over budget, so the downstream trimming will cut from the bottom. That means my priority ordering is critical. I'm also reconsidering "real" since it's both the Brazilian currency name and a common Portuguese word, which could affect its search value. Now I'm finalizing the keyword list in priority order, starting with search terms like cotação and taxa, then adding currency names and travel-related words. I'm deliberately excluding terms already covered in the title and subtitle, plus rejecting features that don't exist like crypto support or money transfer functionality. The final app title is "Waverate: Conversor de Moedas." Writing the JSON response... Writing JSON metadata... The downstream code will handle the 100-character field constraint, so lower-priority terms like franco and valor might get dropped, which is acceptable. I'm reconsidering the keyword order to prioritize search volume and feature alignment — cotação needs to stay for backward compatibility, "dólar hoje" and "taxa de câmbio" are high-intent Brazilian searches, then the feature-honest terms like gráfico and histórico, followed by travel-related keywords and individual currency names ordered by search volume in Brazil.