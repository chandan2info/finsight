# FinSight --- Product, Architecture & Implementation Blueprint

**Document type:** Product requirements and engineering baseline\
**Version:** 1.2\
**Status:** Approved direction / detailed implementation contracts to be
validated\
**Product:** FinSight\
**Market strategy:** India first, expandable globally\
**Last updated:** 4 December 2026

**WP-04 update:** Identity–Workspace provisioning contract and all six implementation decisions approved on 4 December 2026; see `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md` and `contracts/events/identity-workspace-provisioning/`.

------------------------------------------------------------------------

## 1. Purpose of this document

This document is the single source of truth for FinSight's product
direction, scope, architecture, domain model, database ownership, API
contracts, user journeys, security principles, and development roadmap.

**Mandatory project rule:** Every future design, implementation,
refactor, pull request, migration, API, and deployment decision must be
checked against this document before work begins. If a proposed change
conflicts with this baseline, stop and explain the conflict. Do not
silently change product direction or scope. Update this document only
after an explicit product decision.

This is a blueprint, not a claim that all services, APIs, schemas, or
regulatory integrations have already been implemented. Detailed
contracts must be versioned and validated before production
implementation.

## 2. Product vision

### 2.1 Product definition

FinSight is a **Complete Financial Intelligence Platform**. It helps
individuals understand, analyse, and improve their complete financial
position in one place.

The platform must connect financial information and turn it into useful
intelligence---not merely display transactions, account balances, or an
investment portfolio.

### 2.2 Target users and market

-   Initial audience: salaried professionals and active investors.
-   Initial geography: India.
-   Expansion: designed to support other countries, currencies,
    institutions, and applicable financial conventions.
-   Product model: multi-user SaaS.
-   Initial workspace: Personal.
-   Future workspaces: Family and Business.

### 2.3 Product boundaries

FinSight is: - A consolidated personal financial position and
intelligence platform. - A financial data import, reconciliation,
analysis, investment analytics, planning, and AI-assisted explanation
product.

FinSight is not initially: - A bank, broker, or payment execution
platform. - An automated trading system. - A full accounting/ERP
product. - A system that invents financial facts or guarantees
investment returns.

## 3. Approved product decisions

  -----------------------------------------------------------------------
  Area                                Decision
  ----------------------------------- -----------------------------------
  Product vision                      Complete Financial Intelligence
                                      Platform

  Product model                       Multi-user SaaS

  Initial audience                    Salaried professionals + active
                                      investors

  Geography                           India first, globally extensible

  Initial workspace                   Personal

  Future workspaces                   Family and Business

  Data collection                     Manual uploads first; Account
                                      Aggregator integration as an
                                      additional source

  Backend architecture                Domain-oriented microservices

  Frontend                            Angular

  Backend technology                  Java / Spring Boot

  Database                            PostgreSQL

  Investment analytics                Advanced analytics required

  AI                                  Central product capability from
                                      initial release

  Initial financial categories        Bank accounts, credit cards, mutual
                                      funds, stocks/ETFs

  Later categories                    FD/RD, EPF, PPF, NPS, loans, other
                                      assets/liabilities

  Privacy                             User-controlled cloud intelligence;
                                      strict workspace isolation

  AI data access                      Only authorised workspace financial
                                      data, controlled by user
                                      permissions
  -----------------------------------------------------------------------

### 3.1 Scope versus delivery phases

The full product vision is broader than the first release. Financial
categories will be delivered in phases, while the initial release must
provide deep intelligence for the categories it supports.

**Initial release categories (Phase 1):** 1. Bank accounts. 2. Credit
cards. 3. Mutual funds. 4. Stocks and ETFs.

**Later category expansion:** - FD and RD. - EPF, PPF and NPS. - Loans
and liabilities. - Property, gold, vehicles, cash, and other assets.

The initial release must include the agreed advanced investment
analytics, financial analytics, planning, forecasting, and AI
capabilities for the supported data. Do not interpret phased category
expansion as permission to remove advanced intelligence from the initial
release.

Data completeness must always be disclosed. For example, retirement
projections may be available initially but will be incomplete if EPF,
PPF, or NPS data has not been added.

## 4. Product capabilities

### 4.1 Personal finance intelligence

-   Income and expense tracking.
-   Bank account and balance analysis.
-   Credit card purchases, refunds, settlements, dues, and billing
    cycles.
-   Cash-flow analysis.
-   Savings rate and spending patterns.
-   Recurring payment detection.
-   Monthly and annual comparisons.

### 4.2 Investment intelligence

-   Mutual funds, stocks, and ETFs.
-   Complete investment transaction history.
-   SIPs, purchases, sales, redemptions, switches, and dividends.
-   Holdings, quantities, units, and valuations.
-   XIRR and absolute returns.
-   Realised and unrealised gains.
-   Asset allocation and concentration.
-   Mutual fund overlap.
-   Benchmark comparisons.
-   Corporate actions and dividend analysis.

### 4.3 Complete financial position

-   Assets and liabilities.
-   Total net worth.
-   Account balances.
-   Savings and investments.
-   Loans and outstanding obligations as categories are added.
-   Historical net-worth changes.

### 4.4 Financial analytics and planning

-   Budgets and spending limits.
-   Savings and financial goals.
-   Emergency fund analysis.
-   Loan repayment and prepayment scenarios.
-   Future cash-flow projections.
-   Net-worth projections.
-   Retirement and financial independence estimates.
-   What-if analysis.

Forecasts must clearly disclose assumptions and must not be presented as
guaranteed outcomes.

### 4.5 AI financial intelligence

-   Conversational financial assistant.
-   Personalised insights and explanations.
-   AI-assisted transaction classification.
-   Spending and investment analysis.
-   Financial anomaly detection.
-   Financial trend explanations.
-   Forecast and scenario explanations.

AI is an interpretation and assistance layer over validated data and
calculations. It must not independently execute trades, transfer money,
or modify financial records.

## 5. Product principles and non-negotiable rules

1.  Financial accuracy is more important than apparent completeness.
2.  Imported data must retain source provenance.
3.  Duplicate transactions must not be counted twice.
4.  Internal transfers must not be treated as income or expenses.
5.  Investment contributions must not be treated as consumption.
6.  Credit card settlements must not duplicate the original card
    purchase expense.
7.  Unrealised gains are not cash income.
8.  AI must not invent financial values or calculations.
9.  Financial calculations must be deterministic, testable, and
    reproducible.
10. AI access must be permission-aware for every request.
11. Workspace boundaries must be enforced server-side.
12. Users must be able to inspect and correct uncertain classifications.
13. Missing or incomplete data must be disclosed.
14. Changes to financial records must be auditable.
15. Product scope must not drift without an explicit decision and a
    documented update.

## 6. Logical architecture

### 6.1 Architecture direction

Use a domain-oriented microservices architecture with: - Independent
business and data ownership per service. - REST APIs for synchronous
requests. - Versioned domain events for asynchronous workflows. - An API
Gateway as the external entry point. - PostgreSQL for relational data. -
Private object storage for original statements and generated
documents. - A message broker for background processing and domain
events. - Deterministic financial calculation services. - A
permission-aware AI orchestration service.

Microservices introduce operational complexity. Services should be
implemented and deployed incrementally with standard templates,
observability, retry handling, and automated contract tests.

### 6.2 Logical component flow

``` text
Angular Web Application
  |
  v
API Gateway / BFF
  |
  +--> Identity Service
  +--> Workspace Service
  +--> Account Service
  +--> Import Service
  +--> Transaction Service
  +--> Investment Service
  +--> Market Data Service
  +--> Analytics Service
  +--> Planning Service
  +--> AI Intelligence Service
  +--> Notification Service
  +--> AA Integration Service
  |
  +--> Event Bus / Message Broker
  |
  +--> Service-owned PostgreSQL databases
  +--> Private encrypted object storage
  +--> Approved external market-data / AA / AI providers
```

