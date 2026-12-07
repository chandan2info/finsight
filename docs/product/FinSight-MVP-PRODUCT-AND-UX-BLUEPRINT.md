# FinSight — Product A MVP Scope & UX Blueprint

**Status:** Product direction approved; MVP scope baseline defined for product-owner review  
**Date:** 6 December 2026  
**Branch:** `feature/phase-1-platform-foundation`  
**Product decision:** Product A — All-in-One Personal Finance Tracker  
**Architecture:** Approved domain-oriented microservices; unchanged  
**Design direction:** Neo Aurora visual identity with restrained, professional interactions

## 1. Product decision

FinSight will launch with **Product A: an All-in-One Personal Finance Tracker**. Product B — the deeper financial intelligence and decision-support experience — remains the strategic evolution after the tracker foundation is useful, trusted and populated with reliable data.

The first release must solve a clear everyday problem: a user can bring their financial information into one place, organise it, track money movement and understand their current financial position without maintaining multiple disconnected spreadsheets.

This decision changes delivery priority, not the approved microservice architecture.

### MVP promise

**One clear view of your money, built from financial data you control.**

The MVP should help a user:
1. Create a secure personal account and workspace.
2. Add supported financial accounts and investments.
3. Import financial records using supported files.
4. Review and correct imported data before it affects totals.
5. Track transactions, spending, balances and investment holdings.
6. Understand basic cash flow and net worth, with clear data coverage.

## 2. Target user and primary jobs

**Initial persona:** An India-based individual who manages money across one or more bank accounts, credit cards and investment platforms, and currently checks multiple apps or spreadsheets to understand their finances.

Primary jobs:
- “Show me all my accounts and what I have.”
- “Help me understand where my money went.”
- “Let me find, search and correct a transaction.”
- “Show my investments and how their value is changing.”
- “Tell me whether this overview is complete and when it was last updated.”

The MVP is a personal-finance workspace, not a trading terminal, tax filing product, lending product or financial-advice service.

## 3. MVP scope

### 3.1 P0 — Required for first usable release

**Identity and workspace**
- Email-based registration, verification, login, logout and session handling.
- One Personal workspace per user.
- Secure workspace isolation and profile/security basics.
- A clear onboarding state that guides the user to add their first data.

**Accounts**
- Add and manage bank accounts and credit cards.
- Capture institution/name, account type, display label, currency and opening/current balance information as appropriate.
- Account list and account detail with last-updated/source information.
- Manual balance correction with audit/provenance where supported by the approved domain contract.

**Data import**
- Manual upload as the only first-release ingestion route.
- CSV and XLSX support for agreed templates/known formats.
- Import preview, column mapping where required, validation, duplicate warnings, processing status, review and confirmation.
- Import history, failure reasons and safe retry.
- Preserve source file/provenance and distinguish uploaded, parsed, reviewed and committed records.
- PDF parsing and bank-specific automated extraction are deferred until reliability and support costs are validated.

**Transactions**
- Unified transaction list with search, date/account/category filters and transaction detail.
- User-editable category and description/merchant correction.
- A review queue for uncertain or potentially duplicate records.
- Basic income/expense categorisation and monthly cash-flow summary.
- Transfer recognition/review so internal transfers do not appear as income or spending.
- Credit-card payment/settlement handling so card purchases are not counted again when the card bill is paid.
- Import reconciliation and traceability back to the source.

**Investments — basic tracker**
- Manual CSV/XLSX import for supported mutual fund, stock and ETF holdings/transactions, using agreed templates.
- Holdings list, quantity, cost/value fields where source data supports them.
- Portfolio allocation and basic value/return summary when reliable prices/NAV and transaction history are available.
- Clear “as of” date and incomplete-data states.
- No advanced research, recommendations or trade execution.

**Overview and reports**
- Overview is the default page after login.
- Summary of tracked account balances, cash flow, investment value and estimated net worth based only on supported, available data.
- Monthly income/expense trend and spending by category.
- Basic account and transaction drill-downs.
- Data coverage, source and last-updated indicators visible wherever totals are shown.
- Export of a simple transaction/report view if included in the final implementation estimate.

