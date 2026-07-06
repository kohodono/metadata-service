# ja — reasoning trace

THINK: Let me research the Japanese locale for App Store Optimization. I'll start by fetching the tools I need and then doing the research.

First, let me load the tool schemas for the Applyra tools.

TOOL: ToolSearch {"query": "select:mcp__engine__appfigures_ranked,mcp__engine__inspect_keyword,mcp__engine__autocomplete"}

THINK: Now let me make the initial research calls. I'll call appfigures_ranked to see existing traction, and simultaneously inspect a few key Japanese head terms for currency/exchange rate apps.

Key Japanese terms to inspect:
1. 為替レート (kawase rēto) - exchange rate
2. 通貨換算 (tsūka kansan) - currency conversion
3. 両替 (ryōgae) - currency exchange
4. 外貨換算 (gaika kansan) - foreign currency conversion

Let me call appfigures_ranked and inspect a few head terms simultaneously.

TOOL: mcp__engine__appfigures_ranked {}

TOOL: mcp__engine__inspect_keyword {"keyword": "為替レート"}

TOOL: mcp__engine__inspect_keyword {"keyword": "通貨換算"}

TOOL: mcp__engine__inspect_keyword {"keyword": "両替"}

THINK: The ranked keywords call failed. Let me now inspect a couple more head terms and do an autocomplete call. I already have great data on three key terms:

- 為替レート: difficulty 40, traffic 100, KEI 2.5 (excellent) - THE top head term
- 両替: difficulty 36, traffic 96, KEI 2.67 (excellent) - very strong
- 通貨換算: difficulty 33, traffic 74, KEI 2.24 (excellent) - good, lower difficulty

Now I should inspect a couple more terms:
- 外貨換算 and 海外旅行 are already showing up in the keywords
- リアルタイム為替 looks promising for real-time exchange searches

Let me pull data on 外貨換算 while running an autocomplete on 為替 to see what people are actually searching for.

TOOL: mcp__engine__inspect_keyword {"keyword": "外貨換算"}

TOOL: mcp__engine__inspect_keyword {"keyword": "海外旅行"}

TOOL: mcp__engine__autocomplete {"prefix": "為替"}

THINK: Now I have enough data to make my decisions. Let me analyze what I have:

## Keyword Research Summary

**Head terms inspected:**
| Term | Difficulty | Traffic | KEI | Level |
|------|------------|---------|-----|-------|
| 為替レート | 40 | 100 | 2.5 | excellent |
| 両替 | 36 | 96 | 2.67 | excellent |
| 通貨換算 | 33 | 74 | 2.24 | excellent |
| 外貨換算 | 27 | 66 | 2.44 | excellent |
| 海外旅行 | 52 | 78 | 1.5 | excellent |

Looking at the autocomplete suggestions for 為替, I'm seeing some strong opportunities. The "free exchange rate" modifier is useful, and "exchange rate calculator" is particularly promising since it aligns with a feature I can build. The chart-related suggestion maps well to a visualization feature too.

Now I'm analyzing which terms to prioritize. 為替レート has solid traffic at 100 with a KEI of 2.5, which is why it's currently in the title. But 両替 is actually performing better with a KEI of 2.67 and 96 traffic while being easier to rank for at difficulty 36. Between the two currency conversion terms, 外貨換算 edges out 通貨換算 with a better KEI of 2.44 despite slightly lower traffic, and it's notably easier to rank for.

海外旅行 is a tricky one — it's a relevant use case since travelers do use the app, but the difficulty is quite high at 52 relative to its KEI of 1.5, so it's lower priority. The current title "Waverate: 為替レート・通貨換算" is actually performing well since it captures the top traffic term and a solid secondary keyword, though I need to verify the character count to see if there's room to optimize further. the title already captures the top search term effectively. For the subtitle, I'm noticing there's some overlap between "ライブ為替" and the "為替レート" in the title, so I should consider whether listing both creates redundancy or strengthens the keyword coverage. I'm noticing that 為替チャート is a legitimate search term, so I should make sure chart or graph functionality appears somewhere in the metadata. Looking at the title options, I could swap 通貨換算 for 両替計算機 since 両替 has stronger metrics (traffic 96, KEI 2.67) compared to what's currently there, though 為替レート remains the anchor term at traffic 100.

The real challenge is deciding which high-value terms belong in the title versus subtitle versus keywords—since 両替 has the best KEI score, it deserves prominent placement, but 為替レート's traffic dominance means it has to stay in the title. I'm noticing that "為替計算機" appears in autocomplete searches and maps directly to the calculator feature, so that's worth capturing in the keywords. Let me finalize the title as "Waverate: 為替レート・両替" at 18 characters, which covers the high-traffic 100 term while leaving room for strategic keyword placement. I'll go with option 2 since 両替 has better metrics and higher search volume, letting 通貨換算 move to the subtitle or keywords instead. For the subtitle, I'm considering "通貨換算・外貨計算・オフライン" to capture that traffic while adding new value, though I need to check if 外貨計算 creates redundancy with 外貨換算 in the keywords. I'm reconsidering whether the subtitle should prioritize keywords or readability. Testing "外貨換算・チャート・オフライン対応" as a more natural option that still captures the high-value keyword 外貨換算 along with チャート and the offline feature. I'm settling on the final structure: the title "Waverate: 為替レート・両替" with subtitle "通貨換算・チャート・オフライン対応" keeps the key terms separated without repetition. Now I'm building out the keywords list, focusing on terms that complement what's already in the title and subtitle—things like 外貨換算, 計算機, 海外旅行, and リアルタイム that add discovery value without duplicating the main messaging. I see the key insight now — Apple's algorithm combines words across different fields to create indexed phrases, so I don't need to repeat individual words, but I should focus on adding new unique words that will form valuable phrase combinations. Adding 外貨 to keywords works with 換算 from the subtitle to create the searchable phrase 外貨換算, and 計算機 combines with 為替 from the title to hit the autocomplete term 為替計算機.

