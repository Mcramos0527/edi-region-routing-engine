# EDI Region Routing Engine

> Parses EDIFACT messages and automatically routes transactions to the correct ERP regional entity based on country codes, with support for customer-level override rules.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)]()
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

---

## Overview

**EDI Region Routing Engine** is a Python service that processes incoming EDIFACT (EDI) messages, extracts the destination country from `NAD` segments, and routes each transaction to the correct regional ERP entity — replacing a legacy configuration that pushed all transactions into a single catch-all region.

### The Problem

An enterprise distributor was routing all EDI invoices from a major hardware vendor through a single ERP region (`5599`), regardless of the actual destination country. This caused:

- **Incorrect tax calculations** — regional VAT rules were not applied
- **Manual reclassification** — operations teams had to manually reassign hundreds of transactions weekly
- **Reporting inaccuracies** — revenue was attributed to the wrong regional entity
- **Compliance risk** — cross-border invoicing regulations were not being met

### The Solution

This engine parses the EDI `NAD+PG` (Party Going To) segment, extracts the **ISO country code**, maps it to the correct regional ERP entity, and applies customer-level exception rules when specific routing overrides are required.

```
EDI Message → Parse NAD Segment → Extract Country → Lookup Region → Apply Exceptions → Route to ERP Entity
```

**Result:** Zero manual reclassification, correct tax handling across 18 countries, full audit trail.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  EDI Message Input                        │
│            EDIFACT / UN/CEFACT Format                    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  EDI Parser                               │
│  ┌──────────┐ ┌───────────┐ ┌────────────────────┐      │
│  │ Segment  │ │ NAD+PG    │ │ NAD+SO             │      │
│  │ Tokenizer│ │ Extractor │ │ Extractor          │      │
│  └──────────┘ └───────────┘ └────────────────────┘      │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│               Region Routing Engine                      │
│  ┌──────────────┐ ┌──────────────────────────────┐      │
│  │ Country-to-  │ │ Customer Exception           │      │
│  │ Region Map   │ │ Rules Engine                 │      │
│  └──────────────┘ └──────────────────────────────┘      │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  Output / ERP Routing                     │
│         Regional entity code + audit log                 │
└─────────────────────────────────────────────────────────┘
```

---

## Key Features

- **EDIFACT Segment Parsing** — Tokenizes raw EDI messages and extracts structured data from NAD (Name and Address) segments
- **Country Code Extraction** — Parses the ISO 3166-1 alpha-2 country code from the `NAD+PG` segment tail
- **Country-to-Region Mapping** — Maps 18+ European country codes to regional ERP entity codes via externalized YAML config
- **Customer Exception Rules** — Supports routing overrides for specific customers (e.g., a Polish customer routed to the UK entity based on contractual agreements)
- **Sales Office Awareness** — Extracts `NAD+SO` (Sales Office) segment for cross-referencing with exception rules
- **Fallback Handling** — Unknown countries route to a configurable default region with alert logging
- **Full Audit Trail** — Every routing decision is logged with source message, extracted country, applied rule, and final region
- **Configurable Without Code Changes** — Country mappings and exception rules are YAML files

---

## Country-to-Region Mapping

| Country Code | Country | Region Code | ERP Entity |
|-------------|---------|-------------|------------|
| FR | France | R043 | France Entity |
| CA | Canada | R043 | France Entity |
| AT | Austria | R010 | Austria Entity |
| DE | Germany | R033 | Germany Entity |
| GB | United Kingdom | R0E5 | UK & Ireland Entity |
| IE | Ireland | R0E5 | UK & Ireland Entity |
| CZ | Czech Republic | R044 | Czech Entity |
| SE | Sweden | R022 | Sweden Entity |
| DK | Denmark | R023 | Denmark Entity |
| FI | Finland | R019 | Finland Entity |
| NO | Norway | R024 | Norway Entity |
| ES | Spain | R040 | Spain Entity |
| PT | Portugal | R041 | Portugal Entity |
| BE | Belgium | R012 | Belgium Entity |
| NL | Netherlands | R018 | Netherlands Entity |
| LU | Luxembourg | R012 | Belgium Entity |
| CH | Switzerland | R011 | Switzerland Entity |
| IT | Italy | R042 | Italy Entity |

---

## Exception Rules

Some customers require routing overrides regardless of their physical country. These are defined as exception rules:

```yaml
# Example: A Polish customer contractually assigned to the UK entity
exceptions:
  - customer_name_pattern: "ACME POLAND*"
    source_country: "PL"
    override_region: "R0E5"    # Routes to UK entity instead of Poland
    sales_office: "PARTNER_UK"
    reason: "Contractual assignment to UK entity"
```

The exception engine evaluates rules in priority order before the standard country lookup.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| CLI Framework | Click |
| Validation | Pydantic v2 |
| Configuration | YAML (PyYAML) |
| Testing | pytest |
| CI/CD | GitHub Actions |
| Containerization | Docker |

---

## Quick Start

### Installation

```bash
git clone https://github.com/Mcramos0527/edi-region-routing-engine.git
cd edi-region-routing-engine

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### Process a Single EDI Message

```bash
python -m src.main process --file sample_messages/invoice_001.edi
```

### Process a Batch of EDI Messages

```bash
python -m src.main batch --input-dir ./incoming --output-dir ./processed
```

### Run Tests

