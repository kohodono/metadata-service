# Review aso-service для WaveRate ASO

Дата: 2026-06-26

Цель review: понять, насколько текущий сервис подходит для автоматизации ротации ключевых слов App Store для WaveRate, что уже сделано правильно, где логика может ошибаться, и какие best practices стоит добавить перед полуавтоматическим или автоматическим write-back.

Обновление после первых P1-правок: добавлен единый locale market mapping (`aso/markets.py`), post-agent validation (`aso/engine/validation.py`), discovery локалей из ASC metadata + локальных переводов (`aso/locales.py`), protected-winners model (`aso/engine/protection.py`) и ASC Analytics слой для baseline/follow-up measurement (`aso/clients/asc_analytics.py`). Ниже сохранены исходные риски и желаемая целевая архитектура; часть пунктов теперь помечена как начатая/частично закрытая.

Короткий вывод: текущий сервис уже полезен как генератор ASO-предложений, но пока это не полноценная система ротации ключей. Ему не хватает жесткой deterministic-валидации после агента, измерительного контура, явной защиты победителей и более широкого discovery-слоя.

## Статусы

- `[DONE]` — закрыто кодом и/или проверено live.
- `[PARTIAL]` — есть рабочий слой, но остались важные ограничения.
- `[TODO]` — еще не реализовано.

## Что уже хорошо

1. Разделены роли агента и детерминированного кода.

   Агент выбирает стратегию: какие head terms проверять, какой framing выбрать, какие кандидаты поставить выше. Код отвечает за механику App Store: лимиты, дедупликацию, overlap title/subtitle/keywords, stem-дубли.

2. Applyra payload правильно обрезан.

   Вместо сырого MCP-ответа на много килобайт сервис ходит в REST и возвращает только difficulty, traffic, KEI и related keywords. Это правильная архитектура для агентного workflow: меньше replay-токенов, меньше шума, быстрее reasoning.

3. Исправлена важная ошибка с Applyra tracked keywords.

   Applyra tracked keywords - это только вручную добавленные ключи, а не источник новых идей. В коде это теперь используется как fallback-защита текущих победителей, а новые идеи берутся из `related` и `autocomplete`.

4. Есть same-language leak check.

   Это важная App Store-специфика: `en-CA`, `en-US`, `fr-FR`, `fr-CA`, `es-ES`, `es-MX` могут влиять не так локально, как кажется. Сервис уже умеет подсвечивать divergence в title/subtitle внутри языкового кластера.

5. Есть тесты на ключевые механические правила.

   Сейчас `uv run pytest -q` проходит: 17 тестов. Покрыты stem-дубли, title/subtitle overlap, Thai/CJK substring mode, RU over-stemming guard, packing, locale cluster warnings и Applyra tracked keyword scoping.

## Текущий флоу

```mermaid
flowchart TD
    A["CLI / Web API запускает propose"] --> B["ASCReadClient читает текущие metadata"]
    B --> C["features.build_inventory сканирует source_path"]
    C --> D["propose_locale для каждого locale"]
    D --> E["Agent tools: appfigures_ranked"]
    D --> F["Agent tools: inspect_keyword"]
    D --> G["Agent tools: autocomplete"]
    E --> H["Agent JSON: title, subtitle, keyword candidates"]
    F --> H
    G --> H
    H --> I["budget.pack_keywords"]
    I --> J["indexing.analyze_keywords"]
    J --> K["locale JSON + reasoning.md"]
    K --> L["proposal.md"]
    K --> M["leak_warnings.md"]
```

Важная деталь: стрелка от `analyze_keywords` сейчас не является строгим gate для всего metadata. Она проверяет keyword field, но title/subtitle length и honesty/off-limits не являются полноценным hard-fail.

## Находки по приоритету

### [TODO] P1. Это proposal generator, а не rotation system

Сейчас сервис генерирует предложение на текущий день и сохраняет JSON/Markdown. Но для автоматической ротации ключей нужен цикл:

