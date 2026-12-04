# FinSight --- Product, Architecture & Implementation Blueprint

**Document type:** Product requirements and engineering baseline\
**Version:** 1.1\
**Status:** Approved direction / detailed implementation contracts to be
validated\
**Product:** FinSight\
**Market strategy:** India first, expandable globally\
**Last updated:** 4 December 2026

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