**Budgets — lightweight**
- User-defined monthly category budgets.
- Actual vs budget progress based on confirmed transactions.
- Basic overspend/progress indicators.
- No multi-scenario forecasting or complex goal engine in P0.

**Platform quality**
- Responsive desktop, tablet and mobile layouts.
- Accessible keyboard focus, readable contrast and reduced-motion support.
- Audit trail for material user corrections and imports.
- Observability, secure file handling, tenant/workspace isolation and failure recovery.
- Explicit empty, loading, partial-data, error and success states.

### 3.2 Explicitly deferred

- Account Aggregator integration and consent flows.
- PDF statement extraction and OCR.
- Family/business workspaces, invitations and shared household finances.
- FD/RD, EPF/PPF/NPS, loans, property, gold, vehicles and other asset/liability classes.
- Advanced XIRR attribution, fund overlap, benchmark analysis, tax-lot analysis and deep investment analytics.
- Goals, retirement planning, financial independence projections and scenario/forecast builder.
- AI assistant, AI-generated insights and decision lab.
- Notifications and proactive alert centre beyond essential in-product status and error feedback.
- Automated trading, payments, transfers or any movement of user funds.

These are future roadmap candidates, not hidden requirements for the first release. Product B capabilities can be layered on only after the tracker has reliable, reconciled data.

## 4. Product navigation and screen inventory

Keep navigation task-oriented. Do not expose one page per microservice.

**Desktop primary navigation**
1. Overview
2. Accounts
3. Transactions
4. Investments
5. Budgets

**Global shell**
- Personal workspace context.
- Primary “Add data” / “Import” action.
- Search or quick-find entry where useful.
- Profile, security and sign out.
- Clear import/review status entry point.

**MVP screens**

| Area | Screens and states | Primary service ownership |
|---|---|---|
| Access | Sign up, verify email, login, provisioning/pending, profile/security | Identity, Workspace |
| Overview | Financial summary, cash flow, spending categories, data coverage | Analytics + domain APIs |
| Accounts | Account list, add/edit account, account detail, balance/source history | Financial Account |
| Import | Import centre, file selection, mapping/preview, processing, review, history/detail | Import capability, with domain confirmation by owning services |
| Transactions | List, filters, detail/edit, review queue, transfer/duplicate review | Transaction |
| Investments | Portfolio summary, holdings, investment activity, import review | Investment + Market Data |
| Budgets | Budget list, create/edit budget, category progress | Planning + Analytics |
| Settings | Profile, security, preferences, data/export controls | Identity + Workspace |

The exact mobile navigation may use bottom tabs for Overview, Transactions, Accounts and More; Investments and Budgets can sit under More if usability testing supports it. Never allow fixed navigation to obscure a primary action.

## 5. Core user journeys

### Journey 1 — First-time activation
Sign up → verify email → Personal workspace ready → guided onboarding → add first account or import file → Overview with a clear next step.

### Journey 2 — Add an account
Accounts → Add account → enter supported details → save → account detail → add/import data.

### Journey 3 — Import and confirm transactions
Import → choose account and file → upload → validate/map → preview → resolve warnings/duplicates → confirm → transaction list and updated Overview.

### Journey 4 — Correct a transaction
Transactions → search/filter or review queue → open transaction → correct category/description → save → updated spending/budget totals.

### Journey 5 — Track investments
Investments → import holdings/activity file → review and confirm → holdings view → inspect valuation date and data completeness.

### Journey 6 — Understand monthly finances
Overview → select period → inspect income, expenses and category breakdown → drill into source transactions → correct any errors → review updated totals.

### Journey 7 — Manage a budget
Budgets → create monthly category limit → track confirmed spending → inspect progress and relevant transactions.

## 6. Financial data integrity rules

These are product acceptance rules, not optional presentation details:

- An internal transfer is not income or expense.
- A credit-card bill payment must not duplicate the underlying card purchases.
- Investment contributions are not consumption expenses.
- Duplicate candidates are flagged for review; never silently discard user records.
- Imported data does not become confirmed domain data merely because upload succeeded.
- Realised and unrealised investment gains remain distinct whenever both are shown.
- Every balance, valuation and performance figure has a source and an “as of” date.
- Missing, stale or partial data is disclosed; do not imply that supported data represents the user's complete financial life.
- Derived totals must be reproducible from confirmed source records and documented calculation rules.

