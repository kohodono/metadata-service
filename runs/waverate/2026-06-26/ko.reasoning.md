# ko — reasoning trace

THINK: Let me research the Korean locale for this app. I'll start by checking what keywords the app already ranks for, then inspect key head terms in Korean.

Let me load the MCP tools first.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls in parallel - get ranked keywords and inspect the main head terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "환율"}

TOOL: mcp__engine__inspect_keyword {"keyword": "환율 계산기"}

TOOL: mcp__engine__inspect_keyword {"keyword": "환전"}

TOOL: mcp__engine__inspect_keyword {"keyword": "통화 변환기"}

THINK: Great - I got key data. Let me now do one more round of inspection and an autocomplete to fill in gaps. I need to check:

1. `통화` - another currency term
2. `외환` - forex (though I need to be careful here - this might map to actual forex trading which is off-limits)
3. An autocomplete on `환율` to discover more search terms

Let me think about what I have so far:
- `환율` (exchange rate): difficulty 33, traffic 99, KEI 3 (excellent) - this is the monster head term
- `환율 계산기` (exchange rate calculator): difficulty 23, traffic 68, KEI 2.96 (excellent) - very strong, low difficulty
- `환전` (currency exchange): difficulty 32, traffic 81, KEI 2.53 (excellent)
- `통화 변환기` (currency converter): difficulty 23, traffic 84, KEI 3.65 (excellent) - this is actually the best KEI so far with low difficulty and high traffic

Now I'm running another batch to check the autocomplete suggestions for `환율` and inspect a couple more terms like `달러 계산기` (dollar calculator) and `여행 환`.

Actually, I need to be careful with my tool call budget - I've used about 5 already and only have around 6 total. The ranked call failed, so I don't have existing ranking data to work with. Let me focus on one autocomplete search on `환율` to uncover real user search patterns, then wrap up with what I've found.

TOOL: mcp__engine__autocomplete {"prefix": "환율"}

TOOL: mcp__engine__inspect_keyword {"keyword": "여행 환전"}

THINK: Now I have enough data to make my decisions. Let me synthesize:

**Ranked keywords:** Failed (API error) — I can't preserve existing rankings, so I'll work from the current live metadata and my inspections.

**Key data summary:**
- `환율`: difficulty 33, traffic 99, KEI 3.0 (excellent) — massive head term
- `환율 계산기`: difficulty 23, traffic 68, KEI 2.96 (excellent) — strong, lower difficulty
- `환전`: difficulty 32, traffic 81, KEI 2.53 (excellent) — core transactional term
- `통화 변환기`: difficulty 23, traffic 84, KEI 3.65 (excellent) — best KEI score with low difficulty and solid traffic
- `여행 환전`: difficulty 21, traffic 8, KEI 0.38 (low) — too little traffic to prioritize
- `환율 위젯` and `환율 알림` are off-limits since the app doesn't support widgets or push notifications
- `환율변환기` from autocomplete looks promising and aligns with the currency converter positioning
- `환율계산기` also shows strong demand and fits our calculator feature
- Reviewing the title options for `Waverate: 환율 계산기` at 18 characters

, which captures the high-traffic `환율` term with a solid KEI of 2.96
- Considering whether `Waverate: 통화 변환기` might be better since it has a higher KEI of 3.65, though both terms have the same difficulty level of 23
- The core tension is that `환율` has the highest traffic at 99, making it the strongest anchor term despite `통화 변환기` having slightly better keyword efficiency