### 6.3 Architecture principles

-   A service owns its data and business rules.
-   No service directly reads or writes another service's database.
-   Cross-service workflows use APIs or events.
-   Use transactional outbox/inbox patterns for reliable event delivery.
-   Events must be versioned and idempotently processed.
-   Long-running imports and calculations run asynchronously.
-   Use correlation IDs and distributed tracing.
-   Avoid distributed transactions; use sagas or compensating actions
    where needed.
-   The browser must not be trusted to enforce permissions.
-   Do not deploy Kubernetes solely because the system uses
    microservices; use managed container infrastructure until scale
    justifies more complexity.

## 7. Domain model

### 7.1 Core entities and relationships

``` mermaid
erDiagram
    USER ||--o{ WORKSPACE_MEMBERSHIP : joins
    WORKSPACE ||--o{ WORKSPACE_MEMBERSHIP : has
    WORKSPACE ||--o{ FINANCIAL_ACCOUNT : owns
    WORKSPACE ||--o{ IMPORT_JOB : initiates
    FINANCIAL_ACCOUNT ||--o{ TRANSACTION : contains
    IMPORT_JOB ||--o{ SOURCE_RECORD : produces
    SOURCE_RECORD ||--o| TRANSACTION : normalizes_to
    WORKSPACE ||--o{ PORTFOLIO : owns
    PORTFOLIO ||--o{ HOLDING : contains
    PORTFOLIO ||--o{ INVESTMENT_TRANSACTION : records
    WORKSPACE ||--o{ FINANCIAL_GOAL : defines
    WORKSPACE ||--o{ BUDGET : defines
    WORKSPACE ||--o{ AI_PERMISSION : controls
    WORKSPACE ||--o{ AA_CONSENT : authorizes
    WORKSPACE ||--o{ ASSET_LIABILITY : tracks

    USER {
      uuid id PK
      string email
      string status
    }
    WORKSPACE {
      uuid id PK
      string name
      string type
      string base_currency
      string country_code
    }
    WORKSPACE_MEMBERSHIP {
      uuid id PK
      uuid user_id FK
      uuid workspace_id FK
      string role
      string status
    }
    FINANCIAL_ACCOUNT {
      uuid id PK
      uuid workspace_id FK
      string account_type
      string institution
      string currency
      string masked_identifier
    }
    TRANSACTION {
      uuid id PK
      uuid workspace_id FK
      uuid account_id FK
      date transaction_date
      decimal amount
      string direction
      string category
      string classification_status
    }
    IMPORT_JOB {
      uuid id PK
      uuid workspace_id FK
      string source_type
      string status
    }
    SOURCE_RECORD {
      uuid id PK
      uuid import_job_id FK
      int record_number
      json raw_payload
    }
    PORTFOLIO {
      uuid id PK
      uuid workspace_id FK
      string portfolio_type
    }
    HOLDING {
      uuid id PK
      uuid portfolio_id FK
      string instrument_id
      decimal quantity
    }
    INVESTMENT_TRANSACTION {
      uuid id PK
      uuid portfolio_id FK
      string instrument_id
      string transaction_type
      decimal quantity
      decimal price
    }
    FINANCIAL_GOAL {
      uuid id PK
      uuid workspace_id FK
      decimal target_amount
      date target_date
    }
    BUDGET {
      uuid id PK
      uuid workspace_id FK
      decimal amount
      string period
    }
    AI_PERMISSION {
      uuid id PK
      uuid workspace_id FK
      string data_scope
      boolean enabled
    }
    AA_CONSENT {
      uuid id PK
      uuid workspace_id FK
      string consent_reference
      string status
    }
    ASSET_LIABILITY {
      uuid id PK
      uuid workspace_id FK
      string record_type
      decimal current_value
    }
```

### 7.2 Domain ownership

  -----------------------------------------------------------------------
  Domain                              Owns
  ----------------------------------- -----------------------------------
  Identity                            User identity, authentication,
                                      sessions

  Workspace                           Workspaces, memberships, roles,
                                      permissions

  Account                             Financial account registry and
                                      account ownership

  Import                              Original files, extraction jobs,
                                      source records

  Transaction                         Normalised transactions,
                                      classification, matching,
                                      reconciliation

  Investment                          Instruments, trades, holdings,
                                      corporate actions

  Market Data                         NAV, prices, benchmarks, historical
                                      valuations

  Analytics                           Cash flow, net worth, portfolio
                                      metrics and calculation snapshots

  Planning                            Budgets, goals, scenario
                                      assumptions and forecasts

  AI                                  Conversations, permissions,
                                      insights, evidence references

  Integration                         AA connections, consent lifecycle,
                                      retrieval sessions

  Notification                        User notifications and delivery
                                      status
  -----------------------------------------------------------------------

## 8. Microservice breakdown

  -----------------------------------------------------------------------
  Service                 Responsibilities        Initial priority
  ----------------------- ----------------------- -----------------------
  API Gateway             Routing, rate limits,   P0
                          correlation, auth       
                          enforcement             

  Identity Service        Registration, login,    P0
                          tokens, sessions        

  Workspace Service       Personal workspace,     P0
                          membership, permissions 

  Account Service         Bank/card account       P0
                          registry                

  Import Service          Uploads, parsers,       P0
                          extraction, import jobs 

  Transaction Service     Classification,         P0
                          deduplication,          
                          transfers,              
                          reconciliation          

  Investment Service      MF/stocks, trades,      P0
                          holdings, corporate     
                          actions                 

  Market Data Service     NAV, prices,            P0
                          benchmarks, historical  
                          data                    

  Analytics Service       Cash flow, XIRR, net    P0
                          worth, performance      

  Planning Service        Budgets, goals,         P0
                          forecasts, scenarios    

  AI Intelligence Service Assistant, insights,    P0
                          evidence and            
                          permissions             

  Notification Service    Alerts and import       P1
                          notifications           

  AA Integration Service  Consent and authorised  P1
                          data retrieval          

  Asset & Liability       FD/RD, retirement       P2
  Service                 assets, loans and other 
                          assets                  
  -----------------------------------------------------------------------

P0 services support the initial product. P1 and P2 indicate delivery
sequencing, not removal from the product vision.

### 8.1 Repository layout

Use a monorepo initially with separately buildable and deployable
services.

``` text
finsight/
├── frontend/
│   └── finsight-web/
├── backend/
│   ├── api-gateway/
│   ├── identity-service/
│   ├── workspace-service/
│   ├── account-service/
│   ├── import-service/
│   ├── transaction-service/
│   ├── investment-service/
│   ├── market-data-service/
│   ├── analytics-service/
│   ├── planning-service/
│   ├── ai-intelligence-service/
│   ├── notification-service/
│   └── aa-integration-service/
├── contracts/
│   ├── openapi/
│   ├── events/
│   └── schemas/
├── infrastructure/
│   ├── docker/
│   ├── deployment/
│   ├── monitoring/
│   └── database/
└── docs/
    ├── product-requirements.md
    ├── architecture.md
    ├── domain-model.md
    ├── api-contracts.md
    ├── security.md
    └── implementation-roadmap.md
```

### 8.2 Standard Java service structure

``` text
service-name/
├── controller/
├── application/
│   ├── service/
│   └── serviceImpl/
├── domain/
│   ├── model/
│   ├── repository/
│   └── event/
├── infrastructure/
│   ├── persistence/
│   ├── messaging/
│   └── external/
├── dto/
│   ├── request/
│   └── response/
├── mapper/
├── validation/
├── exception/
└── config/
```

Business rules belong in domain/application layers. Controllers should
validate request shape and delegate. Do not expose persistence entities
directly as API responses.

## 9. Database architecture and schema

### 9.1 Database ownership