- baseline до изменения;
- список измененных indexed terms;
- список protected terms, которые нельзя трогать без явного override;
- дата применения;
- окно ожидания индексации;
- измерение rank/visibility/conversion;
- решение keep / rollback / continue;
- sync tracked keywords после релиза.

Без этого сервис может делать красивые предложения, но не будет понимать, стало ли лучше.

Целевой цикл:

```mermaid
flowchart LR
    A["Baseline snapshot"] --> B["Candidate discovery"]
    B --> C["Scoring + protection gates"]
    C --> D["Rotation plan"]
    D --> E["Human approval"]
    E --> F["Apply metadata"]
    F --> G["Wait indexing window"]
    G --> H["Measure ranks + visibility + conversion"]
    H --> I{"Better?"}
    I -- "yes" --> J["Keep and sync tracked keywords"]
    I -- "no / unclear" --> K["Rollback or narrow next test"]
    J --> A
    K --> A
```

### [PARTIAL] P1. Защита победителей пока в основном prompt-only

Статус: частично закрыто. Добавлен `ProtectionReport`: pipeline собирает current ASC keywords, Appfigures ranked terms и Applyra tracked metrics, затем помечает удаление ranked/high-KEI/current-without-evidence terms как `review_required` через validation issues.

Промпт говорит агенту не выкидывать ranking/high-KEI keywords, но код потом просто верит порядку кандидатов от агента.

Проблема:

- `appfigures_ranked` возвращает term, position, popularity, delta, но не возвращает difficulty/traffic/KEI.
- Applyra fallback возвращает KEI, но используется только если Appfigures недоступен.
- `pack_keywords` пакует в порядке, который дал агент.
- Нет deterministic-правила: "если current keyword имеет rank <= X или KEI >= Y, он protected".

Пример риска уже виден в `runs/waverate/2026-06-26/en-US.json`: предложение выкидывает `rub` и `sgd` как "low US-traveler relevance". Это может быть разумно, но это именно intuition-based pruning. Для automated rotation так нельзя: сначала надо доказать, что эти terms не ранжируются, не дают visibility и не защищены как currency roster.

Что добавить:

- `ProtectedKeyword` модель: keyword, source, rank, delta, traffic, difficulty, kei, reason.
- deterministic gate: protected terms нельзя удалить без `replacement_reason` и `evidence`.
- separate drop report: что удаляем, почему, какие данные подтверждают.
- если данных нет, drop должен быть "review required", а не silent.

### [DONE] P1. Locale/lang mapping для Applyra вероятно неполный

Статус: закрыто и проверено live через Applyra. Добавлен `aso/markets.py`, и agent tools теперь используют точный `country/lang` (`ja-JP`, `ko-KR`, `zh-CN`, `zh-TW`, `ru-RU`, etc.) вместо raw App Store locale. Добавлен `aso locales --app ...`, который показывает ASC/local/resolved локали и mapping gaps. Android `zh-rCN` / `zh-rTW` канонизируются в App Store-style `zh-Hans` / `zh-Hant`.

В сервисе есть mapping locale -> country, но `ApplyraClient.inspect/autocomplete/tracked_keywords` получает raw locale как `lang`.

Риск: Applyra часто ожидает не `ja`, `ko`, `zh-Hans`, а `ja-JP`, `ko-KR`, `zh-CN`, `zh-TW`, `ru-RU` и так далее. Root Claude skill `sync-applyra-keywords` явно фиксирует такие соответствия для старых локалей.

Сейчас в `aso/agent/tools.py`:

- `country_for("ja") -> "JP"`, но `lang` передается как `"ja"`;
- `country_for("ko") -> "KR"`, но `lang` передается как `"ko"`;
- `country_for("zh-Hans") -> "CN"`, но `lang` передается как `"zh-Hans"`;
- новые локали тоже могут требовать `it-IT`, `pl-PL`, `tr-TR`, `vi-VN`, `th-TH`, `id-ID`, `zh-TW`.

Что уже добавлено:

```python
LOCALE_MARKETS = {
    "en-US": {"country": "US", "lang": "en-US"},
    "en-CA": {"country": "CA", "lang": "en-CA"},
    "fr-CA": {"country": "CA", "lang": "fr-CA"},
    "ja": {"country": "JP", "lang": "ja-JP"},
    "ko": {"country": "KR", "lang": "ko-KR"},
    "zh-Hans": {"country": "CN", "lang": "zh-CN"},
    "zh-Hant": {"country": "TW", "lang": "zh-TW"},
}
```

Live-проверка `scripts/check_applyra_markets.py --app waverate` подтвердила, что Applyra принимает все пары, включая новые (`it-IT`, `pl-PL`, `tr-TR`, `vi-VN`, `th-TH`, `id-ID`, `zh-TW`). Appfigures evidence теперь помечается как `country_only`, пока не доказано, что API умеет language-level rank feed.

### [DONE] P1. Нет hard validation для title/subtitle и off-limits

Статус: закрыто по deterministic hard validation. Добавлен `validate_proposal`: title/subtitle length, обязательные поля, declared locale consistency, off-limits terms и initial metadata requirements теперь попадают в `hard_blockers`; protected keyword removals идут в `review_required`; non-fatal состояния идут в `warnings`. Summary перестает писать `OK`, если есть hard blockers или review-required issues.

Закрыто:

- title/subtitle > 30 -> hard blocker;
- missing title/subtitle/keyword candidates -> hard blocker;
- missing or mismatched agent JSON locale -> hard blocker;
- off-limits terms in title/subtitle/keywords/candidates -> hard blocker;
- initial metadata with empty packed keyword field -> hard blocker;
- existing metadata with empty packed keyword field -> warning;
- protected/current keyword removals -> review required.

Не закрываем regex-скриптом: semantic checks вроде "каждый term относится к честному feature/topic bucket" и "claim not shipped шире явного off-limits" должны идти отдельным AI semantic review pass, а не грубым словарем.

### [PARTIAL] P1. Нет измерения результата после изменения

Статус: частично закрыто. Proposal run теперь пишет `measurement` block в locale JSON: baseline terms, роли `retained/removed/added`, baseline evidence из Appfigures/Applyra, `earliest_check_on` и `recommended_check_on`. Также proposal run пишет `analytics_baseline.json` из App Store Connect analytics reports, если они доступны. Follow-up команда `aso measure --app ... --run ...` собирает свежие Appfigures/Applyra данные, пишет `measurement_after_YYYY-MM-DD.json`, `analytics_after_YYYY-MM-DD.json` и markdown report.

ASC Analytics обновление:

- `[DONE]` добавлен отдельный `ASCAnalyticsClient`, который берет `ASC_SALES_AND_REPORTS_*` credentials и не подменяет основной App Manager ключ;
- `[DONE]` добавлена команда `aso analytics --app waverate --init`, которая читает analytics report requests и при их отсутствии пытается создать `POST /v1/analyticsReportRequests`;
- `[DONE]` payload сверяется с официальной схемой Apple: `type=analyticsReportRequests`, `attributes.accessType=ONGOING|ONE_TIME_SNAPSHOT`, relationship на `app`;
- `[DONE]` parser теперь таргетит именно dashboard metrics со скрина App Store Connect Analytics: `App Store Discovery and Engagement` (`Event=Impression/Page view` + `Counts`), `App Store Downloads` (`Download Type` + `Counts`) и `App Store Purchases` (`Purchase Type`, `Purchases`, `Proceeds in USD`, `Paying Users`);
- `[PARTIAL]` live-проверка ключом `6VFWZV37VX`: `GET /apps/{id}/analyticsReportRequests` разрешен, но `POST /analyticsReportRequests` возвращает `403 FORBIDDEN_ERROR` / `The API key in use does not allow this request`;
- `[PARTIAL]` live-проверка Finance key `2S9646V3UP`: `GET` разрешен, `POST /analyticsReportRequests` тоже возвращает `403`;
- `[TODO]` официальная Apple role table для Analytics Reports говорит: `Admin` может manage requests (`POST`/`DELETE`), `Sales and Reports` и `Finance` могут list/download reports. Поэтому без Admin ключа сервис не сможет создать первый report request; после появления request текущий Sales and Reports key должен читать report files.

