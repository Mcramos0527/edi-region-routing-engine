# EDIFACT Reference Guide

## What is EDIFACT?

EDIFACT (Electronic Data Interchange for Administration, Commerce and Transport) is the international standard for electronic data interchange in business-to-business communications. It is widely used in enterprise distribution, logistics, and supply chain management.

## Message Structure

An EDIFACT message consists of segments, each terminated by an apostrophe (`'`). Segments contain elements separated by `+`, and sub-elements separated by `:`.

```
UNH+1+INVOIC:D:96A:UN'        ← Message header
BGM+380+INV-001+9'             ← Beginning of message
DTM+137:20240710:102'          ← Date/time
NAD+SO+49151000::91+SELLER'    ← Name/Address: Sales Office
NAD+PG+12345::91+BUYER++++++FR' ← Name/Address: Party Going To
LIN+1++PROD-001:VP'            ← Line item
QTY+47:100'                    ← Quantity
MOA+203:45000.00:EUR'          ← Monetary amount
UNT+8+1'                      ← Message trailer
```

## NAD Segment (Name and Address)

The NAD segment is the primary segment this engine processes.

### NAD Qualifiers

| Qualifier | Meaning | Usage in This Engine |
|-----------|---------|---------------------|
| PG | Party Going To (End Customer) | **Primary** — country code extracted for routing |
| SO | Sales Office | **Secondary** — used for exception rule matching |
| BY | Buyer | Not currently processed |
| SE | Seller | Not currently processed |

### NAD+PG Structure

```
NAD+PG+<party_id>::<scheme>+<party_name>++++++<country_code>
```

The country code is the ISO 3166-1 alpha-2 code at the end of the segment, just before the terminator.

## Country Codes (ISO 3166-1 alpha-2)

This engine processes the following European country codes:

| Code | Country |
|------|---------|
| AT | Austria |
| BE | Belgium |
| CA | Canada |
| CH | Switzerland |
| CZ | Czech Republic |
| DE | Germany |
| DK | Denmark |
| ES | Spain |
| FI | Finland |
| FR | France |
| GB | United Kingdom |
| IE | Ireland |
| IT | Italy |
| LU | Luxembourg |
| NL | Netherlands |
| NO | Norway |
| PL | Poland |
| PT | Portugal |
| SE | Sweden |