Use PostgreSQL. Each service owns its schema/database and credentials.
For an initial deployment, databases may share a managed PostgreSQL
cluster while retaining separate logical database ownership.

  Service       Database
  ------------- ----------------
  Identity      identity_db
  Workspace     workspace_db
  Account       account_db
  Import        import_db
  Transaction   transaction_db
  Investment    investment_db
  Market Data   market_data_db
  Analytics     analytics_db
  Planning      planning_db
  AI            ai_db
  Integration   integration_db

### 9.2 Shared conventions

-   UUID primary keys.
-   `workspace_id` on workspace-owned records.
-   `created_at`, `updated_at`, and where relevant `created_by`.
-   `version` for optimistic locking.
-   ISO 4217 currency codes.
-   Decimal/numeric types for money and quantities; never floating
    point.
-   UTC timestamps, while retaining original institution-local dates
    where required.
-   Explicit source and import provenance.
-   Auditable correction/reversal for financial records.
-   Referential integrity within each service database.
-   Cross-service references are identifiers, not database foreign keys.

### 9.3 Identity database

**users** - id UUID PK - email unique - password_hash - display_name -
status - verified_at - created_at - updated_at

**user_sessions** - id UUID PK - user_id - refresh_token_hash -
expires_at - revoked_at - created_at

**login_audit** - id UUID PK - user_id - event_type - ip_hash -
created_at

### 9.4 Workspace database

**workspaces** - id UUID PK - name - workspace_type - base_currency -
country_code - status - created_at - updated_at

**workspace_memberships** - id UUID PK - workspace_id - user_id - role -
status - created_at

**workspace_invitations** - id UUID PK - workspace_id - email - role -
token_hash - expires_at - status

**workspace_permissions** - id UUID PK - workspace_id - member_id -
resource - permission

### 9.5 Account database

**financial_accounts** - id UUID PK - workspace_id - account_type -
institution_id - display_name - currency - masked_identifier - status -
created_at - updated_at

**account_ownership** - id UUID PK - account_id - owner_type -
owner_reference - access_policy

**account_balances** - id UUID PK - account_id - balance -
balance_date - source_type - created_at

**institutions** - id UUID PK - name - country_code - institution_type

### 9.6 Import database

**documents** - id UUID PK - workspace_id - storage_key - file_name -
mime_type - checksum - status - uploaded_at

**import_jobs** - id UUID PK - workspace_id - document_id -
import_type - status - error_summary - created_at - completed_at

**import_batches** - id UUID PK - import_job_id - parser_version -
started_at - completed_at

**source_records** - id UUID PK - import_job_id - record_number -
raw_payload JSONB - source_reference - processing_status

**import_errors** - id UUID PK - import_job_id - record_number -
error_code - details JSONB

### 9.7 Transaction database

**transactions** - id UUID PK - workspace_id - account_id -
transaction_date - amount NUMERIC - currency - direction - description -
category_id - transaction_type - classification_status - version -
created_at - updated_at

**transaction_sources** - id UUID PK - transaction_id -
source_record_id - source_type - external_reference

**transaction_categories** - id UUID PK - workspace_id nullable for
system categories - name - parent_id - category_type

**classification_results** - id UUID PK - transaction_id -
predicted_category - confidence - method - explanation - status -
model_or_rule_version

**transfer_matches** - id UUID PK - debit_transaction_id -
credit_transaction_id - match_status - match_reason

**transaction_duplicates** - id UUID PK - transaction_id -
duplicate_transaction_id - match_reason

**reconciliation_runs** - id UUID PK - account_id - period_start -
period_end - expected_balance - calculated_balance - status

### 9.8 Investment database

**investment_accounts** - id UUID PK - workspace_id - account_id -
broker_or_platform

**instruments** - id UUID PK - isin - symbol - name - instrument_type -
exchange - currency

**portfolios** - id UUID PK - workspace_id - name - portfolio_type

**investment_transactions** - id UUID PK - portfolio_id -
instrument_id - transaction_type - trade_date - quantity NUMERIC -
unit_price NUMERIC - fees NUMERIC - currency - source_reference

**holdings** - id UUID PK - portfolio_id - instrument_id - quantity
NUMERIC - average_cost NUMERIC - as_of_date

**corporate_actions** - id UUID PK - instrument_id - action_type -
effective_date - ratio - details JSONB

**dividends** - id UUID PK - portfolio_id - instrument_id - amount
NUMERIC - payment_date - currency

### 9.9 Market Data database

**market_prices** - instrument_id - price_date - close_price NUMERIC -
currency - provider

**mutual_fund_nav** - scheme_code - nav_date - nav_value NUMERIC -
provider

**benchmarks** - id UUID PK - benchmark_code - name - currency

**benchmark_values** - benchmark_id - value_date - value NUMERIC

**market_data_imports** - id UUID PK - provider - dataset - status -
retrieved_at

### 9.10 Analytics database

**cashflow_snapshots** - workspace_id - period - income NUMERIC -
expenses NUMERIC - investments NUMERIC - net_cashflow NUMERIC

**net_worth_snapshots** - workspace_id - snapshot_date - assets
NUMERIC - liabilities NUMERIC - net_worth NUMERIC

**portfolio_valuations** - portfolio_id - valuation_date -
invested_amount NUMERIC - market_value NUMERIC

**performance_metrics** - portfolio_id - metric_type - period - value
NUMERIC - calculated_at

**analytics_jobs** - id UUID PK - workspace_id - calculation_type -
status - input_version

### 9.11 Planning database

**budgets** - id UUID PK - workspace_id - period - amount NUMERIC -
currency

**budget_categories** - id UUID PK - budget_id - category_id -
limit_amount NUMERIC

**financial_goals** - id UUID PK - workspace_id - goal_type -
target_amount NUMERIC - target_date

**goal_contributions** - id UUID PK - goal_id - amount NUMERIC -
contribution_date

**scenario_assumptions** - id UUID PK - workspace_id - scenario_type -
assumptions JSONB

**forecast_results** - id UUID PK - workspace_id - scenario_id -
period - projected_value NUMERIC

### 9.12 AI database

**ai_permissions** - id UUID PK - workspace_id - data_scope - enabled -
granted_by - updated_at

**ai_conversations** - id UUID PK - workspace_id - user_id - title -
created_at

**ai_messages** - id UUID PK - conversation_id - role - content -
created_at

**ai_evidence** - id UUID PK - message_id - source_type - source_id -
calculation_reference

**ai_insights** - id UUID PK - workspace_id - insight_type - severity -
evidence_reference - status

### 9.13 Integration database

**aa_providers** - id UUID PK - provider_name - status -
configuration_reference

**aa_connections** - id UUID PK - workspace_id - provider_id - status

**aa_consents** - id UUID PK - workspace_id - consent_handle - purpose -
data_types - expiry_at - status

**aa_fetch_sessions** - id UUID PK - consent_id - session_reference -
status - requested_at

**integration_events** - id UUID PK - provider_id - event_reference -
event_type - processed_at

This is a logical schema baseline. Before migrations, define complete
column types, indexes, unique constraints, retention, encryption,
partitioning where justified, and service-specific migration ownership.

## 10. Financial semantics and calculation rules

### 10.1 Non-negotiable transaction semantics

1.  A bank debit to a broker is a transfer/funding event, not a stock
    purchase.
2.  A credit card purchase is an expense; card bill settlement is not
    another expense.
3.  Mutual fund and stock purchases are investment contributions, not
    household consumption.
4.  Unrealised gains are not cash income.
5.  Dividends are income; reinvested dividends must not be counted
    twice.
6.  Refunds and reversals retain a relationship to the original
    transaction.
7.  Every imported record retains source and import provenance.
8.  Corrections are auditable.

### 10.2 Core formulas

Net worth:

`Net Worth = Total Assets - Total Liabilities`

Cash reconciliation:

`Closing Balance = Opening Balance + Credits - Debits`