For the remaining keywords, I'm weighing use-case terms like 海外旅行 (high user intent despite the difficulty score), currency-specific terms like ドル, 円, ユーロ, ポンド, and popular Japanese currency pairs like ドル円 and ユーロ円. I'm also considering feature-related terms: グラフ as a synonym for チャート (which is already in the subtitle), 履歴 for the rate history feature, and コンバータ as an alternative converter term. Since チャート is already indexed, adding グラフ gives me another way users might search for the charting capability.

The real opportunity is 外貨 — when combined with 換算 from the subtitle, it forms 外貨換算 with a difficulty of just 27 and strong traffic at 66, giving a KEI of 2.44. That's the lowest difficulty I've found, so prioritizing 外貨 in the keywords makes strategic sense even though 換算 is already in the subtitle. Adding more currency codes and reconsidering redundancies—since 為替換算 and 通貨換算 are already formed by combining title and subtitle elements, I don't need to include them explicitly as keywords. グラフ機能で履歴表示を実現できるし、リアルタイム更新も重要な機能だから優先度を上げるべき。海外旅行は検索ボリュームが高いから含める価値があるけど、通貨コード（ドル、円、ユーロなど）はApp Storeでの検索意図が低いかもしれないから、既存のキーワードで十分なトラクションが出ているなら無理に追加する必要はないかもしれない。

サブタイトルの見直しが必要で、現在の「ライブ為替」は題目の「為替」と重複しているから、新しい「通貨換算・チャート・オフライン対応」の方が効果的。「履歴」はキーワードに移動させるべき。また、「為替計算」を完全なフレーズとしてキーワードに入れるのではなく、Appleが複数フィールドの単語を組み合わせるという仕様を活用して、題目の「為替」と「計算」だけで十分にインデックスされるはず。

次に、却下すべき用語を確認している。「為替アラート」「仮想通貨」「ビットコイン」「送金」「FX」などはアプリの機能に含まれていないか、規約違反になるため使用不可。一方、「リアルタイム」「チャート」「オフライン」「計算機」「両替」といった用語は、アプリの実際の機能と正確に対応しているから問題ない。

タイトルとサブタイトルの文字数を確認中。タイトル「Waverate: 為替レート・両替」は18文字、サブタイトル「通貨換算・チャート・オフライン対応」は17文字で、どちらも30文字以内の制限をクリアしている。タイトルとサブタイトル間に重複する単語がないことも確認している。

キーワード候補の中で、タイトルやサブタイトルに既に含まれている単語がないかチェック中。外貨、計算機、グラフ、リアルタイム、海外旅行、履歴、ドル円、ユーロ円、コンバータなど、すべてのキーワード候補が重複していないことを確認している。

ただ、サブタイトルの「対応」という単語が少し曖昧だと感じているので、もっと意味のある言葉に変更できないか検討中。「通貨換算・チャート・オフライン」だけでも十分シンプルで、「オフライン」という機能だけで十分伝わる。そこに「履歴」を加えるか、別の単語を組み合わせるか、どの構成が最適かを判断している。 I'm exploring whether "外貨" alone feels incomplete in a subtitle context, so I'm testing "外貨換算・通貨計算・オフライン対応" instead—that's 17 characters and captures the high-difficulty phrase "外貨換算" as a complete term while covering the calculator and offline features, though this creates overlap with "計算" appearing in both the subtitle and keywords. I need to clarify whether 計算機 should be included as a keyword even though 計算 appears in the subtitle. Since Apple indexes full word tokens rather than character combinations, 計算機 (calculator) is distinct from 計算 (calculation), so I should include it in keywords. Let me settle on a subtitle that captures the strongest terms—Option A with "通貨換算・チャート・オフライン対応" owns the high-traffic currency conversion term, the chart feature, and the offline capability. I'm going with Option A. The title will be "Waverate: 為替レート・両替" to capture the high-traffic 為替レート term and the best-performing 両替 keyword, while the subtitle shifts to "通貨換算・チャート・オフライン対応" to preserve the 通貨換算 traffic, highlight the chart feature through 為替チャート autocomplete, and keep the offline capability. For keywords, I'm prioritizing 外貨 first since it combines with 換算 in the subtitle to unlock the 外貨換算 search term.

Now I'm layering in the remaining keywords strategically: 計算機 and 計算 unlock calculator-related searches like 為替計算機, グラフ serves as a chart synonym without repeating チャート, リアルタイム emphasizes live rates, and 履歴 covers the history feature. I'm also including high-traffic use-case terms like 海外旅行 and 旅行, popular currency pair searches like ドル円 and ユーロ円, plus positioning keywords like コンバータ and individual currency names ドル, 円, and ユーロ.

I'm adding the ASCII currency codes USD and EUR for broader search coverage, while deliberately excluding terms like 為替アラート (push notifications), 仮想通貨 and ビットコイン (crypto), FX (forex trading), and 送金 (money transfer) since they fall outside the scope of a currency converter. Now I'm reconsidering the title itself—swapping 通貨換算 for 両替 since 両替 has higher search traffic (96 vs 74), which should improve discoverability.