## 7. Data import decisions for MVP

**Recommended first-release formats:** CSV and XLSX using published FinSight templates plus a small, explicitly tested set of common bank/card formats.

Why: deterministic parsing, preview and validation are more reliable for a first release than trying to support arbitrary PDFs or OCR across many institutions.

Import must support:
- File type/size validation and safe storage.
- Template/format identification and user-visible mapping.
- Row-level validation errors and warnings.
- Duplicate candidate detection.
- Preview before confirmation.
- Idempotent confirmation/retry behaviour.
- Import audit history and source provenance.
- Clear handling of partial success and failed rows.

Do not advertise universal bank coverage. Publish the supported templates/formats in-product.

## 8. Microservice architecture and ownership

The approved microservice architecture remains in force. User-facing feature areas may call multiple services through the Gateway/BFF; service boundaries are not navigation boundaries.

| Approved service/domain | MVP responsibility |
|---|---|
| API Gateway / BFF | Secure external entry, routing, composition and edge policies |
| Identity Service | Registration, verification, authentication, sessions |
| Workspace Service | Personal workspace and isolation |
| Financial Account Service | Bank/card account registry and account-owned data |
| Transaction Service | Normalised transactions, categorisation, transfer/duplicate review and reconciliation |
| Investment Service | Instruments, investment activity and holdings |
| Market Data Service | Price/NAV data required for basic valuation |
| Analytics Service | Deterministic balance summaries, cash flow, spending and basic net worth |
| Planning Service | Lightweight monthly budgets |
| Import capability | File intake, parsing, mapping, staging, provenance and import lifecycle; final financial records remain owned by their domain services |

**Boundary note:** The current approved service inventory does not explicitly establish a standalone Import Service in the top-level service layout. Do not create a new microservice solely because the UX has an Import area. First confirm whether import orchestration belongs in an existing approved service or merits a separately approved service boundary. The same rule applies to any future extraction of additional services.

AI Intelligence, advanced Planning, Notification, Account Aggregator and Asset & Liability capabilities are not required to ship this MVP.

Each microservice owns its data and local business rules. No cross-service database access, shared domain entities or cross-service foreign keys. Use approved APIs/events and local transactions; do not introduce distributed ACID transactions.

## 9. Frontend feature organisation

Organise Angular around user capabilities, not backend service names:

```text
frontend/finsight-web/src/app/
├── core/
│   ├── auth/
│   ├── api/
│   ├── workspace/
│   └── shell/
├── shared/
│   ├── ui/
│   ├── forms/
│   └── data-display/
└── features/
    ├── onboarding/
    ├── overview/
    ├── accounts/
    ├── imports/
    ├── transactions/
    ├── investments/
    └── budgets/
```

Use typed API clients against versioned Gateway APIs. Keep authorisation and financial calculations on the backend. Avoid frontend copies of domain business rules.

## 10. Design system and interaction direction

Use the established **Neo Aurora** visual identity, but keep interaction behaviour restrained and professional:
- Midnight/graphite foundations with deep teal and restrained accent colours.
- Clear typography, disciplined spacing and strong information hierarchy.
- Subtle hover elevation and a slightly brighter border.
- Smooth transitions around 150–200 ms.
- Simple button hover/pressed feedback and a clear active-navigation state.
- No 3D tilt, dramatic zoom, animated gradient borders or excessive glow.
- Clear chart labels/tooltips and readable financial tables.
- Mobile touch feedback; do not depend on hover.
- Visible keyboard focus and reduced-motion support.

Use reusable components and consistent default, hover, focus, pressed, disabled, loading, empty, error and success states. Sample figures in prototypes must be labelled illustrative.

## 11. Responsive behaviour

- **Desktop:** Persistent sidebar, top utility area and efficient multi-column summaries.
- **Tablet:** Collapsible navigation, adaptive grids and readable tables.
- **Mobile:** Prioritise Overview, Transactions and Accounts; use a More destination for secondary areas where appropriate.
- Tables must use deliberate stacked rows/cards or controlled horizontal scrolling.
- Keep primary submit/save actions visible above fixed bottom navigation and safe-area insets.
- Design mobile import/review as a usable workflow, not a compressed desktop table.

## 12. MVP acceptance criteria