Для ASO ротации недостаточно KEI. KEI помогает выбрать гипотезу, но итоговая метрика - индексируется ли app по запросу, растет ли rank, visibility, impressions, product page views, installs, conversion.

Минимальный measurement plan:

- `[DONE]` до изменения: snapshot current/proposed terms + Appfigures ranks + Applyra tracked state;
- `[DONE]` до изменения: ASC analytics snapshot для impressions/product page views/first-time downloads/redownloads/updates/proceeds/purchases/conversion, если reports доступны;
- `[DONE]` auto-init code path для ASC analytics report request, если ключ разрешает `POST /v1/analyticsReportRequests`;
- `[PARTIAL]` после релиза: wait 7-14 дней и `aso measure` follow-up;
- `[PARTIAL]` compare:
  - rank delta по protected/current keywords;
  - rank delta по new keywords;
  - impressions / product page views / downloads / installs / product page conversion, если ASC Analytics reports доступны;
  - `[TODO]` installs by territory/language с отдельной разбивкой, если понадобится.

Для WaveRate особенно важно не оптимизироваться под generic SEO/ASO traffic, который не конвертит. Keywords должны быть связаны с реальным value: currency conversion, exchange rates, travel budgeting, online shopping, rate trends, offline access. Не надо гнаться за широкими словами, если они приводят людей, которым нужен trading, forex, crypto, remittance или financial advice.

### ✅ [DONE] P2. Discovery сейчас лучше, но все еще узкий

Статус: закрыто для текущего этапа. Добавлен deterministic discovery слой `aso/engine/discovery.py` и MCP tool `discover_keywords`, который агент вызывает один раз в research turn. Теперь новые идеи идут не только из ручных `inspect_keyword` вызовов агента, а из компактного candidate universe:

- current ASC title/subtitle/keywords как стартовая indexed surface;
- honest feature seeds из `FeatureInventory`;
- agent-supplied locale-native seed terms;
- Applyra `inspect_keyword` scores по seed terms;
- Applyra `related_keywords` из inspect response;
- Applyra autocomplete по seed phrase и первым токенам;
- Applyra niche analysis через REST `/api/v1/niches` как wide-discovery source;
- deterministic dedupe/sort по KEI, traffic и числу источников;
- source errors сохраняются, но не валят весь locale proposal.

Агентный prompt обновлен: `appfigures_ranked` теперь явно protection-source, а `discover_keywords` - discovery-source. Это снижает риск, что агент снова будет брать "идеи" из tracked-набора.

Claude упомянул `run_niche_analysis / run_autocomplete`. `run_autocomplete` по сути закрыт через REST `/autocomplete` в `discover_keywords`. `run_niche_analysis` подключен через Applyra REST endpoint `/api/v1/niches`: live validation подтвердила required поля `topic` и `store`, а live-запрос `currency converter / ITUNES / US / en-US` вернулся за 111.5 сек с формой `clusters[].keywords[]` (`name`, `trafficScore`, `difficultyScore`). Discovery вызывает niche analysis только для первого seed term, потому что endpoint тяжелый и свежий анализ может считать больше минуты.

Важно: niche analysis не заменяет защиту winners. Это широкий источник идей, поэтому он добавляет candidates с `source: "niche_analysis"`, а финальное решение все равно проходит через honesty gate, дедупликацию, KEI/traffic scoring и защиту ranked/current terms.

Как это правильно встроить:

```mermaid
flowchart TD
    A["Seed terms from feature inventory"] --> B["inspect_keyword"]
    A --> C["run_autocomplete / autocomplete"]
    A --> D["run_niche_analysis"]
    E["current ASC keywords"] --> F["protected/current pool"]
    G["Appfigures ranked terms"] --> F
    H["Applyra tracked keywords"] --> F
    B --> I["candidate universe"]
    C --> I
    D --> I
    F --> I
    I --> J["normalize + dedupe + locale mapping"]
    J --> K["score candidates"]
    K --> L["rotation plan"]
```

