# FinSight MVP — Product and UX Blueprint

**Status:** Working MVP definition derived from approved Product Architecture Blueprint v1.2; product-owner confirmation required before design freeze  
**Date:** 6 December 2026  
**Branch:** `feature/phase-1-platform-foundation`  
**Governing source:** `docs/architecture/FinSight_Product_Architecture_Blueprint.md`  
**Purpose:** Define the first usable product slice, its user journeys, page inventory and mapping to approved microservice ownership before creating high-fidelity Figma designs.

> This document organises the already-approved product direction into an MVP design sequence. It does not silently reduce the approved initial-release capabilities, change microservice boundaries, approve new product scope, or authorise production implementation.

## 1. MVP definition

FinSight's MVP is the first end-to-end usable financial intelligence experience for an India-first Personal workspace. It must be delivered as thin, working vertical slices across the approved P0 service domains rather than as disconnected CRUD screens.

The MVP retains the blueprint's initial supported financial categories:
- Bank accounts
- Credit cards
- Mutual funds
- Stocks and ETFs

It also preserves the approved product direction that advanced investment analytics, financial analytics/planning and AI-assisted intelligence are core initial-release capabilities for the supported data. A feature may be delivered progressively, but must not be silently removed from the initial-release target.

### 1.1 MVP boundaries

**Included in the MVP**
- Multi-user SaaS identity, secure onboarding and one Personal workspace per user.
- Account registry for bank and credit-card accounts.
- Manual statement/file imports first, with source provenance and import history.
- Transaction normalisation, classification, duplicate detection, transfer matching, review and reconciliation.
- Mutual fund, stock and ETF imports, instrument/market-data support, holdings and investment transaction history.
- Validated investment performance and analytics, including XIRR, absolute returns, gains, allocation, concentration, dividends, fund overlap and benchmark comparisons where data supports them.
- Financial overview, cash flow, net worth and historical trends for supported data.
- Budgets, goals and scenario/forecast experiences with explicit assumptions and completeness disclosures.
- AI assistant and insights grounded in authorised, validated financial data and deterministic calculations.
- Workspace isolation, auditability, observability and secure document handling.

**Deferred from the first MVP**
- Account Aggregator connectivity and consent/retrieval workflows (P1).
- Notification Service delivery and proactive notification centre (P1); MVP can show in-workflow import/job status and essential inline feedback without inventing a new notification platform.
- FD/RD, EPF/PPF/NPS, loans, property, gold, vehicles and other asset/liability categories (P2).
- Family and Business workspaces, invitations, membership mutation and role administration.
- Automated trading, payment execution, bank transfers or guaranteed investment outcomes.

Manual uploads are the initial data path. Do not design the MVP as though Account Aggregator is already connected. Show data source and completeness clearly.

## 2. Microservice ownership and product capability map

Microservices define backend business/data ownership. They do **not** require one navigation item or one screen per service. The frontend should organise around user tasks and journeys; the API Gateway/BFF composes authorised service data without moving business ownership into the frontend or gateway.

| Backend service / component | MVP responsibility | User-facing feature areas |
|---|---|---|
| API Gateway / BFF | External API entry, routing, edge controls, correlation and authentication enforcement | No independent business page; supports all authenticated pages |
| Identity Service | Registration, verification, setup lifecycle, login, sessions and current identity | Sign up, verify email, setup, setup pending, login, account/session settings |
| Workspace Service | Personal workspace, OWNER membership and server-side workspace isolation | Workspace context/switcher foundation; personal workspace settings/read view |
| Account Service | Bank/card account registry, ownership and account balances | Accounts list, add/edit account, account detail, balance history |
| Import Service | Secure upload, parsing/extraction jobs, source records, provenance and import lifecycle | Import centre, upload flow, processing status, extracted-data review, import history |
| Transaction Service | Normalised transactions, classification, deduplication, transfer matching and reconciliation | Transactions, transaction detail/edit, review queue, transfer matching, reconciliation |
| Investment Service | Instruments, investment transactions, holdings and corporate actions | Investment portfolio, holdings, investment transactions, gains/dividends |
| Market Data Service | NAV, prices, benchmarks and historical valuations | No separate management area in MVP; powers portfolio valuation and comparisons |
| Analytics Service | Cash flow, net worth, portfolio metrics and deterministic calculation snapshots | Overview dashboard, cash flow, net worth, investment performance and analytics |
| Planning Service | Budgets, goals, assumptions and forecasts | Budgets, goals, scenario builder/results |
| AI Intelligence Service | Permission-aware conversations, insights and evidence references | AI assistant, insights, AI data-access settings |
| Notification Service (P1) | Delivery status and alerts | Deferred; no independent MVP navigation item |
| AA Integration Service (P1) | Consent and authorised financial-data retrieval | Deferred; manual upload remains MVP path |
| Asset & Liability Service (P2) | Later asset/liability categories | Deferred |