Investment XIRR: - Use dated cash flows and a validated numerical
solver. - Include contributions, withdrawals, and terminal market value
with correct cash-flow signs. - Define treatment of fees, taxes,
dividends, switches, and corporate actions. - Do not calculate
meaningful historical XIRR from only the latest holdings value. -
Disclose missing transaction history and incomplete data.

All investment metrics must store calculation version and input data
version for reproducibility.

## 11. API contract blueprint

### 11.1 API standards

-   REST APIs under `/api/v1`.
-   OpenAPI 3 specifications.
-   JSON request and response bodies.
-   Standard error format.
-   Workspace authorization on every protected operation.
-   User identity derived from the verified access token.
-   Client-supplied workspace IDs must be validated against membership
    and resource ownership.
-   `Idempotency-Key` for uploads, imports, and retryable commands.
-   Optimistic locking for updates.
-   Cursor pagination for large transaction lists.
-   Correlation ID on every request.

Standard error:

``` json
{
  "type": "https://api.finsight.in/errors/validation",
  "title": "Validation failed",
  "status": 400,
  "code": "INVALID_TRANSACTION_DATE",
  "detail": "Transaction date is outside the supported import range.",
  "correlationId": "7a2e..."
}
```

### 11.2 Identity and workspace APIs

  Method   Endpoint                             Purpose
  -------- ------------------------------------ ----------------------------
  POST     `/api/v1/auth/register`              Create user
  POST     `/api/v1/auth/login`                 Authenticate
  POST     `/api/v1/auth/refresh`               Refresh session
  POST     `/api/v1/auth/logout`                Revoke session
  GET      `/api/v1/users/me`                   Current user
  POST     `/api/v1/workspaces`                 Create workspace
  GET      `/api/v1/workspaces`                 List accessible workspaces
  GET      `/api/v1/workspaces/{id}`            Workspace details
  GET      `/api/v1/workspaces/{id}/members`    List members
  PUT      `/api/v1/workspaces/{id}/settings`   Update settings

### 11.3 Account APIs

  Method   Endpoint                            Purpose
  -------- ----------------------------------- -------------------
  POST     `/api/v1/accounts`                  Create account
  GET      `/api/v1/accounts`                  List accounts
  GET      `/api/v1/accounts/{id}`             Account details
  PUT      `/api/v1/accounts/{id}`             Update account
  GET      `/api/v1/accounts/{id}/balances`    Balance history
  POST     `/api/v1/accounts/{id}/reconcile`   Reconcile account

### 11.4 Import APIs

  Method   Endpoint                          Purpose
  -------- --------------------------------- --------------------------
  POST     `/api/v1/imports/uploads`         Request upload session
  POST     `/api/v1/imports/{id}/complete`   Confirm upload
  POST     `/api/v1/imports/{id}/process`    Start extraction
  GET      `/api/v1/imports/{id}`            Import status
  GET      `/api/v1/imports/{id}/records`    Review extracted records
  POST     `/api/v1/imports/{id}/confirm`    Confirm records
  POST     `/api/v1/imports/{id}/cancel`     Cancel import
  GET      `/api/v1/imports`                 Import history

Upload workflow: 1. API creates a short-lived upload URL. 2. Browser
uploads directly to private object storage. 3. Browser confirms upload
completion. 4. Import service validates checksum, file format, size, and
safety. 5. Background workers extract records. 6. Normalisation and
duplicate detection run. 7. Uncertain records are presented for review.
8. Confirmed records are committed to the appropriate domain service.

### 11.5 Transaction APIs

  -------------------------------------------------------------------------------------------------------
  Method                  Endpoint                                                Purpose
  ----------------------- ------------------------------------------------------- -----------------------
  GET                     `/api/v1/transactions`                                  Search and filter

  GET                     `/api/v1/transactions/{id}`                             Transaction details

  PATCH                   `/api/v1/transactions/{id}`                             Correct transaction

  POST                    `/api/v1/transactions/bulk-review`                      Review multiple records

  POST                    `/api/v1/transactions/{id}/classifications`             Confirm/correct
                                                                                  category

  GET                     `/api/v1/transactions/review-queue`                     Uncertain records

  GET                     `/api/v1/transactions/transfers/matches`                Potential transfer
                                                                                  matches

  POST                    `/api/v1/transactions/transfers/matches/{id}/confirm`   Confirm transfer pair
  -------------------------------------------------------------------------------------------------------

### 11.6 Investment APIs

  Method   Endpoint                             Purpose
  -------- ------------------------------------ -----------------------------
  POST     `/api/v1/investments/portfolios`     Create portfolio
  GET      `/api/v1/investments/portfolios`     List portfolios
  GET      `/api/v1/investments/holdings`       Consolidated holdings
  GET      `/api/v1/investments/transactions`   Investment transactions
  POST     `/api/v1/investments/imports`        Import investment statement
  GET      `/api/v1/investments/performance`    Returns and performance
  GET      `/api/v1/investments/xirr`           XIRR
  GET      `/api/v1/investments/allocation`     Asset allocation
  GET      `/api/v1/investments/overlap`        Fund overlap
  GET      `/api/v1/investments/benchmarks`     Benchmark comparison
  GET      `/api/v1/investments/dividends`      Dividend history
  GET      `/api/v1/investments/gains`          Realised/unrealised gains

### 11.7 Analytics and planning APIs

  Method   Endpoint                                    Purpose
  -------- ------------------------------------------- -------------------------
  GET      `/api/v1/analytics/overview`                Financial overview
  GET      `/api/v1/analytics/cashflow`                Income and expenses
  GET      `/api/v1/analytics/net-worth`               Assets less liabilities
  GET      `/api/v1/analytics/financial-health`        Financial indicators
  GET      `/api/v1/analytics/trends`                  Historical trends
  POST     `/api/v1/planning/budgets`                  Create budget
  GET      `/api/v1/planning/budgets`                  List budgets
  POST     `/api/v1/planning/goals`                    Create goal
  GET      `/api/v1/planning/goals`                    List goals
  POST     `/api/v1/planning/scenarios`                Create scenario
  POST     `/api/v1/planning/scenarios/{id}/run`       Calculate projection
  GET      `/api/v1/planning/scenarios/{id}/results`   Scenario results

### 11.8 AI APIs

  Method   Endpoint                                   Purpose
  -------- ------------------------------------------ -----------------------
  POST     `/api/v1/ai/conversations`                 Create conversation
  POST     `/api/v1/ai/conversations/{id}/messages`   Ask question
  GET      `/api/v1/ai/conversations/{id}`            Conversation history
  GET      `/api/v1/ai/insights`                      Generated insights
  GET      `/api/v1/ai/permissions`                   AI access settings
  PUT      `/api/v1/ai/permissions`                   Update AI permissions

Example request:

``` json
{
  "message": "Explain my investment performance over the last year.",
  "context": {
    "period": "LAST_12_MONTHS",
    "include": ["mutual_funds", "stocks"]
  }
}
```

The server must independently verify permissions, retrieve validated
data and calculations, and return evidence references.

Example response:

``` json
{
  "answer": "Your portfolio increased in value during the selected period.",
  "period": "LAST_12_MONTHS",
  "evidence": [
    {
      "type": "portfolio_performance",
      "referenceId": "performance-123",
      "calculation": "XIRR"
    }
  ],
  "dataCompleteness": "PARTIAL",
  "assumptions": [],
  "generatedAt": "2026-12-04T12:00:00Z"
}
```

Example values and identifiers are illustrative. Actual values must come
from the Investment and Analytics services.

## 12. Account Aggregator integration

### 12.1 Product direction

FinSight supports manual uploads first and Account Aggregator
integration as an additional data source. Both sources must enter the
same normalisation, validation, deduplication, and reconciliation
pipeline.

### 12.2 Regulatory/eligibility gate

FinSight must not assume an ordinary SaaS company can directly act as an
FIU. Confirm regulatory eligibility and an appropriate partner model
before committing to a direct production integration. Obtain legal and
partner confirmation against the current RBI framework and applicable
specifications.