The MVP is ready for release consideration only when:
1. A user can register, verify, sign in and access only their own Personal workspace.
2. A user can add supported bank/card accounts.
3. A user can import a supported CSV/XLSX file, preview it, understand warnings, confirm valid rows and inspect import history.
4. Failed imports and retries do not create duplicate financial records.
5. A user can search, filter and correct transactions.
6. Transfer and credit-card settlement rules prevent double-counting.
7. A user can import supported investment data and inspect holdings with explicit valuation dates/completeness.
8. Overview cash-flow and balance summaries reconcile to confirmed records under documented rules.
9. A user can create a monthly category budget and see actual confirmed spending.
10. Every financial total discloses its date, source coverage and partial/stale state.
11. Empty, loading, validation, failure, retry and success states are usable on desktop and mobile.
12. Workspace isolation, auditability, secure upload handling and observability pass their security/quality gates.

## 13. Delivery sequence

Build in user-visible vertical slices while preserving independent microservice ownership:

| Sequence | Slice | Outcome |
|---|---|---|
| 0 | Identity + Personal workspace + Gateway shell | Secure first entry |
| 1 | Account registry | User can add and view bank/card accounts |
| 2 | Import intake + transaction confirmation | User can bring in and validate transaction data |
| 3 | Transaction review + integrity | User can organise and trust transaction history |
| 4 | Overview + cash flow + basic net worth | User can understand their tracked financial position |
| 5 | Investment import + holdings + basic valuation | User can track supported investments |
| 6 | Lightweight budgets | User can compare planned vs actual spending |
| 7 | Responsive, security, performance and release hardening | MVP release candidate |

Do not start all service domains in parallel. Sequence dependencies and demonstrate a complete working user journey at each milestone.

## 14. Figma and prototype plan