Each service owns its own database and business rules. No cross-service database access, shared domain entities or cross-service foreign keys. Frontend feature modules may consume more than one service through versioned Gateway APIs.

## 3. MVP information architecture and navigation

Proposed desktop primary navigation:

1. Overview
2. Accounts
3. Transactions
4. Investments
5. Planning
6. AI Assistant

Global shell:
- Workspace context (Personal)
- Global date/period selector where relevant
- Import action / import status entry point
- Insights indicator only when backed by the MVP AI/Analytics capabilities
- Profile and security settings
- Help/support entry point only if a supported support process is defined

Do not add a separate navigation item for every microservice. Import should be discoverable from the global Import action and Accounts/Transactions/Investments workflows. Market Data and API Gateway are backend capabilities, not product navigation.

Responsive behaviour:
- Desktop: persistent sidebar and top utility bar.
- Tablet: collapsible navigation with readable data tables/cards.
- Mobile: compact bottom navigation for the highest-frequency destinations, with secondary actions under a More/profile area. Define exact mobile tabs after primary task prioritisation and prototype review.
- Data tables must have a deliberate mobile presentation (stacked rows/cards or controlled horizontal scroll); critical actions must never be hidden behind fixed navigation.

## 4. MVP page inventory

Page inventory is organised by user journey and frontend feature area, with backend ownership listed explicitly.

### 4.1 Onboarding and workspace

| Page / state | Purpose | Primary service owner |
|---|---|---|
| Sign up | Email/password registration | Identity |
| Verify email | Success, invalid, expired and resend states | Identity |
| Personal workspace setup | Country, preferred base currency, workspace display name | Identity |
| Provisioning pending | Safe status polling and retry/timeout state | Identity + Workspace |
| Login | Authenticate active user | Identity |
| Application shell / workspace context | Enter the Personal workspace and enforce scoped context | Workspace + Gateway |
| Profile and security | Current identity and session/logout controls | Identity |

No authenticated financial application shell or normal access token before Identity status is ACTIVE. Email verification alone does not activate the user.

### 4.2 Accounts and imports

| Page / state | Purpose | Primary service owner(s) |
|---|---|---|
| Accounts overview | List bank and credit-card accounts and their latest known balances | Account + Analytics |
| Add account | Register supported bank/card account | Account |
| Account detail | Account metadata, balances and linked import history | Account + Import |
| Import centre | Choose bank/card/MF/stock/ETF statement source and view imports | Import |
| Upload wizard | Select file, show format/size/security guidance and upload progress | Import |
| Import processing | Job progress, recoverable errors and next action | Import |
| Extracted records review | Inspect uncertain/mapped records before confirmation | Import + Transaction / Investment |
| Import history/detail | Source file provenance, status, counts and processing result | Import |

The UI must distinguish imported/source records from confirmed domain records. Never imply a statement is reconciled merely because a file upload succeeded.

### 4.3 Transactions and reconciliation

| Page / state | Purpose | Primary service owner(s) |
|---|---|---|
| Transaction list | Search, filter and inspect normalised transactions | Transaction |
| Transaction detail/edit | Correct permitted transaction fields with audit history | Transaction |
| Classification review queue | Review uncertain category/merchant classifications | Transaction |
| Bulk review | Confirm/correct selected classifications | Transaction |
| Transfer matches | Review and confirm possible internal transfer pairs | Transaction |
| Reconciliation view | Compare imported statement/balance data with recorded transactions | Transaction + Account + Import |