Do not collect bank passwords or imitate an AA consent journey.

### 12.3 AA workflow

``` mermaid
sequenceDiagram
    actor User
    participant UI as FinSight UI
    participant AA as AA Integration Service
    participant Provider as AA Provider
    participant FIP as Financial Institution
    participant Import as Import Service
    participant Tx as Transaction Service

    User->>UI: Connect account
    UI->>AA: Request connection
    AA->>Provider: Initiate consent request
    Provider->>User: Consent authorisation
    User->>Provider: Approve consent
    Provider->>AA: Consent status callback
    AA->>Provider: Request authorised information
    Provider->>FIP: Retrieve data
    FIP-->>Provider: Financial information
    Provider-->>AA: Financial information
    AA->>Import: Submit retrieved data
    Import->>Tx: Normalised transactions
    Tx-->>UI: Import/reconciliation status
    UI-->>User: Review uncertain records
```

### 12.4 AA requirements

-   Consent purpose, data types, validity, and expiry.
-   Consent revocation and renewal.
-   Callback authentication and replay protection.
-   Secure handling of encrypted financial information.
-   Retrieval session tracking.
-   Data minimisation and retention controls.
-   Duplicate prevention between uploads and AA data.
-   Audit of consent and retrieval activity.
-   Provider-independent adapter interface.

## 13. User journeys

### 13.1 Registration and onboarding

``` mermaid
flowchart TD
    A[Visit FinSight] --> B[Register]
    B --> C[Verify identity]
    C --> D[Create Personal Workspace]
    D --> E[Set country and currency]
    E --> F[Choose financial categories]
    F --> G[Guided onboarding]
    G --> H[Dashboard]
```

Users can skip optional setup steps, resume later, and access a partial
dashboard. The dashboard must communicate missing data.

### 13.2 Bank statement upload

1.  Open Import Centre.
2.  Select Bank Statement.
3.  Select or create bank account.
4.  Upload PDF, CSV, or Excel.
5.  Detect statement format.
6.  Extract records asynchronously.
7.  Run duplicate and balance checks.
8.  Apply rules and AI classification.
9.  Review uncertain records.
10. Confirm records.
11. Update transactions and analytics.

### 13.3 Mutual fund and stock import

1.  Select investment statement type/platform.
2.  Upload CAS or supported broker statement.
3.  Extract holdings and transactions.
4.  Resolve instruments.
5.  Obtain available NAV and market prices.
6.  Calculate holdings, returns, gains, and allocation.
7.  Update consolidated financial analytics.

### 13.4 Dashboard

The dashboard should answer: - What is my current financial position? -
How much money came in and went out? - What did I spend? - How much did
I invest? - What is my portfolio worth? - How much debt do I have? - How
has my net worth changed?

### 13.5 AI assistant

1.  User asks a question.
2.  AI identifies relevant financial domains.
3.  It verifies workspace membership and AI permissions.
4.  It requests validated data/calculations from domain services.
5.  It returns a grounded answer with evidence references.
6.  User can open the relevant transaction, portfolio, or calculation.

### 13.6 Account Aggregator

1.  User selects Connect Account.
2.  FinSight creates an authorised consent request.
3.  User completes the provider consent flow.
4.  FinSight receives consent status.
5.  Authorised information is retrieved.
6.  Import pipeline normalises and reconciles it.
7.  User reviews uncertain matches.

## 14. Security, privacy, and reliability

  -----------------------------------------------------------------------
  Area                                Required controls
  ----------------------------------- -----------------------------------
  Authentication                      Secure password hashing, token
                                      rotation, session revocation, MFA
                                      option

  Authorisation                       Workspace membership and resource
                                      permission checks on every
                                      protected request

  Data isolation                      Tenant-scoped queries, database
                                      constraints, automated isolation
                                      tests

  Documents                           Private object storage, encryption,
                                      short-lived access URLs

  Financial data                      Encryption in transit and at rest,
                                      sensitive field protection

  AI                                  Permission enforcement, evidence
                                      references, restricted context

  Audit                               Access, financial corrections,
                                      permission changes, consent events

  Imports                             File validation, malware scanning,
                                      checksum, duplicate controls

  Integrations                        Authenticated callbacks, replay
                                      protection, secret management

  Reliability                         Retry policy, idempotency,
                                      dead-letter handling, backups and
                                      recovery tests
  -----------------------------------------------------------------------

### 14.1 Authorisation sequence

Every protected operation must: 1. Authenticate the user. 2. Resolve the
active workspace. 3. Verify membership. 4. Verify resource-level
permission. 5. Verify resource ownership by the workspace. 6. Execute
the operation. 7. Record required audit events.

### 14.2 AI privacy

-   AI must not have unrestricted database credentials.
-   AI retrieves only necessary data from authorised services.
-   Permission is enforced on every request.
-   Revoking permission blocks future access.
-   External AI processing must follow approved privacy and
    data-processing arrangements.
-   Financial data must not be used to train public models contrary to
    the product privacy commitment.

## 15. Event and integration contracts

Use versioned domain events. Initial event catalogue:

  Event                                 Producer         Consumers
  ------------------------------------- ---------------- -------------------------
  `UserRegistered.v1`                   Identity         Notification
  `UserEmailVerified.v1`                Identity         Workspace
  `WorkspaceCreated.v1`                 Workspace        Account, Analytics
  `PersonalWorkspaceProvisioned.v1`     Workspace        Identity
  `AccountCreated.v1`                   Account          Import, Analytics
  `DocumentUploaded.v1`                 Import           Import workers
  `ImportCompleted.v1`                  Import           Transaction, Investment
  `TransactionsNormalised.v1`           Transaction      Analytics, AI
  `TransactionsClassified.v1`           Transaction      Analytics
  `ReconciliationCompleted.v1`          Transaction      Analytics
  `InvestmentTransactionsImported.v1`   Investment       Analytics
  `MarketDataUpdated.v1`                Market Data      Investment, Analytics
  `PortfolioValuationUpdated.v1`        Investment       Analytics, AI
  `AnalyticsSnapshotUpdated.v1`         Analytics        AI, Notification
  `AConsentGranted.v1`                  AA Integration   Import
  `AConsentRevoked.v1`                  AA Integration   Import, AI

Every event should include: - `eventId` - `eventType` - `eventVersion` -
`occurredAt` - `correlationId` - `workspaceId` where applicable -
`aggregateId` - `payload`

Use an outbox table and idempotent consumers. Do not place sensitive raw
financial data in broad event payloads; pass secure references where
appropriate.

## 16. Development milestones and release plan

### Milestone 1 --- SaaS foundation

-   Angular shell.
-   API Gateway.
-   Identity and authentication.
-   Personal workspace.
-   Workspace membership and isolation.
-   PostgreSQL infrastructure.
-   Audit and observability.

Exit: Users can register, log in, create a Personal workspace, and
access only authorised data.

### Milestone 2 --- Accounts and imports

-   Account management.
-   Private document storage.
-   PDF, CSV, Excel import.
-   Import lifecycle and parsers.
-   Extraction and provenance.

Exit: User can upload supported statements and inspect extracted
records.

### Milestone 3 --- Transaction intelligence

-   Normalisation.
-   Rules and AI classification.
-   Duplicate detection.
-   Transfer matching.
-   Credit card settlement handling.
-   Review queue and reconciliation.

Exit: Imported records are traceable, classified, and reconciled without
double-counting.

### Milestone 4 --- Investment foundation

-   Mutual fund and stock imports.
-   Instrument master.
-   Investment transactions.
-   Holdings.
-   Corporate actions.
-   NAV and historical market data.

Exit: Holdings and transaction histories reconcile to supported source
statements.

### Milestone 5 --- Advanced investment analytics

-   XIRR and absolute returns.
-   Realised/unrealised gains.
-   Asset allocation.
-   Dividends.
-   Fund overlap.
-   Stock concentration.
-   Benchmark comparison.