Важно: `run_niche_analysis` должен быть отдельным discovery-source, а не заменой защиты текущих winners. Его результаты должны проходить через тот же scoring и honesty gate.

Что хранить по каждому candidate:

- term;
- locale;
- source: current, appfigures, applyra_tracked, related, autocomplete, niche_analysis, manual_seed;
- traffic;
- difficulty;
- KEI;
- rank/current position, если есть;
- feature bucket;
- confidence;
- why included;
- replacement target, если он вытесняет старый term.

### [PARTIAL] P2. Первичная генерация metadata для новых переводов

Статус: начато. Добавлен resolver локалей, который объединяет:

- локали, уже существующие в App Store Connect metadata;
- языки, реально найденные локально в iOS `.xcstrings` и Android `values-*`;
- первичные App Store targets для новых локальных переводов, у которых ASC metadata еще нет.

Теперь новый перевод может попасть в propose run даже если в ASC для него пока пусто. В locale JSON добавлен `is_initial_metadata`, чтобы отличать первичную генерацию от ротации существующей локали.

Важно: это еще не write-back. Для записи новых ASC localizations понадобится отдельный guarded writer и проверка, что App Store Connect разрешает создать нужную localization record.

### [PARTIAL] P2. Appfigures rank feed может смешивать language variants

`AppfiguresClient.ranked_terms(country)` принимает только country. Для `CA` есть `en-CA` и `fr-CA`, для других стран тоже потенциально бывают language/storefront нюансы.

Если Appfigures endpoint реально возвращает только country-level keyword ranks без language split, то для `en-CA` и `fr-CA` защита победителей может смешиваться. Это особенно опасно: французские terms могут попасть в английскую защиту или наоборот.

Что проверить:

- поддерживает ли Appfigures API параметр language/locale;
- если нет, использовать Appfigures как country signal, но Applyra tracked as locale-specific protection;
- явно маркировать source confidence: `country_only` vs `locale_exact`.

### [TODO] P2. Same-language leak warnings сейчас не являются gate

`leak_warnings.md` подсвечивает divergence, но `proposal.md` все равно пишет `OK`, если keyword field валиден.

В latest run `2026-06-26` warnings есть для:

- en-US/en-CA;
- es-ES/es-MX;
- fr-FR/fr-CA.

Это не всегда ошибка. Иногда `en-CA` с CAD/USD осознанно нужен. Но для automation это должно быть не просто markdown-warning, а decision:

- allow divergence because market-specific term is intentionally worth it;
- align same-language variants;
- mark as review required.

### [TODO] P2. Feature inventory слишком грубый

Сейчас feature inventory строится regex-сканированием Swift-файлов. Это лучше, чем ничего, но для ASO этого мало.

Риски:

- feature может быть в локализациях или Android, но не попасть в iOS glob;
- regex может найти слово в комментарии, тесте или устаревшем коде;
- "premium / subscription" как ASO keyword может быть не всегда полезным и иногда вредным;
- "rate tracker" rejected как push-alerts может быть слишком жестким: tracker может означать history/charts, а не alerts.

Что добавить:

- hand-maintained `features.yaml` как source of truth;
- buckets:
  - core: currency converter, exchange rates, calculator;
  - differentiators: offline, charts/history, favorites/custom list;
  - use cases: travel, shopping, budgeting;
  - forbidden: trading, forex, crypto, remittance, bank transfer, financial advice;
- per-feature allowed synonyms per locale;
- per-feature disallowed ambiguous terms.

### [TODO] P2. Нет current metadata diff как first-class artifact

JSON содержит current/proposed, но review удобнее делать через явный diff:

- title changed?
- subtitle changed?
- keywords added;
- keywords removed;
- protected removed;
- char budget delta;
- title/subtitle overlap before vs after;
- why each removal is acceptable.

Для rotation это важнее, чем только proposal summary.

