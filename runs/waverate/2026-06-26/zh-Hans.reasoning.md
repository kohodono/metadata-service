# zh-Hans — reasoning trace

THINK: Let me research the zh-Hans (Chinese Simplified) locale for the CN storefront. I'll start by checking existing rankings and then inspect key terms.

First, let me load the tool schemas I need.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me call appfigures_ranked to see existing traction, and simultaneously inspect some key head terms for zh-Hans/CN locale.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "汇率转换器"}

TOOL: mcp__engine__inspect_keyword {"keyword": "货币换算"}

TOOL: mcp__engine__inspect_keyword {"keyword": "汇率计算器"}

THINK: Great data so far! Let me analyze what I have:

1. `汇率转换器` (exchange rate converter): difficulty 24, traffic 63, KEI 2.63 - excellent
2. `货币换算` (currency conversion): difficulty 21, traffic 82, KEI 3.90 - **excellent** - this is the standout
3. `汇率计算器` (exchange rate calculator): difficulty 29, traffic 82, KEI 2.83 - excellent

The appfigures_ranked failed due to account limitations.

Now I should inspect a couple more terms and maybe run autocomplete to see what users search for.
I'll check some head terms like `换汇` and `外汇汇率`, plus run autocomplete on `货币` to see what people are actually searching for.

TOOL: mcp__engine__inspect_keyword {"keyword": "汇率查询"}

TOOL: mcp__engine__autocomplete {"prefix": "货币"}

THINK: Great data! Let me analyze everything:

**Keyword scores:**
1. `货币换算` - difficulty 21, traffic 82, KEI 3.90 ← **standout winner**
2. `汇率计算器` - difficulty 29, traffic 82, KEI 2.83 ← high traffic
3. `汇率查询` - difficulty 26, traffic 69, KEI 2.65 ← decent
4. `汇率转换器` - difficulty 24, traffic 63, KEI 2.63 ← already in title

**Autocomplete discoveries (from `货币` prefix):**
Looking at the autocomplete results, I'm seeing several relevant variations like `货币汇率`, `货币兑换`, `货币转换`, `货币换算器`, `货币计算器`, and `货币转换器` that all fit the scope. I need to filter out `货币交易平台` since that ventures into trading territory, and `货币基金` since that's investment-focused.

For the title optimization, I'm comparing the keyword metrics—`货币换算` has the strongest performance with a KEI of 3.90 and traffic of 82 with only difficulty 21, while the current title's `汇率转换器` has lower traffic at 63 and KEI of 2.63. I'm considering whether to anchor the title around `货币换算` or `汇率计算器` since both have traffic of 82, and I'm exploring options like `Waverate · 货币换算计算器` to capture the higher-value head term. I'm comparing `货币换算` versus `汇率计算器` as the primary keyword anchor—`货币换算` has better SEO metrics with a KEI of 3.90 and lower difficulty at 21, so I'll prioritize that. I could combine them in the title as `Waverate·货币换算计算器` which stays well under the character limit. I'm leaning toward Option A since it anchors the highest-value keyword. For the subtitle, I need to avoid repeating `货币换算` and `计算器` from the title, but I should be mindful that `汇率` overlaps with other autocomplete suggestions, so I'll need to balance keyword coverage without redundancy. I'm checking the character count for the subtitle — it fits within the limit. But I notice `换算` would duplicate the title, so I should avoid repeating it and find alternative features to highlight instead. I'm checking whether `实时汇率查询` works as a single phrase without a separator, and confirming it's 6 characters. The subtitle `实时汇率查询·离线·走势图` totals 13 characters and captures the key terms. Now I need to identify which words to exclude from the keywords list since they already appear in the title and subtitle. I'm also pulling in multi-currency and travel-related terms like 多币种, 出国换汇, and 旅游 to capture those search intents, plus specific currency codes (美元, 欧元, 日元, etc.) for direct lookups. From autocomplete data, I'm seeing strong variants like 货币兑换, 货币汇率, and 货币换算器 that deserve inclusion, along with 汇率计算器 which wasn't yet in the keyword set.