Exit: Calculations pass independently validated test cases, including
incomplete history and corporate actions.

### Milestone 6 --- Financial intelligence dashboard

-   Income and expense analytics.
-   Cash flow.
-   Financial health.
-   Supported assets/liabilities.
-   Net worth.
-   Historical trends.

Exit: Dashboard totals reconcile with verified data and disclose missing
categories.

### Milestone 7 --- Financial planning

-   Budgets.
-   Savings goals.
-   Emergency fund analysis.
-   Cash-flow forecasts.
-   Net-worth projections.
-   Retirement and financial independence estimates.
-   What-if scenarios.

Exit: Users can create and compare scenarios with visible assumptions
and reproducible results.

### Milestone 8 --- AI intelligence

-   Permission-aware context.
-   Conversational assistant.
-   Evidence-backed responses.
-   Proactive insights.
-   Anomaly detection.
-   Scenario explanations.

Exit: AI respects access permissions and does not invent calculations or
financial facts.

### Milestone 9 --- Account Aggregator

-   Regulatory eligibility and partner arrangement.
-   Provider adapter.
-   Consent lifecycle.
-   Retrieval sessions.
-   Secure data ingestion.
-   Reconciliation with uploads.

Exit: User-authorised data is retrieved through an approved integration
and reconciled with existing records.

### Milestone 10 --- Production readiness

-   Security assessment.
-   Performance/load tests.
-   Backup and disaster recovery.
-   SaaS billing if approved.
-   Monitoring and incident response.
-   Production rollout.

Exit: Production meets agreed security, reliability, operational, and
performance criteria.

### Release grouping

  -----------------------------------------------------------------------
  Release                 Milestones              Outcome
  ----------------------- ----------------------- -----------------------
  Foundation              1--3                    SaaS with bank and card
                                                  imports

  Financial intelligence  4--8                    Initial complete
                                                  product with
                                                  investments, planning,
                                                  and AI

  Connected finance       9                       Account Aggregator

  Production expansion    10                      Production-ready
                                                  platform
  -----------------------------------------------------------------------

## 17. Definition of done for initial release

  -----------------------------------------------------------------------
  Test area                           Acceptance requirement
  ----------------------------------- -----------------------------------
  SaaS                                Multiple users operate
                                      independently

  Workspace                           No cross-workspace data access

  Import                              Supported bank, card, MF, stock
                                      statements import

  Transactions                        Duplicate detection and transfer
                                      matching work

  Classification                      High-confidence automation and
                                      uncertain review work

  Reconciliation                      Statement balances reconcile

  Investments                         Holdings and transaction history
                                      are consistent

  Analytics                           XIRR, gains, allocation, benchmarks
                                      validated

  Financial position                  Cash flow and net worth use correct
                                      semantics

  Planning                            Budgets, goals, forecasts use
                                      explicit assumptions

  AI                                  Answers are permission-aware and
                                      evidence-backed

  Security                            Access, audit, and document
                                      protection tested

  Reliability                         Import retries do not duplicate
                                      records
  -----------------------------------------------------------------------

## 18. Proposed operational targets

These are proposed service-level objectives, not measured performance
claims: - Dashboard API p95: under 1 second for normal
precomputed/cached views. - Standard API p95: under 500 ms, excluding
external provider calls and heavy calculations. - Imports: asynchronous
with visible progress and recoverable failure. - Frequently accessed
dashboard metrics: precomputed snapshots where appropriate. -
Availability target after stabilisation: 99.9% monthly. - Recovery
objectives and acceptable data-loss windows: explicitly defined and
tested before production.

## 19. Architecture decision records required

Before implementation, create and approve: 1. ADR-001: Multi-tenant
workspace model. 2. ADR-002: Microservice boundaries and ownership. 3.
ADR-003: PostgreSQL service database ownership. 4. ADR-004: Event-driven
communication and outbox. 5. ADR-005: Financial transaction and ledger
semantics. 6. ADR-006: Statement parsing and source provenance. 7.
ADR-007: Investment calculation methodology. 8. ADR-008: AI permission
and evidence architecture. 9. ADR-009: Account Aggregator eligibility
and provider strategy. 10. ADR-010: Security, retention, and deletion
policy.

## 20. Risks and dependencies

  -----------------------------------------------------------------------
  Risk                    Impact                  Mitigation
  ----------------------- ----------------------- -----------------------
  Microservice complexity Delivery delays and     Standard templates,
                          failures                staged deployment,
                                                  observability

  Statement format        Import failures         Versioned parsers,
  variation                                       validation, review

  Missing investment      Incorrect returns       Completeness indicators
  history                                         and limitations

  Market data             Incomplete analytics    Approved providers and
  availability                                    data quality monitoring

  AA eligibility          Delayed integration     Confirm FIU eligibility
                                                  and partner model early

  AI hallucinations       Misleading insights     Deterministic
                                                  calculations, evidence,
                                                  permission checks

  Cross-tenant leakage    Critical privacy breach Automated isolation
                                                  tests and access
                                                  controls
  -----------------------------------------------------------------------

## 21. Reference sources and regulatory gate

Account Aggregator integration must be checked against current Indian
regulatory directions and provider specifications. Do not assume direct
FIU eligibility for an ordinary SaaS entity; obtain legal and partner
confirmation.

Reference starting points: - RBI, NBFC-AA Directions 2025:
https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12936 -
Department of Financial Services, Account Aggregator Framework:
https://financialservices.gov.in/account-aggregator-framework - RBI
regulatory information: https://www.rbi.org.in/

These references are starting points for compliance review, not a
substitute for legal advice or partner confirmation.

## 22. Project governance --- mandatory sync rule

This document is the FinSight project baseline. Every future development
task must follow this workflow:

### Before starting any task

1.  Read this document and the relevant detailed contracts.
2.  Identify the affected product capability, domain, service, database,
    API, event, and milestone.
3.  Check the task against approved scope and product principles.
4.  Identify dependencies and cross-service impact.
5.  State any ambiguity, conflict, or missing decision before
    implementation.
6.  Do not invent new product requirements or silently expand scope.

### During implementation

1.  Follow the agreed service ownership and API/event contracts.
2.  Preserve financial semantics and source provenance.
3.  Enforce workspace isolation and AI permissions.
4.  Add unit, integration, contract, security, and relevant end-to-end
    tests.
5.  Update OpenAPI, event schemas, database documentation, and ADRs when
    contracts change.
6.  Keep the implementation aligned with the current milestone.

### Before declaring work complete

1.  Report files and services changed.
2.  Report migrations and API/event changes.
3.  Report tests executed and their actual results.
4.  Report build and deployment status.
5.  Report known gaps and risks.
6.  Update this blueprint and related documentation if an approved
    decision or implementation contract changed.
7.  Never claim a test, build, deployment, or integration succeeded
    unless it was actually executed and verified.

### Handling conflicts or proposed changes

-   Stop before implementing a conflicting change.
-   Explain the existing baseline and proposed deviation.
-   Explain product, data, security, API, and migration impact.
-   Ask for an explicit decision when the change affects approved
    direction.
-   After approval, update this document and relevant ADR/contracts
    first.
-   Keep a decision history with date, decision, rationale, and affected
    sections.

### Mandatory instruction for future ChatGPT / developer sessions

**Always read and synchronise with
`FinSight_Product_Architecture_Blueprint.md` before starting FinSight
work. Treat it as the source of truth. Do not divert product direction,
scope, architecture, domain boundaries, financial semantics, API
contracts, or delivery priorities without explicit approval.**


## 24. Stage 0 architecture and delivery approvals

**Stage:** Stage 0 review completed; implementation readiness is conditional
on the validation gates below. This section records approved directions,
not proof that implementation or compatibility testing has occurred.

### 24.1 Approved work packages

