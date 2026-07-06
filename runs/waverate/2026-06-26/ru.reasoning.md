# ru — reasoning trace

THINK: Let me research the Russian locale for App Store Optimization. I'll start by loading the tool schemas and then making the required calls.

Let me first load the tool schemas for the MCP engine tools.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls in parallel - get ranked keywords and inspect the main head terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "конвертер валют"}

TOOL: mcp__engine__inspect_keyword {"keyword": "обмен валют"}

TOOL: mcp__engine__inspect_keyword {"keyword": "курс валют"}

TOOL: mcp__engine__inspect_keyword {"keyword": "калькулятор валют"}

THINK: Great, I have the keyword inspection results. Now let me run one autocomplete call to discover more Russian terms users search for, particularly around "обмен валют" which has the best KEI (2.93, excellent) with high traffic (79) and low difficulty (27).

Let me also look at "конвертер" as a prefix in autocomplete to find more head terms.

Key findings so far:
- "обмен валют" — difficulty 27, traffic 79, KEI 2.93 (EXCELLENT) → best head term
- "конвертер валют" — difficulty 34, traffic 60, KEI 1.76 (excellent) → current title term, solid choice
- "курс валют" — difficulty 54, traffic 63, KEI 1.17 (excellent) → relevant but higher difficulty
- "калькулятор валют" — difficulty 30, traffic 8, KEI 0.27 (low) → not worth pursuing

The ranked keywords call hit account limitations, so I'll run an autocomplete search using "обмен" as the prefix since that's performing best.

TOOL: mcp__engine__autocomplete {"prefix": "обмен валют"}

TOOL: mcp__engine__inspect_keyword {"keyword": "валюта онлайн"}

THINK: Now I have enough data to make my decisions. Let me analyze what I have:

**Keyword research summary:**
- "обмен валют" — difficulty 27, traffic 79, KEI 2.93 (EXCELLENT) → best head term
- "конвертер валют" — difficulty 34, traffic 60, KEI 1.76 (excellent) → current title term
- "курс валют" — difficulty 54, traffic 63, KEI 1.17 (excellent) → higher difficulty
- "калькулятор валют" and "валюта онлайн" both show weak performance with minimal traffic and low KEI scores

Looking at the autocomplete suggestions for "обмен валют", I'm seeing some interesting patterns — there's an inflected variant, and notably a competitor app name appearing in the suggestions, which tells me this is a competitive space where apps are actively bidding on these terms.

The "офлайн" modifier is clearly resonating with users, so that's worth keeping in mind. Now examining the current metadata: the title focuses on "Конвертер валют" as the core term, the subtitle layers in "курсы", "онлайн", "офлайн", and "графики" to cover different search intents, and the keywords field is packed with currency pairs and related terms like "история" and "калькулятор" to cast a wider net.

The metrics are pointing me toward a potential shift — "обмен валют" has better search efficiency and lower competition, which would be a smarter ranking target than the current "конвертер валют" approach. The term fits naturally in the Russian App Store context for currency converters, though I need to verify it doesn't cross into money transfer territory, which is off-limits.

I'm testing title variations like "Waverate: Обмен валют" to see which format works best while staying within character limits. "Конвертер и курс офлайн" works well at 23 characters, avoiding the repetition of "валют" from the title while still capturing the key terms "конвертер," "курс," and "офлайн." Wait, I need to reconsider how Apple's search indexing actually works. If I put "конвертер" in the subtitle and "валют" is already in the title, Apple will index both words separately across the fields, so searching for "конвертер валют" could still match. The key is figuring out whether to prioritize capturing the exact phrase "конвертер валют" or focus on individual high-traffic keywords.

Let me test the character count for "Waverate: Конвертер и обмен валют" to see if it fits within typical title limits.

Checking a shorter alternative: "Обмен и конвертер валют" comes in at 23 characters and elegantly captures both key phrases "обмен валют" and "конвертер валют" while staying concise.

For the subtitle, I'm considering "Курс, графики, офлайн режим" or "Курс валют, графики, офлайн" — both fit the 27-character limit. Though I'm realizing that Apple's indexing likely doesn't match non-contiguous word combinations as phrases, so the title's coverage of both search terms might be more limited than I initially thought.

My best approach is to front-load "обмен валют" as the first phrase in the title for maximum weight, then add the brand name, and use the subtitle to highlight "конвертер" and other differentiators. Testing "Обмен валют — Waverate" gives me 22 characters, which leaves room to work with.

