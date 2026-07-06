# waverate feature inventory — 2026-07-02

## Core category (honest positioning — what the app IS)
multi-currency converter with live rates, historical charts, and built-in calculator

## Features that SHIP (honest to claim)
- live exchange rates (auto-refresh every hour, custom backend API)
- offline mode — cached rates served when network is down or stale, with offline badge
- 160+ currency catalog (seeded locally, refreshed from remote catalog API)
- real-time multi-currency conversion (all rows update instantly as you type)
- built-in calculator with full arithmetic and expression display
- rate history charts with periods: 1W, 1M, 6M, YTD, 1Y, 5Y
- interactive chart tooltip (long-press scrub to any data point)
- sparkline mini-charts on each currency row
- drag-to-reorder currencies
- searchable add/remove currency sheet
- country-aware first-launch currency presets (device region + App Store storefront)
- pull-to-refresh rates
- premium subscription via RevenueCat — monthly, yearly, lifetime plans
- 3-day free trial
- free tier: 2 currencies max + 1W/1M chart history only
- premium unlocks: unlimited currencies + full chart history (6M-5Y)
- 16 selectable in-app UI languages
- light / dark / system color scheme setting
- customizable sheet color themes
- in-app rate-the-app prompt
- email support contact

## OFF-LIMITS — capabilities the app does NOT have, never claim these
- crypto / bitcoin
- forex trading / stocks / investing
- money transfer / remittance / sending money
- currency exchange as a service (physically exchanging money)
- bank accounts / debit or credit cards
- loans or financial products
- widgets (no WidgetKit target)
- Apple Watch app (no watchOS target)
- push notifications (no UNUserNotificationCenter / APNs setup)
- rate alerts or price notifications