-   WP-05 database architecture: separate service-owned databases and
    credentials, initially hosted on a shared managed PostgreSQL cluster;
    no cross-service SQL or foreign keys; UUID identifiers; UTC timestamps;
    ISO currency codes; NUMERIC/DECIMAL for financial values; versioned,
    provenance-aware and auditable records; Flyway and expand/contract
    migration practices proposed.
-   WP-06 infrastructure: managed Docker deployment without Kubernetes
    initially; managed PostgreSQL; RabbitMQ 4.x as the initial broker
    candidate; private S3-compatible object storage; Docker Compose for
    local infrastructure; OpenTelemetry-based observability; automated
    CI/CD with staging and production approval gates. Cloud provider,
    object-storage provider, and RPO/RTO remain open.
-   WP-07 engineering standards: Java service package boundaries,
    constructor injection, SOLID principles, Maven parent conventions and
    independently buildable services; Angular feature-oriented structure,
    typed APIs and centralised authentication/error handling; versioned
    REST/OpenAPI and event contracts; automated unit, integration,
    contract, security and end-to-end testing; Git/PR and documentation
    standards.
-   WP-08 delivery plan: ten milestones grouped into Foundation (M1-M3),
    Financial Intelligence (M4-M8), Connected Finance (M9), and Production
    Expansion (M10), with design, contract, implementation, integration,
    and acceptance gates.

### 24.2 Approved identity and workspace provisioning decisions

-   Email verification is mandatory before login.
-   Registration creates a PENDING_VERIFICATION user. Verification moves
    the user to PENDING_SETUP but does not emit the Workspace provisioning
    event. After post-verification setup submission, Identity persists the
    selected country, preferred base currency and workspace display name and
    emits `UserEmailVerified.v1` through its outbox atomically.
-   Workspace consumes `UserEmailVerified.v1` idempotently, provisions a Personal
    workspace and OWNER membership using the event's submitted setup values in
    one local transaction, and writes `WorkspaceCreated.v1` plus
    `PersonalWorkspaceProvisioned.v1` to its outbox.
-   `PersonalWorkspaceProvisioned.v1` is the authoritative completion acknowledgement
    consumed by Identity. Identity activates the user only after committing
    that acknowledgement; login and token issuance remain unavailable before
    both verification and provisioning complete.
-   `UserRegistered.v1` retains registration semantics and is not the
    Workspace provisioning trigger.
-   Identity and Workspace use transactional outbox/inbox records, unique
    event IDs, idempotent consumers, retries, dead-letter handling and safe
    redrive. No cross-service database access or foreign keys are permitted.
-   Event payloads must not contain passwords, verification tokens, JWTs,
    refresh tokens, email addresses, or financial data.
-   WP-04 event payload schemas, lifecycle and detailed database contracts are documented in
    `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`,
    `docs/architecture/WP-04-DATABASE-CONTRACTS.md`, and
    `contracts/events/identity-workspace-provisioning/`. Broker topology and retry limits are approved. Exact continuation-token TTL,
    DLQ/outbox retention, alert thresholds, supported country/currency sets,
    and operational resource sizing remain open implementation configuration.
-   Approved authentication direction: short-lived JWT access token
    (10-minute proposal), rotating opaque refresh token (7-day idle and
    30-day absolute proposals), asymmetric signing with `kid`, hashed
    server-side refresh tokens, reuse detection, HttpOnly/Secure/SameSite
    cookies, CSRF protection for cookie-authenticated state changes, and
    access token held in Angular memory rather than local storage. Exact
    durations and operational settings remain subject to security review.

### 24.3 Approved investment calculation direction (ADR-007)

-   XIRR is the primary money-weighted return measure; absolute return is
    complementary.
-   Contributions, withdrawals, distributions, dividends, reinvestments,
    switches, fees, taxes, and corporate actions must be treated
    consistently without double counting.
-   Realised and unrealised gains remain separate.
-   Allocation, concentration, fund overlap, dividend and benchmark
    analytics are required for supported data.
-   Each calculation retains its method/version, input-data version,
    valuation date, relevant market-data provenance, currency/conversion
    information, and data-completeness status.
-   Detailed formulas, cost-basis conventions, rounding rules, and
    independent test fixtures are implementation prerequisites.

### 24.4 Approved security and data lifecycle direction (ADR-010)

-   Encrypt data in transit and at rest; protect credentials and signing
    keys; use private object storage and scoped, short-lived document URLs.
-   Enforce workspace membership and resource ownership server-side for
    every protected operation.
-   Enforce AI permissions for every request and protect evidence
    references.
-   Audit security events, permission changes, and financial corrections.
-   Do not log passwords, tokens, or raw financial statements.
-   Provide authenticated workspace-scoped export and controlled deletion
    with propagation to eligible derived analytics and AI evidence.
-   Use encrypted backups and verify restoration.
-   Retention periods, deletion grace periods, legal-hold rules, and backup
    expiry remain open pending legal and operational review.

### 24.5 Technology version candidates (not yet locked)

A conservative, supported candidate matrix is under executable validation. Prefer mature supported patch releases, official compatibility matrices, exact dependency pins and controlled upgrades rather than mechanically downgrading every component. Candidate versions: Java 25 LTS; Spring Boot 4.1.3; Spring Cloud 2025.1.2 / Gateway 5.0.2; Maven 3.10.2 with Maven Wrapper; Angular 22.2.7; Node 24.15.0; TypeScript 6.0.3; PostgreSQL 17.12; RabbitMQ 4.4.x; Spring AMQP 4.1.3 using classic AMQP 0.9.1; Flyway; JUnit 5; Spring Boot Test; Testcontainers; and Playwright 1.57.0. Java 25, Node 24 and RabbitMQ 4.4 are intentionally retained; PostgreSQL 17 and the previous compatible Spring Boot / Cloud train are selected for maturity. Angular remains on supported major 22 but uses stable 22.2 patch line. These are candidates, not locked production versions.

### 24.5.1 WP-03 maturity comparison and compatibility assessment (4 December 2026)

The official-source review and version rationale are recorded in `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md`.

- Spring Boot 4.1.3 and Spring Cloud 2025.1.2 / Gateway 5.0.2 are an officially compatible release-train combination.
- Angular 22 supports Node 24.15+, TypeScript 6.0.x and RxJS 7.x. The package set is pinned to 22.2.7 with TypeScript 6.0.3 (published stable patch); the previous 22.3.2 pin failed because that package version was not published.
- PostgreSQL 17.12 is a supported mature release; PostgreSQL 18 remains supported, so this is a maturity preference, not a technical requirement.
- RabbitMQ 4.4 is retained because its published support horizon is longer than RabbitMQ 4.3.
- Spring Boot 4.1 uses `spring-boot-starter-amqp` for classic RabbitMQ AMQP 0.9.1. Boot 4.2 renamed/split these starters; do not mix starter names across Boot generations.
- The initial CI run exposed missing Flyway auto-configuration and an unpublished Angular package version; both were corrected. CI run 47300369620 passed all four jobs: backend integration; Angular install/build and Playwright; Testcontainers 2.0.5 PostgreSQL start/query; and OpenTelemetry 1.68.0 OTLP/HTTP protobuf export. The generated `package-lock.json` is committed. The workflow is now read-only and uses `npm ci` directly from the committed lockfile; verify that simplified workflow on the latest branch head before locking the baseline.
- A green compatibility spike remains mandatory. `package-lock.json` is committed and was exercised by `npm ci` in CI run 47300369620. The final workflow now runs `npm ci` directly from the committed lockfile with read-only permissions; final rerun pending. Testcontainers 2.x, OpenTelemetry export, security, resilience, load and production deployment remain outside this proof.

### 24.6 Mandatory pre-implementation validation gates

1.  Execute a compatibility spike for the complete selected Java,
    Spring Boot, Maven, Angular, Node, TypeScript, PostgreSQL, RabbitMQ,
    gateway, migration, and test-tool matrix. Record exact patch versions
    and reproducible build evidence.