### [TODO] P3. README устарел относительно кода

README говорит, что agent reasoning step и pipeline еще remaining/in progress, но код уже содержит propose pipeline, agent tools, web API и сохраненные runs.

Это не ломает runtime, но мешает принимать архитектурные решения. Документацию стоит обновить после стабилизации rotation plan.

### [TODO] P3. Root Claude skills частично устарели

`sync-applyra-keywords` знает только старые 12 iOS locales, а `apps.toml` уже содержит новые: `zh-Hant`, `th`, `tr`, `id`, `pl`, `vi`, `it`.

`android-aso` skill содержит конфликт: в одном месте Google Play title = 30 chars, ниже file structure пишет `App name (X/50)`. Для Google Play сейчас нужно держаться 30 chars.

Эти skills полезны как historical notes, но service должен иметь собственный актуальный source of truth.

## Как должен выглядеть RotationPlan

Предлагаемая структура:

```json
{
  "app": "waverate",
  "locale": "en-US",
  "baseline": {
    "title": "...",
    "subtitle": "...",
    "keywords": ["..."],
    "captured_at": "2026-06-26"
  },
  "protected_terms": [
    {
      "term": "usd",
      "reason": "current keyword with rank <= 20",
      "source": "appfigures",
      "rank": 12,
      "kei": null
    }
  ],
  "proposed": {
    "title": "...",
    "subtitle": "...",
    "keywords": ["..."]
  },
  "adds": ["history", "chart"],
  "removes": [
    {
      "term": "sgd",
      "allowed": false,
      "reason": "no rank/KEI evidence available; review required"
    }
  ],
  "validation": {
    "hard_ok": false,
    "review_required": true,
    "issues": ["removes current keyword without rank/KEI evidence"]
  },
  "measurement": {
    "wait_days": 14,
    "primary_metrics": ["rank_delta", "visibility_delta"],
    "secondary_metrics": ["product_page_conversion", "installs_by_territory"]
  }
}
```

## Рекомендуемый порядок работ

1. `[DONE]` Сделать единый `locale_market` mapping.

   Один источник правды для `locale -> country/lang` и для Applyra/Appfigures/sync. Это быстрый и важный fix.

2. `[DONE]` Добавить post-agent validation.

   Title/subtitle length, off-limits terms, missing JSON fields, empty proposal, unsupported locale mapping. Это превращает proposal в безопасный artifact.

3. `[PARTIAL]` Добавить protected winners model.

   Current ASC keywords + Appfigures ranks + Applyra tracked metrics должны стать structured data, а не только prompt context.

4. `[TODO]` Добавить `rotation_plan.json`.

   Помимо текущего locale JSON писать artifact, где явно указано: что добавили, что удалили, какие удаления запрещены, что требует review.

5. `[TODO]` Расширить discovery.

   Подключать `run_niche_analysis` / `run_autocomplete` как дополнительный source. Не давать им напрямую менять keywords; только добавлять кандидатов в общий pool.

6. `[PARTIAL]` Добавить measurement loop.

   Snapshot before/after, planned observation window, сравнение ranks/visibility/conversion, решение keep/rollback.

7. `[TODO]` Обновить README и root Claude skills.

   README должен отражать текущий service, а skills не должны иметь устаревшие locale mappings.

## Минимальный Definition of Done перед автоматической ротацией

- `[DONE]` Все locales имеют точный country/lang mapping.
- `[DONE]` Любое предложение проходит hard validation.
- `[PARTIAL]` Protected winners нельзя удалить без explicit override.
- `[PARTIAL]` Для каждого removed keyword есть evidence.
- `[TODO]` Для каждого added keyword есть source и score.
- `[TODO]` Same-language leaks либо accepted с reason, либо блокируют automation.
- `[DONE]` Есть baseline snapshot.
- `[PARTIAL]` Есть after-release measurement plan.
- `[TODO]` Есть rollback candidate: текущие metadata можно восстановить.

До этого уровня я бы держал сервис в режиме "proposal + human approval", а не "auto-rotate".