Financial semantics must be visible in UX: internal transfers are not income/expenses; investment contributions are not consumption; credit-card settlements must not duplicate card purchase expenses; duplicates must not inflate totals.

### 4.4 Investments and market data

| Page / state | Purpose | Primary service owner(s) |
|---|---|---|
| Investment overview | Portfolio value, return summary and data completeness | Investment + Market Data + Analytics |
| Holdings | Consolidated MF/stock/ETF holdings, quantities and valuations | Investment + Market Data |
| Investment transactions | Purchases, sales, SIPs, redemptions, switches and dividends | Investment |
| Performance | XIRR, absolute returns and period comparison | Analytics + Investment + Market Data |
| Allocation and concentration | Asset allocation, stock/fund concentration | Analytics + Investment |
| Fund overlap | Mutual-fund overlap analysis | Analytics + Investment |
| Gains and dividends | Realised/unrealised gains and dividend history | Investment + Analytics |
| Benchmark comparison | Compare supported portfolio/instrument performance with benchmarks | Analytics + Market Data |

Every metric needs a defined period, valuation date, calculation basis, source and completeness state. Missing price/NAV/history must be disclosed; never display fabricated or falsely precise performance.

### 4.5 Analytics and planning

| Page / state | Purpose | Primary service owner(s) |
|---|---|---|
| Overview dashboard | Consolidated financial position and key insights | Analytics + Account + Transaction + Investment |
| Cash flow | Income, expense, savings and period trends | Analytics + Transaction |
| Net worth | Supported assets less supported liabilities, with history | Analytics + Account + Investment |
| Budgets | Create/manage budgets and track actual vs planned | Planning + Analytics |
| Goals | Create savings/financial goals and monitor progress | Planning + Analytics |
| Scenario builder | Define assumptions and compare what-if scenarios | Planning |
| Scenario results | Forecasts with assumptions, date range and limitations | Planning + Analytics |

Retirement/financial independence views must explicitly state missing EPF/PPF/NPS data in the MVP rather than imply complete retirement assets.

### 4.6 AI intelligence

| Page / state | Purpose | Primary service owner(s) |
|---|---|---|
| AI assistant | Ask questions about authorised financial data | AI + Analytics + domain services |
| Conversation history | Revisit prior conversations | AI |
| Insights | View evidence-backed insights and anomalies | AI + Analytics |
| AI data permissions | Control which workspace data AI may access | AI + Workspace |

AI responses must reference validated calculations/evidence, disclose partial data and assumptions, and never independently change financial records, move money or execute trades.

## 5. Primary end-to-end MVP journeys

Design and validate these journeys before coding their corresponding vertical slices.

1. **New user activation:** Sign up → verify email → complete Personal workspace setup → wait for provisioning → enter login → Overview.
2. **Existing user login:** Login → authenticated workspace context → Overview.
3. **Bank/card onboarding:** Add account → upload statement → processing → inspect extracted records → confirm → transaction review → reconciliation.
4. **Transaction correction:** Open review queue → inspect evidence → correct category → save → updated analytics.
5. **Investment onboarding:** Add/import MF or stock/ETF data → review extracted records → confirm → holdings/transactions → market-data valuation → performance analytics.
6. **Financial overview:** Open dashboard → inspect cash flow/net worth/investment metrics → drill into source transactions/holdings → see completeness and provenance.
7. **Planning:** Create budget or goal → view actual progress → create scenario → inspect assumptions and forecast.
8. **AI analysis:** Ask question → verify workspace/data permissions → retrieve validated metrics → answer with evidence and completeness → open source detail.

## 6. Shared design system and Figma file structure

Create one Figma Design file for the MVP, with pages in this order:

1. `00 — Cover & Product Map`
2. `01 — Foundations & Design Tokens`
3. `02 — Components & Patterns`
4. `03 — App Shell & Navigation`
5. `04 — Identity & Onboarding`
6. `05 — Accounts & Imports`
7. `06 — Transactions & Reconciliation`
8. `07 — Investments`
9. `08 — Analytics Dashboard`
10. `09 — Planning`
11. `10 — AI Intelligence`
12. `11 — Responsive & Accessibility`
13. `12 — Prototype Flows`

Design direction should align with the approved FinSight brand/product decisions. Use a consistent, accessible token system for color, typography, spacing, elevation, radii, status, charts and data density. Components must include default, hover, focus, pressed, disabled, loading, empty, error and success states where applicable.

Design tokens and reusable components are approved once and reused across service-aligned feature areas. Do not create a different design system for each microservice.

## 7. Figma design and approval sequence

### Design wave 0 — Product map and foundations
- Confirm MVP scope and page inventory.
- Define sitemap and primary navigation.
- Establish design tokens, typography, grid, responsive breakpoints and accessibility rules.
- Create shared buttons, fields, cards, tables, filters, charts, dialogs, toasts, empty/loading/error patterns.

### Design wave 1 — Core access and data onboarding
- Identity/onboarding screens.
- App shell and workspace context.
- Accounts and import centre.
- Prototype new-user activation and bank/card import journey.

### Design wave 2 — Transaction and investment workflows
- Transaction list/review/reconciliation.
- Investment overview, holdings, performance and analysis.
- Prototype import → review → transaction/holding → analytics drill-down.

### Design wave 3 — Intelligence and planning
- Dashboard and cash flow/net worth.
- Budgets, goals and scenarios.
- AI assistant, insights and permission controls.
- Prototype dashboard → insight → evidence → AI conversation.

### Design wave 4 — Responsive and handoff
- Desktop, tablet and mobile layouts.
- Accessibility and interaction states.
- Annotated component properties, validation rules, table behaviour, chart semantics and API data dependencies.
- Product-owner sign-off before implementation.

## 8. Frontend code organisation aligned to domain ownership

Angular feature areas should follow business capabilities, not duplicate backend internals:

```text
frontend/finsight-web/src/app/
├── core/
│   ├── auth/
│   ├── api/
│   ├── workspace/
│   ├── routing/
│   └── shell/
├── shared/
│   ├── ui/
│   ├── forms/
│   ├── data-display/
│   └── charts/
└── features/
    ├── onboarding/
    ├── overview/
    ├── accounts/
    ├── imports/
    ├── transactions/
    ├── investments/
    ├── planning/
    └── ai/
```

Feature areas call versioned Gateway APIs through typed frontend API clients. Keep financial calculations and authorization on the backend. Do not duplicate backend domain models as a shared frontend/backend library.

## 9. Backend implementation slices aligned to MVP journeys

The microservices remain independently owned/deployable, but the MVP should be implemented in dependency-aware vertical slices:

| Slice | Services involved | User-visible outcome |
|---|---|---|
| 0. Platform access | Gateway, Identity, Workspace | User can activate account and enter isolated Personal workspace |
| 1. Accounts and ingestion | Account, Import | User can register bank/card account and upload a statement |
| 2. Transaction integrity | Transaction, Account, Import | User can review, classify, deduplicate, match transfers and reconcile |
| 3. Investment data | Investment, Market Data, Import | User can import supported investment records and inspect holdings |
| 4. Deterministic intelligence | Analytics, Transaction, Investment, Market Data | User can inspect cash flow, net worth, XIRR, gains, allocation and benchmarks |
| 5. Planning | Planning, Analytics | User can create budgets/goals and run assumption-based scenarios |
| 6. AI intelligence | AI, Analytics and authorised domain APIs | User can ask evidence-backed questions with permission and completeness controls |

A vertical slice is not a distributed transaction. Each service commits only its own data and communicates through approved APIs/events. The Gateway composes the browser-facing experience.

## 10. MVP acceptance criteria