Existing Figma workspace: [FinSight — MVP Product & UX](https://www.figma.com/design/HnLiAm3VAV1qnVsmISVT7R).

The current Figma Starter plan has a three-page limit in the working file. Keep the existing grouped structure:
- `00 — Product Map & Foundations`
- `01 — Design Foundations & Components`
- `02 — MVP Screens`

### Completed Product A prototype foundation — 6 December 2026

- Consolidated the Product Map and Overview around Product A — All-in-One Personal Finance Tracker. Product B capabilities remain deferred.
- Reworked the Overview concept for tracked accounts, cash flow, transaction review, lightweight budgets and visible sample-data disclosure. Removed the advanced portfolio-allocation/insights presentation from this first-release landing concept.
- Added editable desktop activation screens for sign-up, email verification, post-verification Personal workspace setup, provisioning pending, workspace ready and sign-in.
- Added separate empty-data and populated-data Overview states. Sign-in routes to the empty Overview (the approved default landing page); its Add data action starts guided account creation. The confirmed import flow ends at the populated Overview.
- Added/updated the guided first-data screens for bank/card account creation, CSV/XLSX import preview and validation, transaction review, and Overview.
- Added optional last-four-digits and opening-balance fields to the first-account form. Do not request full bank credentials, passwords or OTPs.
- Wired ten native Figma click-through interactions covering sign-up → verification → setup → provisioning → ready → sign-in → empty Overview → add account → import → review → populated Overview.
- Updated the journey reference and copy to preserve the approved Identity lifecycle: verification moves the user to setup; workspace provisioning must complete before normal sign-in. The prototype's buttons simulate these transitions and do not perform real authentication or API calls.
- All displayed balances, counts, account names and transaction rows remain illustrative sample data. They are not calculations from connected accounts.

### Remaining design gates

1. Review the desktop activation and first-import flow for visual consistency, content accuracy and accessibility.
2. Add tablet and mobile states for sign-up, verification, setup, sign-in, account creation, import and transaction review.
3. Design transaction list, detail/edit, duplicate/transfer review and import-history states.
4. Design basic investment holdings and lightweight monthly budget screens.
5. Specify empty, loading, partial-data, validation-error, retry, success and failed-import states.
6. Obtain explicit product-owner design approval before design-to-code implementation.

Do not spend the next design cycle on AI decision lab, scenario planning or advanced investment analysis; those belong to the later Product B evolution.

## 15. Decisions and open product-owner confirmations

**Confirmed**
- Product A — All-in-One Personal Finance Tracker — is the MVP direction.
- Product B is a later evolution.
- The approved microservice architecture is retained.
- Overview is the default post-login destination.
- Manual upload comes before Account Aggregator.
- Neo Aurora branding remains, with simple professional hover/transition behaviour.

**Baseline recommendations to validate during scope review**
- CSV and XLSX first; PDF/OCR deferred.
- Bank accounts and credit cards are the first transaction-led data domains.
- Mutual funds, stocks and ETFs receive basic tracking, not advanced analytics.
- Budgets are lightweight monthly category budgets.
- AI assistant, goals, scenarios and advanced intelligence are deferred.
- Do not add a standalone Import microservice without an explicit architecture decision.

These baseline recommendations are intended to prevent scope creep. Any change should be explicit and recorded before implementation.

## 16. What this document does not authorise

This scope blueprint is a product/UX planning baseline. It does not by itself approve database schemas, API contracts, new microservice boundaries, executable migrations, production service implementation, Figma publication or PR merge. Existing architecture/security/data contracts and their approval gates remain authoritative.


## 17. Responsive activation and first-import variants — 6 December 2026

- Added nine editable mobile counterparts (390 × 1100) and nine tablet counterparts (1024 × 711) on the existing `02 — MVP Screens` page. The original desktop frames remain intact.
- Covered sign-up, email verification, Personal workspace setup, provisioning pending, workspace ready, sign-in, add account, CSV/XLSX import and transaction review.
- Mobile variants use a single-column direction, compact page gutters, a 350px content lane and remove the desktop-only reassurance side panel. Account selection and account details are moved into a vertical sequence; import checks and review actions are moved below primary content.
- Tablet variants preserve the desktop information hierarchy in a scaled 1024px canvas. These are structural responsive drafts, not final breakpoint-approved layouts.
- Structural verification confirmed 18 responsive frames, expected 390px/1024px widths, and retained editable text-layer counts matching each source screen. Desktop source frames were preserved.
- Visual screenshot validation was not available in this pass. Text wrapping, table readability, long-content scrolling, touch-target sizing, safe-area behaviour and fixed-action placement remain visual QA items; do not treat these variants as implementation-ready.
- Responsive duplicates do not yet have prototype interactions wired; the ten approved desktop click-through links remain unchanged.
- Next: visually refine mobile import and review tables into stacked transaction cards or controlled horizontal scrolling; verify account-form and long-screen action placement; then apply responsive rules to Overview, Accounts and Transactions. Obtain product-owner approval before freezing responsive UI contracts or beginning implementation.


## 18. Mobile import and transaction-review refinement — 7 December 2026

- Rebuilt the mobile CSV/XLSX import and transaction-review content as editable, vertically stacked cards instead of compressed desktop-style tables.
- Import screen now presents the selected file, account context, individual preview rows (date, description, type/amount), validation checks and the attention count in a single-column reading order. The Continue action follows the validation explanation; the content measures within the 390 × 1100 frame.
- Review screen now presents an import summary, reusable transaction-card component instances for ready rows, a separately highlighted possible-transfer review card, an uncategorised-transaction review card and explicit integrity guidance. A Confirm reviewed transactions action is placed after the review content.
- Reusable mobile transaction card component created and instantiated for three ordinary sample rows. All new text uses DM Sans; the frame content remains editable.
- Review content is longer than the 1100px frame and requires vertical scrolling to reach the confirmation action. This is intentional content flow, but scroll behaviour and action discoverability still require visual/prototype QA. The current pass did not establish a sticky bottom action.
- Duplicate handling is explained in the integrity guidance, but a dedicated duplicate-candidate card and explicit duplicate-resolution controls remain unfinished. The design still needs a concrete compare/keep-both/mark-duplicate interaction decision before implementation.
- Screenshot validation was unavailable, and the Figma Starter MCP call limit prevented the final duplicate-card/layout pass. These screens are an improved editable design draft, not final approved responsive specs.
- Next: complete a concrete duplicate-candidate example and resolution affordances; validate the full mobile scroll and confirmation action; inspect text wrapping and touch targets; then create responsive Overview, Accounts and Transactions designs. Product-owner approval remains required before contract freeze or implementation.
