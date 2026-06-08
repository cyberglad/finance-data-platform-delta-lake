# Architecture — Finance Data Platform

## Data Flow

```
Landing Zone (ADLS)
        │
        ▼
  ┌──────────────┐
  │   BRONZE     │  Raw data, schema-on-read, append-only
  │  Delta Lake  │  Partition: as_of_date
  └──────┬───────┘
         │  Cleanse, validate, standardise
         ▼
  ┌──────────────┐
  │   SILVER     │  Conformed data, SCD2 where needed
  │  Delta Lake  │  Upsert on business key
  └──────┬───────┘
         │  Aggregate, join, KPIs
         ▼
  ┌──────────────┐
  │    GOLD      │  Reporting-ready, domain-specific
  │  Delta Lake  │  Optimised for BI / regulatory feeds
  └──────────────┘
```

## Finance Domains

| Domain | Bronze tables | Silver tables | Gold tables |
|--------|--------------|---------------|-------------|
| Market Risk | market_risk_raw | market_risk | risk_aggregates |
| Credit Risk | credit_exposure_raw | credit_exposure | counterparty_summary |
| Actuarial | loss_reserve_raw | loss_reserve | reserve_by_lob |
| Regulatory | — | — | solvency_ii_feed, sst_feed |

## Key Design Decisions

1. **Delta Lake everywhere** — ACID, time travel, schema evolution
2. **Upsert pattern** — MERGE on business keys, not full rewrites
3. **Quality gates at Silver** — fail pipeline before bad data reaches Gold
4. **Z-ORDER by query pattern** — `risk_aggregates` Z-ORDERed by `desk, as_of_date`
5. **ILM via Delta VACUUM** — Bronze 90d retention, Silver/Gold indefinite
6. **Secrets in Key Vault** — never in code or job configs

## Scalability

- Spark adaptive query execution (AQE) enabled globally
- Auto-optimise write enabled on all Delta tables
- Databricks photon engine on premium clusters for Gold aggregations
- Partition pruning enforced at Silver via `as_of_date` partition column