```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

### Docker

```bash
docker build -t edi-routing-engine .
docker run -v ./incoming:/app/incoming edi-routing-engine batch --input-dir /app/incoming
```

---

## EDI Message Format (EDIFACT)

The engine parses UN/EDIFACT messages. The key segments it processes:

### NAD+PG (Party Going To — End Customer)

```
NAD+PG+90230774825::91+CUSTOMER NAME HERE++++++FR'
                                                ^^
                                                └── ISO Country Code (extracted)
```

### NAD+SO (Sales Office — Selling Entity)

```
NAD+SO+49151000::91+PARTNER_LTD_UK'
                    ^^^^^^^^^^^^^^^
                    └── Sales office identifier (used for exception matching)
```

### Parsing Logic

1. Split message into segments by `'` delimiter
2. Find segments starting with `NAD+PG`
3. Split the NAD+PG segment by `+` delimiter
4. Extract the last element before the `'` terminator
5. The final characters after the last `+` contain the country code

---

## Project Structure

```
edi-region-routing-engine/
├── src/
│   ├── main.py                    # CLI entry point
│   ├── parser/
│   │   ├── edi_tokenizer.py       # Raw EDI message tokenizer
│   │   ├── nad_extractor.py       # NAD segment parser
│   │   └── message_parser.py      # High-level message parser
│   ├── router/
│   │   ├── region_router.py       # Country-to-region routing engine
│   │   ├── exception_engine.py    # Customer exception rules processor
│   │   └── fallback_handler.py    # Unknown country fallback logic
│   ├── models/
│   │   ├── edi_message.py         # Parsed EDI message model
│   │   ├── routing_result.py      # Routing decision model
│   │   └── exception_rule.py      # Exception rule model
│   ├── services/
│   │   ├── routing_service.py     # Orchestrates the full routing pipeline
│   │   └── audit_logger.py        # Audit trail service
│   ├── config/
│   │   ├── settings.py            # Application settings
│   │   └── loader.py              # YAML configuration loader
│   └── utils/
│       └── country_codes.py       # ISO 3166-1 country code utilities
├── tests/
│   ├── test_parser.py             # EDI parsing tests
│   ├── test_router.py             # Routing logic tests
│   ├── test_exceptions.py         # Exception rules tests
│   └── test_integration.py        # End-to-end integration tests
├── config/
│   ├── country_region_map.yaml    # Country-to-region mappings
│   ├── exception_rules.yaml       # Customer exception rules
│   └── settings.yaml              # Application settings
├── sample_messages/
│   ├── invoice_001.edi            # Sample: France customer
│   ├── invoice_002.edi            # Sample: Germany customer
│   ├── invoice_003.edi            # Sample: Exception rule customer
│   └── batch_mixed.edi            # Sample: Mixed countries batch
├── docs/
│   ├── architecture.md
│   └── edifact_reference.md
├── Dockerfile
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── LICENSE
```

---

## Configuration

### country_region_map.yaml

```yaml
mappings:
  FR: { region: "R043", entity: "France Entity" }
  DE: { region: "R033", entity: "Germany Entity" }
  GB: { region: "R0E5", entity: "UK & Ireland Entity" }
  # ... 18 countries total
```

### exception_rules.yaml

```yaml
exceptions:
  - customer_name_pattern: "ACME POLAND*"
    source_country: "PL"
    override_region: "R0E5"
    sales_office: "PARTNER_UK"
    priority: 1
    reason: "Contractual assignment"
```

### Adding a New Country

1. Add the country code and region to `country_region_map.yaml`
2. Restart the service
3. No code changes needed

### Adding a New Exception Rule

1. Add the rule to `exception_rules.yaml`
2. Restart the service
3. No code changes needed

---

## Business Logic Deep Dive

### Why Exceptions Exist

In enterprise distribution, some customers have contractual agreements that override standard geographic routing. For example, a manufacturing plant in Poland may be contractually managed by the UK sales entity. The exception engine handles these cases by matching customer name patterns and sales office identifiers before the standard country lookup runs.

### Fallback Strategy

When a country code is not found in the mapping:
1. Log a warning with the full EDI segment for investigation
2. Route to the configurable default region
3. Flag the transaction for manual review

### Legacy Migration

The engine was built to replace a legacy configuration where **all** transactions from a specific vendor were routed to a single catch-all region (`5599`). The migration involved:
1. Mapping all 18 active countries to their correct regional entities
2. Identifying customer-level exceptions
3. Running parallel processing to validate routing accuracy
4. Cutting over after achieving 100% match rate

---

## Roadmap

- [x] EDI segment parser (NAD+PG, NAD+SO)
- [x] Country-to-region mapping engine
- [x] Customer exception rules
- [x] Fallback handling for unknown countries
- [x] Audit logging
- [x] CLI interface
- [x] Docker containerization
- [ ] REST API endpoint for real-time routing
- [ ] Batch file watcher (auto-process incoming directory)
- [ ] Dashboard for routing statistics
- [ ] Support for additional EDI segment types (LIN, QTY, MOA)

---

## Author

**Max Ramos** — Technical Business Analyst & Automation Engineer

- Enterprise systems integration specialist with 10+ years of experience
- Background in ERP environments, EDI/EDIFACT processing, and process automation
- [LinkedIn](https://www.linkedin.com/in/max-ramos-6a1942126) · [GitHub](https://github.com/Mcramos0527)

---

## License

MIT License — see [LICENSE](LICENSE) for details.