2.  Implement and validate the approved WP-04 Identity–Workspace contract:
    `UserEmailVerified.v1`, `WorkspaceCreated.v1`, and
    `PersonalWorkspaceProvisioned.v1`, including outbox/inbox, retry,
    idempotency, dead-letter handling, and recovery. The documentation and
    payload schemas are now approved; operational broker/API details remain open.
3.  Finalise service OpenAPI contracts, trusted actor/workspace context,
    error schemas, idempotency rules, and service-to-service security.
4.  Finalise service-owned database schemas, types, indexes, constraints,
    uniqueness, migration ownership, retention, encryption, and justified
    partitioning before migrations are written.
5.  Finalise investment formula specifications and independently
    validated fixtures for XIRR, cost basis, dividends, fees, taxes,
    switches, corporate actions, incomplete history, and terminal values.
6.  Finalise privacy, retention, deletion, legal-hold, export, backup,
    RPO/RTO, cloud-provider, and object-storage decisions before
    production deployment.
7.  Validate the Account Aggregator legal eligibility and partner model
    before any production AA integration.

### 24.7 Repository creation baseline

The approved repository direction is a new monorepo with Angular frontend,
independently buildable Java/Spring Boot services, shared API/event/schema
contracts, infrastructure, documentation, and scripts. Maven is the
backend build system. Each service owns its business logic, database
credentials, and migrations. The repository must not introduce shared
business-domain libraries that undermine service ownership.

No repository, Git history, application code, cloud resources, or
production integration is implied by this blueprint update.

## 23. Decision history

  -----------------------------------------------------------------------
  Date                                Decision
  ----------------------------------- -----------------------------------
  2026-12-04                          Confirmed multi-user SaaS, manual
                                      upload + Account Aggregator,
                                      microservices, and advanced
                                      investment analytics

  2026-12-04                          Reconciled complete financial
                                      intelligence vision with phased
                                      financial-category delivery

  2026-12-04                          Established this blueprint as the
                                      project governance baseline

  2026-12-04                          Approved WP-05 through WP-08
                                      architecture, engineering, and
                                      delivery directions

  2026-12-04                          Approved mandatory email verification
                                      and UserEmailVerified.v1 workspace
                                      provisioning trigger

  2026-12-04                          Approved ADR-007 investment
                                      calculation direction and ADR-010
                                      security/data lifecycle direction

  2026-12-04                          Completed Stage 0 review; recorded
                                      compatibility and contract gates
                                      as prerequisites to implementation

  2026-12-04                          Approved WP-04 event-driven
                                      provisioning completion using
                                      PersonalWorkspaceProvisioned.v1;
                                      contract and payload schemas documented
  -----------------------------------------------------------------------

------------------------------------------------------------------------



## WP-04 implementation decisions — approved 4 December 2026

The product owner explicitly approved all six recommendations in `docs/architecture/WP-04-IMPLEMENTATION-DECISIONS.md`. These are implementation requirements for WP-04, subject to the verification gates below.

1. **Provisioning persistence:** Workspace DB owns a dedicated `personal_workspace_provisioning` table. Enforce unique external Identity user ID, provisioning ID and workspace ID. The provisioning record, Personal workspace, OWNER membership, inbox completion and both outgoing outbox events commit atomically in one Workspace DB transaction. No cross-service foreign keys.
2. **RabbitMQ:** use durable topic exchanges `identity.events` and `workspace.events`; versioned routing keys; one independent durable queue per consumer; persistent messages; publisher confirms; manual acknowledgement only after local transaction commit; quorum queues for critical workflow queues subject to resource validation; separate retry queues and per-consumer DLQs; audited redrive preserves event ID and correlation ID. Account/Analytics consumers must not block Identity activation.
3. **Retries and quarantine:** five delayed retries at approximately 5 seconds, 30 seconds, 2 minutes, 10 minutes and 30 minutes, then DLQ, for transient infrastructure failures only. Invalid schema, unsupported version, untrusted producer, unknown user and conflicting provisioning identity are quarantined immediately. DLQ/outbox retention and alert thresholds remain explicit deployment configuration and production acceptance items.
4. **Setup status:** expose `GET /api/v1/auth/setup-status`, protected by a high-entropy short-lived opaque continuation token issued after successful verification; store only its hash and bind it to the user/provisioning workflow. It is not an access/refresh token and grants no workspace/financial access. Never look up by email. Return only `PENDING_SETUP` or `READY` with conservative retry guidance; generic invalid/expired response, rate limiting, no-store and no secret logging. Poll at 2s, then 5s, then 10s; stop after 2 minutes. Exact token TTL is set in the detailed security/API contract and tested before implementation.
5. **Workspace defaults:** collect country and preferred base currency in post-verification setup before provisioning. Visible editable defaults: country `IN`, base currency `INR`; workspace display name `Personal`, editable later. Validate country/currency ISO codes. Persist on Workspace; never overwrite actual account currency from workspace base currency. Never infer from IP.
6. **Event contract validation:** define a versioned shared JSON Schema envelope at `contracts/events/common/event-envelope.v1.schema.json` with `eventId`, `eventType`, `eventVersion`, `occurredAt`, `producer`, `correlationId`, `aggregateId`, and `payload`. Keep event payload schemas separate under `contracts/events/identity-workspace-provisioning/`. Validate both envelope and payload at producer/consumer boundaries with UUID and date-time format assertions enabled. Validate envelope and payload at producer and consumer boundaries; enable UUID and RFC 3339 date-time format assertions. Additive compatible payload changes remain within a version; breaking changes require a new event version. Broker headers/routing metadata stay outside domain payload.

**Approved implementation sequence:** freeze envelope and compatibility rules; finalise Identity/Workspace OpenAPI contracts; finalise service-owned logical schemas and Flyway migrations; implement service-local inbox/outbox and dispatchers; implement Identity verification producer and Workspace provisioning consumer; implement Workspace completion producer and Identity activation consumer; add RabbitMQ topology/retries/DLQ/redrive/metrics; execute contract, integration, failure-injection, security and end-to-end tests.

**Not waived by this approval:** detailed OpenAPI and SQL migration review; exact continuation-token TTL; DLQ/outbox retention and alert thresholds; RabbitMQ quorum queue resource validation; Draft 2020-12 schema validator and format-assertion tests; operational, security and production-readiness acceptance. No production implementation is claimed by this documentation approval.

**End of blueprint.**

### 24.2.1 Post-verification setup sequencing clarification (4 December 2026)

The product owner approved the following refinement to Decision 4 and the WP-04 lifecycle:

- Successful email verification moves Identity to `PENDING_SETUP` but does not publish `UserEmailVerified.v1`.
- The user completes a post-verification setup form with editable defaults: country `IN`, preferred base currency `INR`, and workspace display name `Personal`.
- Identity validates and persists these values and the provisioning workflow, then writes `UserEmailVerified.v1` to its outbox atomically.
- The `UserEmailVerified.v1` payload contains `countryCode`, `baseCurrency`, and `workspaceDisplayName` alongside the existing user, verification and provisioning identifiers. The OpenAPI 3.1 setup/status proposal is `contracts/openapi/identity-wp04-setup.yaml`; exact continuation-token TTL and delivery mechanism remain open.
- Workspace uses the event values to create the Personal workspace and OWNER membership. Workspace base currency never overwrites an account's actual currency.

This changes the sequencing of the already-approved post-verification setup step; it does not change service ownership, the provisioning trigger event name, or the completion acknowledgement.


### 24.2.2 WP-04 database contracts (4 December 2026)

Detailed Identity and Workspace logical database contracts, uniqueness constraints, local foreign keys, indexes, transaction boundaries and migration specifications are documented in `docs/architecture/WP-04-DATABASE-CONTRACTS.md`. This is a design contract only. Executable Flyway migrations must wait until actual service modules and current schema baselines are inspected; no database implementation is implied.