For the subtitle, I'm trying different combinations to stay within the character limit while including the key terms "конвертер," "курсов," "офлайн," and "графики" — but I'm running into length constraints with each variation. I'm looking at the keyword performance metrics and realizing "обмен валют" has stronger SEO potential than the current title choice, so I should consider restructuring to include it. The subtitle is already covering the main features well, but I need to weigh whether moving "обмен валют" to the title would let me optimize the subtitle differently while maintaining good keyword coverage across both elements. I'm testing different subtitle options to stay within the 30-character limit while avoiding redundancy with "валют" from the title. The challenge is fitting key terms like "конвертер," "курс," "офлайн," and "графики" without exceeding the character count, so I'm experimenting with various combinations and their lengths. "Конвертер и курс офлайн" comes in at 23 characters, which fits the constraint.

I'm considering "Конвертер, история, офлайн" at 26 characters — it covers the converter and history features, though I'm still weighing whether to include "графики" since it's a real differentiator, and trying to work "валют" next to "курс" to form the stronger phrase "курс валют." Counting the characters carefully, "Конвертер, офлайн, графики" comes to exactly 26 characters and hits all three key differentiators without the redundant "курса" — that's the subtitle I'm going with.

Now I'm moving to the keywords field and need to avoid repeating terms already in the title "Обмен валют — Waverate" and subtitle, so I'm excluding обмен, валют, конвертер, офлайн, and графики from the keyword list.

I'm thinking about what Russian App Store users actually search for — specific currency names like доллар, евро, рубль, and other major currencies, plus feature-related terms like калькулятор and курс, and maybe some English terms like USD and EUR for cross-language discoverability. I'm ranking the keywords by search traffic and relevance, starting with the core currency terms like доллар and евро, then adding feature keywords like калькулятор and история, followed by less common currencies and their English equivalents to capture cross-language searches. Counting through the string character by character, adding up each Cyrillic word and comma separator to get the total length. I'm reconsidering which currencies to include since Thai baht is less relevant for Russian users. I'll drop it and keep the Japanese yen instead, which gives me exactly 100 characters for the keyword list. ю-а-н-ь (4) + , (1) = 5 → 89
ф-р-а-н-к (5) + , (1) = 6 → 95
и-е-н-а (4) = 4 → 99

I've hit exactly 99 characters with a 1-character buffer, which works perfectly. Now I'm verifying that all the terms I've included actually align with what the app offers — exchange rates, supported currencies like dollar, euro, ruble, tenge, lira, dirham, yuan, pound, franc, and yen, plus the calculator and history features. The cross-language terms like converter, usd, and eur are legitimate too. I'm excluding crypto-related terms since those don't fit the honesty gate.

For the final proposal, I'm going with "Обмен валют — Waverate" as the title since "обмен валют" has strong search metrics with a KEI of 2.93 and good traffic, while keeping the brand name for recognition. The subtitle will highlight the converter, offline capability, and charts feature.

Now I'm checking the keyword list to make sure there's no overlap with what's already in the title and subtitle — the keywords include currency codes and related terms like курс, доллар, евро, рубль, калькулятор, история, and various currency names, all of which are distinct from the main messaging.

Since the ranking data didn't come through, I'm working with the current live keywords the app already ranks for and makingstrategic swaps — dropping бат to stay within character limits while adding курс and дирхам as stronger alternatives. I'm finalizing the keyword list by keeping all the current terms that are feature-honest, adding "курс" as an important head term and "дирхам" for UAE relevance, which gives me 17 total keywords to work with. Continuing the character count through the remaining currencies and terms, tracking the cumulative total as I add each word and comma. Verifying the character count without "бат" — each currency keyword plus separators adds up to exactly 99 characters, which fits the constraint perfectly.

Now I'm ordering the keywords by priority, starting with "курс" as the head term that'll help with "курс валют" rankings, followed by "калькулятор" for its search volume, then "история" for the rate history feature, and arranging the currencies by search demand — "доллар" and "евро" first since they're most searched by Russian users, then "рубль" as the home currency, with "тенге" and "юань" for regional relevance, and "дирхам" for UAE trade importance. Continuing with the remaining currencies and verifying the final keyword list with character counts to ensure it fits within the limit. I'm finishing the character count for the currency list and now moving into the JSON structure, being careful to avoid restricted terms like cryptocurrency, forex trading, money transfers, and smartwatch features while formatting the output properly.

Writing JSON output... I'm rounding out the keywords list with 'курс' to pair with the title's 'валют' and index the high-traffic phrase 'курс валют', keeping 'калькулятор' and 'история' since they reflect actual features, adding major currency names from the metadata plus 'дирхам' for the UAE market, and including English variants like 'converter' and 'usd' to capture cross-language searches. Verifying the JSON structure and character counts for the title and subtitle fields. The title comes in at 22 characters with the em dash, which fits perfectly. I'm ready to finalize this.