Now I'm prioritizing by traffic and KEI value—汇率计算器 ranks high at 82 traffic with a 2.83 KEI, so that's going in first. I'm also considering medium-priority terms like 外币, 兑换, and 币种转换 to cover different angles of the currency exchange intent, while being mindful that the downstream code will handle any overlaps. I'm reconsidering whether to keep `旅行` (travel) in the subtitle since it's a strong differentiator for the currency converter's travel use case. I'm weighing different subtitle options that balance the key features—real-time rates, offline capability, and rate charts—while potentially preserving the travel angle, though each combination has different character counts and trade-offs.

For the keywords, I need to be careful not to repeat terms already in the title like `货币换算`, `换算`, `计算器`, and `货币` to avoid redundancy.

Looking at what would add real value: `汇率计算器` has solid traffic and isn't covered yet, `货币兑换` captures an important autocomplete signal with `兑换` being new, `汇率转换器` frees up a previously used term, and then `货币转换器`, `货币汇率`, `外币`, `出国换汇`, and `旅游` round out the list with either autocomplete signals or feature-specific use cases like travel and foreign currency display.

Then I'm adding specific currency pairs—`美元`, `欧元`, `日元`, `英镑`, `港元`, `人民币`, `韩元`, `澳元`, `加元`, `印度卢比`—since these are high-intent searches, plus `多币种` for the multi-currency feature and `货币换算器` as an autocomplete variant. I should skip `汇率` standalone since it's already in the subtitle.

Now I'm narrowing down to the highest-value keywords: `汇率计算器` has the best search volume, followed by `货币兑换`, `汇率转换器`, `货币转换器`, `货币汇率`, `外币`, and `出国换汇` for travel-related conversions.

Then I'm adding more specific use cases like `旅游`, `多币种`, and the core action verbs `兑换` and `换汇`. I'm also including feature-focused terms like `币种转换`, then major currency codes—USD, EUR, JPY, GBP, HKD, CNY, KRW, AUD, CAD, and INR—to capture currency-specific searches. That gives me 22 candidates total, and I'm now calculating how they'll pack into the 100-character limit. I'm calculating the character count with separators and checking it against the target length. I've also identified several terms to reject for policy reasons—trading platforms, investment products, cryptocurrency, and money transfer services are all off-limits. Now I'm reconsidering the title format and whether the current version or a proposed alternative better fits the character constraints. The indexing looks solid with this approach — `货币换算计算器` in the title captures multiple search variations efficiently. I'm keeping the brand name "Waverate" prominent and finalizing the metadata: title at 16 characters, subtitle at 13 characters, with keywords ordered by priority. I'm also confirming that travel-related terms like `旅游` and `出国换汇` belong in keywords since they represent a genuine use case for the app.

Since the ranking data didn't come through, I'm making sure all the existing keywords that meet the honesty standard are preserved or superseded by stronger alternatives — terms like `换算`, `计算器`, `货币换算`, `币种转换`, and the major currency codes should all stay in the list. I should add `日元汇率` and `欧元汇率` as lower-priority keywords since their individual components are already covered in the subtitle and keywords, though the compound terms might capture additional search intent.

Since the ranked data isn't available, I'll rely on the current keywords that pass the honesty check and build the final list around the strongest new terms like `汇率计算器`, `货币兑换`, and `汇率转换器`, while keeping existing honest keywords like `外币`.

Now I'm adding the remaining existing keywords that are honest and relevant—these include common currency names like `美元`, `欧元`, `日元`, and broader terms like `兑换`, `换汇`, and `多币种` that already have traction.

I've got 24 keywords total, and the downstream code will handle packing them based on priority. Let me verify the title and subtitle character counts are within limits before finalizing the JSON response.