- All supported categories are discoverable and data source provenance is visible.
- Every upload has explicit status, failure and retry handling.
- Imported data is not treated as confirmed until review/confirmation rules are satisfied.
- Duplicate transactions, internal transfers and credit-card settlement semantics are correct.
- Account balances and reconciliation results are traceable to source data.
- Investment holdings and returns are reproducible against validated calculation fixtures.
- Analytics disclose period, calculation date, missing data and category coverage.
- Budgets/goals/scenarios expose assumptions and do not promise guaranteed outcomes.
- AI checks workspace/data permissions and cites evidence references for financial claims.
- Cross-workspace isolation is tested server-side.
- Responsive layouts, keyboard access, contrast, focus and screen-reader labels are reviewed.
- Critical user journeys pass browser E2E tests.
- No production implementation is considered complete on visual appearance alone.

## 11. Decisions needed before design freeze

The following are the only product-level questions to close before high-fidelity screens are frozen. Do not use these questions to reopen already approved architecture or scope without a reason.

1. Confirm the MVP page inventory and whether any essential user task is missing.
2. Confirm whether the Overview dashboard is the default landing page after login.
3. Confirm the first supported statement/import formats for bank, card, MF and stock/ETF data; the product blueprint names PDF, CSV and Excel at the import level but each parser requires explicit source/format support.
4. Confirm whether MVP needs multi-currency accounts at launch while the Personal workspace has one preferred base currency.
5. Confirm the first supported investment instrument/market coverage and market-data source constraints before finalising detailed analytics screens.

## 12. Governance and non-claims

- The approved Product Architecture Blueprint v1.2 remains authoritative. This document is a derived MVP design plan and must be updated if the product owner explicitly changes scope.
- The P0 microservice set is preserved. P1 Notification/Account Aggregator and P2 Asset & Liability remain sequenced later as described in the blueprint.
- No Figma file, prototype, frontend page, backend service, endpoint, database migration or live financial integration is created by this document.
- High-fidelity design starts after product-owner confirmation of the page inventory and design foundations. Implementation starts only when the relevant service contracts and designs pass their gates.


## 11. Approved MVP landing-page decision — 6 December 2026

- Product owner approved **Overview as the default landing page immediately after successful login**.
- Overview is the consolidated Personal workspace home, not a separate microservice screen. It should bring together net worth, cash flow, investment position/performance and evidence-backed financial insights for the selected period.
- Each summary must show its as-of date/period, source coverage and completeness. Missing or stale data must be disclosed; do not imply a complete financial picture when only some accounts or investments are connected/imported.
- Provide clear drill-down paths from each summary to the relevant Accounts, Transactions, Investments, Planning or AI experience. AI-generated insights must remain grounded in validated Analytics/domain data and respect workspace/data permissions.
- This approves the landing-page decision only. Detailed KPI definitions, ordering, empty/partial-data states, default period and responsive layout remain design decisions for Wave 0/Wave 1 review.


## 12. Initial Figma workspace created — 6 December 2026

- Created the Figma Design file: [FinSight — MVP Product & UX](https://www.figma.com/design/HnLiAm3VAV1qnVsmISVT7R).
- Figma Starter plan limits this file to three pages and one variable mode. The initial file therefore groups the agreed 13-page conceptual structure into three working pages: `00 — Product Map & Foundations`, `01 — Design Foundations & Components`, and `02 — MVP Screens`. This is a practical file-organization constraint, not a change to the product scope or design inventory.
- Created a provisional Light token collection (14 color tokens and 8 spacing/radius tokens), DM Sans typography, and a reusable KPI Card component.
- Created the first editable desktop Overview dashboard frame (1440 × 1000) with sidebar navigation, period/import actions, data-coverage banner, net-worth/cash-flow/investment/savings KPIs, cash-flow trend, portfolio allocation, financial insights and review queue.
- Dashboard values are illustrative sample content, not real user data or validated product metrics. The palette and visual treatment remain provisional pending review. The chart wrapper height was corrected and the final screenshot visually confirms the chart is visible.
- This is the first design concept, not the complete MVP prototype or responsive handoff. Remaining page designs and end-to-end prototype flows are not yet built.
