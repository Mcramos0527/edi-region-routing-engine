# Architecture Guide

## Pipeline Flow

1. **Tokenize** — Split raw EDIFACT message into segments by `'` delimiter
2. **Extract** — Parse NAD+PG (customer + country) and NAD+SO (sales office)
3. **Exception Check** — Evaluate customer exception rules in priority order
4. **Region Lookup** — Map country code to regional ERP entity
5. **Fallback** — Route unknown countries to default region, flag for review
6. **Audit** — Log the full routing decision with source data

## Exception Rules vs Standard Routing

Exception rules are evaluated **before** the standard country lookup. This is critical because some customers must be routed to a different entity than their physical location would suggest (contractual agreements, shared service centers, etc.).

## Legacy Migration

The engine replaced a configuration where all vendor EDI transactions were routed to a single catch-all region. The migration validated routing accuracy by running both systems in parallel before cutover.