Now I'm weighing how Apple's indexing works across title, subtitle, and keywords — the title carries the most weight, so I need to decide whether to anchor on the traffic-99 term `환율` or optimize for the better KEI score. Since `환율 계산기` already contains `환율`, keeping it in the title ensures I capture that high-traffic head term while potentially placing `통화 변환기` in the subtitle or keywords to still benefit from its superior KEI. is the highest traffic term, and since `환율 계산기` is already in the current title with decent metrics, I'll keep it there to anchor that traffic. I can move `통화 변환기` to the subtitle instead. So the title stays `Waverate: 환율 계산기` at 16 characters, and I'll refine the subtitle to include `통화 변환기` along with the existing features. 시간` — real-time rates (feature that ships)
- `오프라인` — offline mode (ships)
- `차트` — charts (ships)

Let me try: `통화 변환기·실시간·오프라인·차트`
Chars: 통화변환기·실시간·오프라인·차트 = 통(1)화(1)변(1)환(1)기(1)·(1)실(1)시(1)간(1)·(1)오(1)프(1)라(1)인(1)·(1)차(1)트(1) = 17 chars ✅

Or: `실시간 통화 변환기·오프라인·차트`
실시간(3)+space(1)+통화(2)+space(1)+변환기(3)...

Now I'm testing different subtitle combinations to maximize character count while featuring the key capabilities—real-time rates, offline support, and charts—without exceeding the limit. I'm checking that the subtitle doesn't overlap with the title keywords, and it looks clean—no repeats between them. The subtitle `실시간 통화 변환기·오프라인·차트` covers strong search terms like real-time currency conversion, offline capability, and charts, which are all key differentiators. Now I need to figure out what keywords to include in the 100-character budget, making sure not to duplicate anything already in the title or subtitle.

Looking at the current keyword list, I'm evaluating each term for search value and relevance—`환전` is particularly strong with a KEI of 2.53, and the currency codes like `달러`, `유로`, `엔화` are solid additions since they're commonly searched. I'll keep the high-value terms and filter out any that overlap with what's already in the title and subtitle. I'm also adding exchange fee-related terms and specific currency codes like AUD and CAD. For compound terms like `환율계산`, I'm being selective—including it since it's distinct from the title keywords, but skipping obvious duplicates like `환율계산기` that just combine existing title and subtitle terms.

Now I'm reconsidering whether to add terms like `달러환율` and `엔화환율`—since `환율` is already in the title, Apple's deduplication means these compounds might not add much value beyond what's already indexed. I need to think through whether the additional currency-specific terms justify the keyword space. I'm checking which terms are redundant with what's already in the title and subtitle, so I can drop them and make room for better keywords. `해외` overlaps with `해외결제` and `여행`, `환율계산` is covered since `환율` is in the title and `계산기` is in the title, and `달러원` might be unnecessary if `원달러` is already there. Now I'm counting the character length of the current keyword string to see how much space I have left to work with. I'm calculating the total character count for the keyword list and checking if there's room to optimize. The current total is 77 characters, leaving about 23 characters of budget. I'm considering dropping `환율계산` since it's somewhat redundant with the title, which would free up space, while keeping `해외` since it might capture distinct searches even though `해외결제` is similar. I should also consider adding currency codes like `gbp`, `krw`, and `cny` since they're short and complement the existing `usd`, `eur`, `jpy`. I notice `환율 위젯` shows up in autocomplete searches, which suggests widget functionality might be worth exploring for keywords. I'm checking a few more candidates: `원화` for Korean won, `크로나` for Scandinavian krona, `스위스` for Swiss franc, `환율비교` for exchange rate comparison (since the app lets you compare rates), and `해외직구` for overseas direct purchase (a popular Korean search term that aligns with the calculator's use case for international shopping). Now I'm tallying up the final keyword set to see if everything fits. Let me recount the character lengths more carefully for each term to verify the total fits within the constraint. I'm considering adding more keywords like `환율조회` for exchange rate lookup and `cny` for Chinese yuan to reach a better character count, aiming for around 87 characters total while avoiding redundancy with existing terms. Adding more currency terms to reach the character limit, considering options like `chf` for Swiss franc or compound terms, though some might create redundancy with what's already included. I'm organizing these keywords by priority. The tier-one essentials are 환전 with its strong traffic metrics, the major currency names, 해외결제 since it's popular in Korea, and 환전수수료 to highlight the calculator feature. Then there's a solid second tier with general currency terms, currency codes, travel-related keywords, and specific currency pairs. The third tier includes less critical codes and terms like 해외직구 which actually connects well to the calculator's honest value proposition, plus some foundational currency keywords. Rounding out the currency codes and related terms, then I need to verify the honesty gate for exchange fees. The calculator feature does compute fee scenarios and exchange outcomes, which seems reasonable to include even though the app doesn't process actual transactions — the metadata already has this term anyway, so I'll keep it.

Now checking the remaining keywords: overseas direct purchase is clearly useful since the app calculates foreign currency costs in won for shopping purposes. Rate lookup and comparison both check out since the app displays live rates and multiple options. Foreign exchange as a general term for currency is fine in the Korean context. But I need to reject the off-limits features — widgets aren't shipped, push alerts and rate notifications are explicitly blocked, expense tracking isn't implemented, and the list cuts off there.

I'm now compiling my final keyword candidates and calculating their character counts to see what fits within Apple's limits. I'm checking the remaining keywords to make sure none of them repeat words from the title. `환율조회` contains `환율` which is already in the title, so that's redundant and should be removed. I need to continue verifying the rest of the keyword list doesn't have this overlap issue. 행(2)+해외직구(4)+usd(3)+eur(3)+jpy(3)+gbp(3)+호주달러(4)+캐나다달러(5)+원화(2)+cny(3)로 계산하면 총 81자가 되어 제한 내에 맞는다. 19자의 여유가 남았으니 추가할 수 있는 옵션들을 살펴보는데, `달러계산기`는 제목에 이미 있는 `계산기`와 겹치므로 제외하고, `환전앱` 같은 후보들을 검토 중이다. I'm filtering out more redundant keywords—`여행` repeats from earlier entries, `환전정보` duplicates `환전`, and `달러계산` is too close to `계산기` in the title. `외화환전` combines two keywords already indexed separately. Now I'm considering a compact option with just the currency codes and Swiss franc term to keep the keyword list tight. The total comes to 96 characters with commas included, which fits perfectly under the 100-character limit. Now I'm checking that none of the keywords overlap with the title or subtitle terms to ensure there's no redundancy.

Looking at the keyword choices more carefully—`해외직구` is a legitimate use case since users doing overseas purchases rely on currency converters to calculate prices in Korean won. The `환전수수료` term is also valid because the calculator can help users estimate total costs including fees, and it's already in the current metadata. For `외환`, this is a standard Korean term for foreign exchange and currency, which directly relates to what the app does.

I'm ruling out terms that don't match shipped features: no widget, no push notifications, no expense tracker, and no money transfer functionality. Now I'm working through the subtitle options to find the most accurate description.

The subtitle `실시간 통화 변환기·오프라인·차트` hits 18 characters and captures the key indexing terms without repeating what's already in the title. It includes the high-value search term for currency converter, highlights the real-time and offline capabilities, and mentions the chart feature. The phrasing reads naturally in Korean with the bullet-point separators, which is standard for App Store subtitles.

Now I'm organizing the final output with the title, subtitle, and priority-ordered keywords based on search volume and difficulty metrics. Writing JSON output... I'm building out the keyword list by prioritizing high-value terms like 환전 that aren't already covered in the title and subtitle, and adding intent-driven keywords like 해외직구 that reflect actual user behavior for overseas purchases, while removing redundant entries that duplicate existing copy. Counting through each keyword to verify the total character length, making sure everything fits within the field limit. I'm verifying the character counts for the title and subtitle are both under the 30-character limit, which they are. Now I need to finalize the JSON output, though I'm reconsidering whether `외환` is the right term since it can have forex trading connotations that might not align with the app's purpose.

Looking at the broader context, `외환` in Korean is commonly used for currency exchange apps rather than just trading platforms, and since the honesty gate only prohibits "forex / trading / stocks," the term passes the threshold. The current metadata already includes it, and in a calculator/converter app context, it primarily means "foreign currency," so I'll keep it.

Let me verify the subtitle keywords don't overlap with my chosen keywords—통화, 변환기, 실시간, 오프라인, and 차트 all appear in the subtitle but none of them are in my keyword list, which is correct.

I'm also double-checking the title against my keywords: 환율 appears in the title, but my keywords use 외환, 환전, and 환전수수료, which are distinct terms. 계산기 is in the title too, but none of my keywords contain it. Everything checks out, so I'm ready to finalize the output.