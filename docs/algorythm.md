# ASO Keyword Replacement Algorithm

Use this algorithm every **3–4 weeks** for each locale.

Goal: replace weak keywords without losing useful ranking signals.

---

## 1. Track each keyword

Create a table with these columns:

| Column | Meaning |
|---|---|
| Keyword | The keyword or phrase |
| Popularity | Search volume / popularity score |
| Difficulty | Competition score |
| Current Rank | Current app rank for this keyword |
| Best Rank | Best historical rank |
| Trend | Improving, stable, or falling |
| Relevance | How closely it matches the app |
| Intent | How likely the user is to install |
| Combination Value | How well it combines with other words |
| Decision | Keep, test, or replace |

---

## 2. Score each keyword

Use this formula:

```text
Score =
Popularity * 2
- Difficulty * 0.8
+ Relevance * 10
+ Intent * 10
+ CombinationValue * 8
+ RankSignal
```

---

## 3. Manual scoring values

### Relevance: 0–5

| Score | Meaning |
|---:|---|
| 5 | Exact app function |
| 4 | Strongly related |
| 3 | Related but not core |
| 2 | Weakly related |
| 1 | Very broad |
| 0 | Irrelevant |

Examples:

```text
"währungsrechner" = 5
"wechselkurs" = 5
"reise" = 4
"preise" = 1
```

---

### Intent: 0–5

| Score | Meaning |
|---:|---|
| 5 | User likely wants this exact app |
| 4 | Strong install intent |
| 3 | Medium intent |
| 2 | Informational intent |
| 1 | Weak intent |
| 0 | No install intent |

Examples:

```text
"offline currency converter" = 5
"exchange rate calculator" = 5
"euro dollar" = 4
"prices" = 1
```

---

### Combination Value: 0–5

How useful the word is for creating keyword combinations.

| Score | Meaning |
|---:|---|
| 5 | Combines with many important words |
| 4 | Combines with several useful words |
| 3 | Some useful combinations |
| 2 | Few useful combinations |
| 1 | Mostly standalone |
| 0 | No useful combinations |

Examples:

```text
"wechselkurs" = 5
"offline" = 5
"euro" = 4
"dollar" = 4
"diagramm" = 2
"jpy" = 1
```

---

## 4. RankSignal

```text
+20 if rank is 1–20
+10 if rank is 21–50
+5  if rank is 51–100
+5  if trend is improving
0   if not ranked yet but newly added
-10 if not ranked for 2+ metadata cycles
```

---

## 5. Decision rules

### Keep

Keep a keyword if:

```text
Score >= 70
```

Or if it is strategically important, for example:

```text
currency converter
währungsrechner
exchange rate
wechselkurs
euro
dollar
offline
travel
```

---

### Test one more cycle

Keep for one more update if:

```text
Score is 50–69
```

Especially if:

```text
rank is improving
keyword is relevant
keyword helps form important combinations
```

---

### Replace

Replace if:

```text
Score < 50
```

Especially if:

```text
not ranked for 2+ cycles
low popularity
high difficulty
weak relevance
weak install intent
poor combination value
```

---

## 6. Replacement rules

Do not replace the whole keyword field at once.

Each metadata update:

```text
Replace only 20–30% of keywords
```

This makes it easier to understand what caused ranking changes.

---

## 7. Simple decision tree

```text
Is keyword ranked top 30?
    Keep, unless popularity is useless and it does not convert.

Ranked 31–100 and improving?
    Keep for one more cycle.

Ranked 31–100 and falling?
    Replace unless relevance is very high.

Not ranked?
    Keep only if it forms important combinations.

Not ranked for 2 metadata updates?
    Replace.

High popularity but high difficulty?
    Keep only if it is core.

Low popularity + no rank + weak intent?
    Remove immediately.
```

---

## 8. Best target profile

Look for keywords with this profile:

```text
Popularity: 10–35
Difficulty: under 40–50
Relevance: high
Intent: high
Combination value: high
```

Avoid chasing only the biggest keywords first.

Better path:

```text
low/mid difficulty keyword
→ first rankings
→ better conversion
→ stronger keyword authority
→ broader keywords
```

---

## 9. Example: German WaveRate keywords

Current keywords:

```text
euro,dollar,yen,jpy,verlauf,diagramm,preise,umrechnen,ausland,gbp,franken,wechselkurs,rubel,yuan
```

### Likely keep

```text
euro
dollar
yen
verlauf
umrechnen
franken
wechselkurs
rubel
```

### Likely replace

```text
jpy
gbp
yuan
preise
diagramm
ausland
```

### Possible additions

```text
usd
eur
wechselkurse
geld
devisen
reise
kurse
offline
```

---

## 10. Suggested German test set

```text
euro,dollar,usd,eur,wechselkurs,wechselkurse,umrechnen,geld,devisen,reise,offline,verlauf,franken,rubel,yen
```

Alternative:

```text
euro,dollar,usd,eur,wechselkurs,wechselkurse,kurse,devisen,geld,reise,offline,verlauf,franken,rubel,yen
```

---

## 11. Metadata update checklist

Before replacing keywords, check:

```text
1. Did the keyword rank?
2. Did the rank improve?
3. Is popularity meaningful?
4. Is difficulty realistic?
5. Does the keyword match the app?
6. Does the user have install intent?
7. Does it combine with title/subtitle words?
8. Has it failed for 2+ cycles?
9. Is it core enough to keep anyway?
10. What exact replacement will be tested?
```

---

## 12. Core principle

Do not optimize for ranking alone.

Optimize for:

```text
keyword relevance
+ install intent
+ realistic difficulty
+ useful combinations
+ conversion
```

Ranking for a low-intent keyword is less valuable than ranking lower for a keyword that brings users who actually install.
