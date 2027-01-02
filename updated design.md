# HarvestIQ – Apple Sales Realisation Analytics

## Design Document

| Document Detail | Information |
|---|---|
| Project | HarvestIQ – Apple Sales Realisation Analytics |
| Client | Kotgarh Hills Apple Growers Society |
| Project Reference | LV/DEL/BRD/2026-158 |
| BRD Version | 1.0 |
| Prepared for | LogicVeda |
| Document Version | 0.3 |
| Date | 18 December 2026 |
| Status | Revised Draft – Submitted for Review |

## 1. Purpose

HarvestIQ is an analytics solution designed to analyse apple sales realisation for Kotgarh Hills Apple Growers Society.

The solution will process the society's annual transaction records and public market data to provide insights into sales prices, net realisation, market comparisons, margins and agent payment delays.

Market comparisons will use the society's **net realised price per kg after agent commission, freight and other actual grower-paid deductions**, rather than gross selling price. Each comparison must be traceable to its source transaction and public benchmark.

The system will provide validated data tables, a dashboard, a findings report and a data-quality report.

## 2. Project Scope

The project covers:

- Twelve monthly society register files from December 2025 to November 2026.
- Daily public apple market prices and arrivals from Agmarknet.
- Public market benchmark coverage including Chandigarh, Azadpur, Parala and Shimla (Bhattakufar), subject to data availability.
- Transaction, quantity, rate and actual grower-paid deduction analysis.
- Net realisation and public market comparisons.
- Net realisation analysis by market, variety, size and week.
- Agent payment delay analysis.
- Data validation, source-row accounting and reconciliation.
- Dashboard, findings report and data-quality report.

Forecasting prices and arrivals and orchard-level production costs are outside the scope of Release 1.0.

## 3. Data Flow

### 3.1 Input Files

- Twelve monthly society register exports covering December 2025 to November 2026.
- Agmarknet daily apple modal-price and arrivals data for the relevant public markets, including Chandigarh, Azadpur, Parala and Shimla (Bhattakufar), where available.

The original source files will be preserved without manual modification.

### 3.2 Data Cleaning and Transformation

- Preserve each original source file and record its filename and row count.
- Standardise column names, dates, transaction types, market names, varieties and size grades.
- Convert all analytical quantities into kilograms while retaining original quantities and units.
- Apply documented rate, commission, freight, labour and other actual grower-paid deduction rules.
- For freight, use the dedicated freight column whenever it contains a value. Use a freight amount recorded in remarks only when the freight column is blank.
- Do not add the freight-column value and the remarks value together for the same transaction.
- Keep missing deduction values blank (NULL); do not estimate missing charges.
- Identify missing values, invalid records, exact duplicates and test rows.
- Account for every source row as loaded, corrected or set aside with a documented reason.
- Convert public market prices from ₹/quintal to ₹/kg by dividing by 100.
- Match eligible lots to Chandigarh public modal-price data wherever the required benchmark data is available. If a Chandigarh benchmark cannot be matched, mark the lot as unmatched; do not substitute another market silently.
- Apply the specific CA Store benchmark rule in Section 7.9.
- Maintain traceability between source records, processed records and market benchmark records.

### 3.3 Output

Processed data will be stored in Parquet format and queried through DuckDB.

The output will consist of fact tables, dimension tables, audit records, market-match records and data-quality records for analysis and reporting.

## 4. Proposed Technical Architecture

| Component | Technology | Purpose |
|---|---|---|
| Programming | Python 3.11+ | Data processing |
| Data manipulation | Pandas or Polars | Data cleaning and transformation |
| Storage | Parquet | Processed data storage |
| Database | DuckDB | Analytical queries |
| Validation | Pandera or Great Expectations | Data-quality validation |
| Dashboard | Streamlit | Interactive reporting |
| Version control | Git and GitHub | Source control and collaboration |
| Automation | GitHub Actions | Automated testing |

The final validation framework and implementation choices will be confirmed by the project team.

## 5. Analytical Data Model

The data model will use fact tables for society transactions and public market data, supported by dimension tables and audit/matching tables.

### 5.1 Fact Tables

#### `fact_patti`

Stores individual society transaction or patti records.

Proposed fields:

- `patti_line_id`
- `source_file`
- `source_row_number`
- `transaction_date`
- `sale_date`
- `dispatch_date`
- `payment_date`
- `member_code`
- `agent_id`
- `market_id`
- `variety_id`
- `size_id`
- `transaction_type`
- `original_quantity`
- `original_unit`
- `quantity_kg`
- `rate`
- `rate_basis`
- `gross_value`
- `commission`
- `freight`
- `freight_source` (freight column or remarks)
- `labour`
- `other_grower_paid_deductions`
- `total_actual_deductions`
- `net_realisation`
- `net_realisation_per_kg`
- `payment_status`

Deduction fields will preserve missing values as NULL. Where source records provide separate actual deduction types, those amounts will be retained separately where practical and included in the total actual deductions without double counting.

#### `fact_market_daily_price`

Stores daily public market price and arrivals information.

Proposed fields:

- `market_price_id`
- `date`
- `market_id`
- `commodity`
- `minimum_price`
- `maximum_price`
- `modal_price_per_quintal`
- `modal_price_per_kg`
- `arrivals`
- `arrival_unit`
- `source`
- `source_record_reference`

#### `fact_lot_market_match`

Stores the public benchmark match outcome for each eligible society lot.

Proposed fields:

- `patti_line_id`
- `benchmark_market_id`
- `benchmark_date` or `benchmark_month`
- `benchmark_modal_price_per_kg`
- `match_status` (`matched` or `unmatched`)
- `unmatched_reason`
- `benchmark_source`

For ordinary lot comparisons, the benchmark market is Chandigarh. A lot without an available, valid Chandigarh benchmark for the required comparison period is recorded as unmatched. CA Store follows the separate rule in Section 7.9 and uses Azadpur's modal price for the sale month.

### 5.2 Dimension Tables

| Table | Purpose |
|---|---|
| `dim_member` | Stores generated farmer/member codes only |
| `dim_agent` | Stores standardised agent information |
| `dim_market` | Stores standardised market names and identifiers, including Chandigarh and CA Store |
| `dim_variety` | Stores standardised apple varieties |
| `dim_size` | Stores approved apple size and grade categories; EL and XL map to the same standard grade |
| `dim_calendar` | Stores dates, weeks, months, quarters and years |

### 5.3 Audit and Data-Quality Tables

#### `row_audit`

Records the processing outcome of every source row.

Proposed fields:

- `source_file`
- `source_row_number`
- `patti_line_id`
- `processing_status`
- `correction_reason`
- `exclusion_reason`
- `run_id`

Processing statuses:

- `loaded`
- `corrected`
- `set_aside`

#### `data_quality_issue`

Records validation issues identified during processing.

Proposed fields:

- `issue_id`
- `source_file`
- `source_row_number`
- `column_name`
- `issue_type`
- `issue_description`
- `severity`
- `resolution_status`
- `run_id`

### 5.4 Table Construction and Traceability

1. Each monthly source file is ingested separately, with its filename and original row number retained.
2. Source columns are mapped to the standard `fact_patti` fields. Original source values are retained where required for audit and correction traceability.
3. Standardised dimension keys are assigned for member code, agent, market, variety, size and calendar.
4. Each source row receives exactly one final processing outcome in `row_audit`: loaded, corrected or set aside.
5. Public Agmarknet records are ingested into `fact_market_daily_price`, retaining their source and market/date identifiers.
6. Eligible society lots are matched to the relevant public benchmark and the result is stored in `fact_lot_market_match`. Unmatched lots are retained with a reason rather than dropped.
7. Aggregated measures are calculated from validated fact records; summary outputs must be reconcilable to their underlying records.

## 6. Data Privacy and Security

- Farmers must be represented only by generated member codes in analytical tables, dashboards and reports.
- Farmer names and phone numbers must not appear outside the original raw client files.
- No personal data will be included in GitHub commits, logs, screenshots or reporting outputs.
- Raw client files must be stored securely with access restricted to authorised project members.
- Member codes must be used consistently across all relevant tables.
- Data processing must maintain traceability without exposing personal information.

## 7. Business Rules and Transformations

The following rules combine the BRD requirements and client-confirmed decisions. Any unresolved interpretation is recorded in the decision log in Section 11.

### 7.1 Quantity Conversion

- One box represents 24 kg unless stated otherwise.
- One crate represents 20 kg unless stated otherwise.
- All analytical quantities will be standardised to kilograms.
- Original quantities and units will be retained for traceability.

### 7.2 Rate Interpretation

- Rates below ₹300 are treated as per kg.
- Rates from ₹300 to ₹5,000 are treated as per box.
- Other rates must be listed for review.
- Accepted rates will be converted into ₹/kg for comparison.

### 7.3 Commission

- Azadpur: 6%.
- Other markets: 5%.
- A different written transaction-specific rate takes precedence over the default.
- Commission is included in the calculation of actual grower-paid deductions. Missing commission values remain NULL and are not estimated.

### 7.4 Freight

- The dedicated freight column takes priority whenever it contains a value.
- A freight amount in remarks is used only when the dedicated freight column is blank.
- If both the freight column and remarks are blank, freight remains NULL unless an explicitly documented, applicable source rule supplies an actual charge.
- Do not add a remarks amount to a populated freight-column amount.
- Where the existing BRD standard rates are applicable and no transaction-specific actual amount is recorded, the team must document the rule applied and its source before using it. No unsupported estimate may be introduced.
- Existing BRD reference rates are Azadpur: ₹120 per box; Parala and Bhattakufar: ₹40 per box.

### 7.5 Labour and Other Grower-Paid Deductions

- The existing BRD standard labour reference is ₹25 per box, subject to the source record and applicable BRD rule.
- Other actual deductions paid by the grower must be captured and included in total deductions.
- Missing deduction amounts remain NULL and are not estimated.
- Each deduction must be traceable to its source field or documented rule.
- Avoid double counting a deduction recorded in more than one place.

### 7.6 Net Realisation

Net realisation is calculated as:

`Net Realisation = Gross Value - Agent Commission - Freight - Labour - Other Actual Grower-Paid Deductions`

`Net Realisation per kg = Net Realisation / Quantity in kg`

Only actual, supported deduction amounts are included in the calculation. Missing deduction values are not silently replaced with estimates or assumed zero. If a required deduction is missing, the calculation must retain a missing/incomplete status or otherwise clearly disclose that the net figure is incomplete; it must not be presented as a fully calculated net realisation.

### 7.7 Payment Status

An agent will be considered paid only when the full net amount has been received.

Payment dates and outstanding amounts will be retained for payment-delay analysis.

### 7.8 Public Market Data and Benchmark Matching

- Public market data will be sourced from Agmarknet.
- The public market modal price will be used as the benchmark.
- Modal prices supplied in ₹/quintal will be converted to ₹/kg by dividing by 100.
- Market names, commodity names and dates will be standardised.
- For ordinary eligible lots, compare net realised price per kg with Chandigarh's public modal price per kg wherever a valid Chandigarh benchmark is available for the relevant comparison period.
- If Chandigarh public market data is unavailable or cannot be matched for a lot, mark that lot as `unmatched` and record the reason. Do not silently substitute Azadpur, Parala, Shimla or another market.
- Public modal prices are reference benchmarks, not society transaction prices or net prices.
- Missing market-day prices and arrivals will remain missing; no public market values will be estimated.

### 7.9 CA Store

- CA Store transactions will be treated as a separate market.
- CA Store lots will be compared against the Azadpur public modal price for the corresponding sale month.
- The benchmark must use the sale month, not an assumed dispatch month or transaction-entry month.
- If the relevant Azadpur monthly modal benchmark is unavailable, mark the CA Store lot as unmatched and document the reason.
- This is a specific exception to the ordinary Chandigarh benchmark rule.

### 7.10 Size Standardisation

- EL and XL will be treated as the same apple size grade for analysis and reporting.
- Both source labels will map to one standardised size category.
- Original source labels will be retained for traceability.

### 7.11 Transaction Type

- The client has not finalised the transaction-type classification.
- Until confirmed, pattis will be used as the working basis for sales analysis.
- This is a working assumption, not a confirmed business rule, and is recorded in the decision log.

## 8. Measures and Required Analysis

All society-versus-market comparisons will use **net realised price per kg**, not gross price per kg.

| Measure | Description |
|---|---|
| Gross Value | Total transaction value before deductions |
| Gross Price per kg | Gross transaction value divided by quantity in kg |
| Total Actual Deductions | Sum of supported actual grower-paid commission, freight, labour and other deductions, without double counting |
| Net Realisation | Gross value after supported actual grower-paid deductions |
| Net Realisation per kg | Net realisation divided by quantity in kg |
| Public Market Modal Price | Agmarknet modal price converted to ₹/kg for the applicable benchmark market and period |
| Net Price Difference | Society net realised price per kg minus the applicable public market modal price per kg |
| Net Price Difference % | Net price difference divided by the applicable public market modal price per kg, where the benchmark is valid and non-zero |
| Commission per kg | Commission divided by quantity in kg |
| Freight per kg | Freight divided by quantity in kg |
| Labour per kg | Labour divided by quantity in kg |
| Other Deductions per kg | Other actual grower-paid deductions divided by quantity in kg |
| Payment Delay | Time between the relevant dispatch date and receipt of the full net payment |
| Outstanding Amount | Net amount not yet fully received |
| Market Performance | Net realisation by market, variety, size and week |
| Quantity Analysis | Total quantity by market, variety, size and week |
| Benchmark Match Rate | Matched eligible lots as a proportion of eligible lots, with unmatched reasons reported |

A lot with incomplete deduction information must not be presented as having a complete net realised price. Such records will be flagged and excluded from definitive net-price comparison totals unless the missing information is resolved.

### Required BRD Analysis

- Compare society net realised price per kg with Chandigarh public market modal price per kg wherever a valid benchmark is available; otherwise report the lot as unmatched.
- Compare CA Store net realised price per kg with Azadpur modal price for the sale month.
- Analyse net realisation per kg after deductions by market, variety, size and week.
- Compare Azadpur against Parala for Royal Delicious, size M, in August, using the agreed net-realisation basis and clearly identifying the public benchmark used.
- Show agent payment delays.
- Explain the net realisation calculation for one patti line by line, showing gross value, each deduction, total deductions, net realisation and net realisation per kg.
- Present market comparisons commodity-wise, month-wise and overall for the full year, subject to benchmark availability.

All measures will use consistent units and documented calculation definitions. Missing benchmark prices and missing deduction values will not be silently estimated.

## 9. Data Validation and Quality Checks

### 9.1 Column-Level Validation

Every column in each monthly source file will have a documented validation rule.

Checks will cover:

- Column presence and expected data types.
- Missing and blank values.
- Invalid date formats.
- Invalid numerical values.
- Unexpected categories and transaction types.
- Invalid quantities, units and rates.
- Commission, freight, labour and other deduction values.
- Freight-column and remarks precedence.
- Payment dates and payment information.
- Invalid identifiers and relationships between tables.

These checks will run every time the processing pipeline runs. A failed mandatory validation check will stop the run with a clear error message. Missing values that are permitted by the agreed rules will be flagged and reported rather than automatically filled.

### 9.2 Duplicate and Test Row Checks

- Identify exact duplicate records.
- Identify test or sample rows.
- Set aside duplicate and test rows where appropriate under the agreed processing rules.
- Maintain a separate list of affected rows.
- Record source filename, source row number and reason for setting aside.

### 9.3 Row Reconciliation

Every source row must have exactly one processing outcome:

1. Loaded successfully.
2. Loaded with a documented correction.
3. Set aside with a documented reason.

The original source row count must reconcile with the total of loaded, corrected and set-aside rows.

`Original Source Rows = Loaded Rows + Corrected Rows + Set-Aside Rows`

Any unaccounted-for row or row assigned more than one final outcome will cause the processing run to fail.

### 9.4 Quantity Validation

- Standardise all analytical quantities to kilograms.
- Validate box and crate conversions.
- Preserve original quantity and unit.
- Flag missing or unrecognised units.
- Check for zero, negative or invalid quantities.

### 9.5 Business Rule Validation

- Validate rate interpretation and conversion.
- Check commission, freight, labour and other actual grower-paid deductions.
- Confirm freight-column priority and remarks fallback behaviour.
- Check that deductions are not double counted.
- Validate net realisation and net realisation per kg calculations.
- Ensure incomplete deductions are not presented as complete net realisation.
- Check payment status against the full-net-payment rule.
- Validate EL/XL mapping to the same standard grade.
- Validate CA Store's separate-market treatment and sale-month Azadpur benchmark.
- Record unresolved or conflicting values for review.

### 9.6 Public Market Data and Matching Validation

- Validate the Agmarknet source, market names, commodity names and dates.
- Check modal prices and arrivals.
- Validate price-unit conversion.
- Confirm Chandigarh is used for ordinary lot comparisons wherever a valid benchmark is available.
- Confirm lots without an available Chandigarh benchmark are marked unmatched, with a reason.
- Confirm CA Store uses Azadpur modal price for the sale month.
- Identify missing market-day records and unmatched lots.
- Preserve the original public data and benchmark source reference.

### 9.7 Measure and Output Validation

- Test measures using known transaction examples.
- Reconcile calculated totals against accepted records.
- Explain one patti's net realisation line by line.
- Validate the required Azadpur-versus-Parala comparison.
- Check that all market comparisons use net realised price per kg.
- Reconcile matched and unmatched lot counts to eligible lot counts.
- Run the pipeline twice in a clean environment and confirm that the output tables and row counts match.

A data-quality report will list identified issues, their handling and the number of affected rows.

## 10. Dashboard and Reporting

The proposed Streamlit dashboard will include:

1. **Overview:** Total quantity, gross value, actual deductions and net realisation.
2. **Market Analysis:** Net realised price per kg compared with the applicable public modal benchmark; Chandigarh matches and unmatched lots shown separately.
3. **CA Store Analysis:** CA Store net realisation compared with Azadpur modal price for the sale month.
4. **Realisation Analysis:** Net realisation by market, variety, size and week.
5. **Agent Analysis:** Agent payment delays and outstanding amounts.
6. **Size Analysis:** Quantity and realisation by size category, with EL and XL grouped together.
7. **Payment Analysis:** Payment status and outstanding amounts.
8. **Data Quality:** Validation issues, duplicate records, test rows, set-aside records, incomplete deduction records and benchmark-match outcomes.

The findings report will present the main analysis and findings, with each finding traceable to the underlying data.

The data-quality report will document validation results and how issues were handled.

## 11. Client Clarifications, Decision Log and Assumptions

### 11.1 Client Responses and Agreed Decisions

| No. | Clarification | Client Response / Agreed Decision |
|---|---|---|
| 1 | Availability and consistency of monthly patti files | All 12 monthly patti files are available in the Client Documents folder. Development will use the files as provided. |
| 2 | Missing commission, freight or labour charges | Missing charges will be recorded as blank (NULL) and documented. No missing values will be estimated. |
| 3 | Missing public market prices or arrivals | Dates with unavailable market prices or arrival data will remain missing and will be documented. No values will be estimated. |
| 4 | EL and XL size classification | EL and XL will be treated as the same apple size grade for analysis and reporting. |
| 5 | Transaction type classification | Transaction type has not yet been confirmed. Pattis will be used as the working basis for sales analysis and the assumption will be documented. |
| 6 | CA Store sales valuation | CA Store will be treated as a separate market and compared against Azadpur modal price for the corresponding sale month. |
| 7 | Annual patti coverage | The available pattis cover the full year for both Azadpur and Parala. The analysis will use the available records. |
| 8 | Agmarknet price selection | Modal price will be used for public market price comparisons. |
| 9 | Market comparison breakdown | Market comparisons will be presented commodity-wise, month-wise and overall for the full year. |
| 10 | Market comparison price basis | Comparisons must use net realised price after agent commission, freight and other actual grower-paid deductions. |
| 11 | Freight source precedence | The freight column takes priority. Remarks are used only when the freight column is blank. |
| 12 | Public market benchmark | Compare with Chandigarh public market data wherever available; otherwise mark the lot unmatched. |
| 13 | CA Store benchmark exception | CA Store remains a separate market and uses Azadpur modal price for the sale month. |

### 11.2 Decision Log

The decision log records the interpretation applied where the requirement is unclear or where a working assumption is needed. It must be maintained as the project progresses.

| ID | Topic | Decision / Working Assumption | Basis / Risk | Status |
|---|---|---|---|---|
| D01 | Transaction type | Use pattis as the working basis for sales analysis until the client confirms the final transaction-type classification. | Client has not finalised the classification; some records may require reclassification later. | Open – confirmation pending |
| D02 | Missing deduction values | Preserve missing commission, freight, labour or other deduction values as NULL; do not estimate them. Do not present an incomplete net figure as complete. | Client instruction; missing charges could otherwise distort net realisation. | Agreed |
| D03 | Freight source | Use the freight column when populated; consult remarks only when the freight column is blank. Do not add both values. | Client instruction; conflicting source entries could otherwise double count freight. | Agreed |
| D04 | Standard freight rates | Existing BRD reference rates are Azadpur ₹120/box and Parala/Bhattakufar ₹40/box. Apply only where the BRD rule is confirmed as applicable and document the basis; do not use them to invent a missing actual charge. | Need to distinguish an authorised business rule from an estimate of an actual charge. | Requires implementation traceability |
| D05 | Other actual deductions | Include other supported grower-paid deductions in total deductions, retaining their source and type where available. | Client requires comparison after other actual grower-paid deductions; source fields may vary. | Agreed principle; map fields during profiling |
| D06 | Ordinary market benchmark | Use Chandigarh public modal price wherever a valid benchmark can be matched; otherwise mark the lot unmatched. Do not silently substitute another market. | Client instruction; Chandigarh data may be incomplete for some dates or commodities. | Agreed |
| D07 | CA Store benchmark | Treat CA Store separately and use Azadpur modal price for the corresponding sale month. | Client instruction; this is an explicit exception to the ordinary Chandigarh benchmark rule. | Agreed |
| D08 | EL/XL grade | Map EL and XL to the same standard grade while retaining original source labels. | Client instruction; original labels are needed for traceability. | Agreed |
| D09 | Missing public data | Keep unavailable prices and arrivals missing; do not estimate or interpolate them. | Client clarification; avoids unsupported benchmark values. | Agreed |
| D10 | Public price basis | Use Agmarknet modal price and convert ₹/quintal to ₹/kg. | Client clarification and unit conversion rule. | Agreed |
| D11 | Sale period for CA Store | Use the sale month to select the Azadpur modal benchmark. | Client instruction; do not substitute dispatch or entry month without evidence. | Agreed |

### 11.3 Risks and Mitigations

| Risk | Potential Impact | Mitigation |
|---|---|---|
| Chandigarh public market data is unavailable for a lot's comparison period | Some lots cannot be benchmarked. | Mark the lot unmatched, record the reason and report match coverage. Do not substitute another market silently. |
| Missing actual deduction values | Net realisation may be incomplete or not calculable. | Retain NULL, flag the record and exclude incomplete figures from definitive net-price comparisons unless resolved. |
| Freight appears in both the freight column and remarks | Freight may be double counted or conflicting values may exist. | Freight column takes priority; use remarks only when the column is blank; log conflicting values for review. |
| Other grower-paid deductions are recorded inconsistently | Net realisation may omit or double count deductions. | Profile source columns, map each deduction once and retain source traceability. |
| Transaction types remain unconfirmed | Some patti records may be incorrectly classified as sales. | Keep the patti-based classification as a documented working assumption and seek client confirmation. |
| CA Store sale month is unclear or Azadpur monthly data is missing | CA Store benchmark may be unavailable or incorrectly selected. | Use the sale month from the source; if it cannot be established or the benchmark is missing, mark unmatched and record the reason. |
| Source files change format or contain unrecognised values | Ingestion or calculations may fail. | Run column-level checks on every file and stop on mandatory schema failures. |
| Personal information is exposed in outputs or version control | Privacy and confidentiality risk. | Use generated member codes and exclude personal information from commits, logs and reports. |

### 11.4 Outstanding Clarifications

The following item remains unresolved:

- **Transaction type classification:** The client has not finalised which transaction types should be treated as actual sales. Until confirmation, pattis remain the working basis for sales analysis, and the assumption must be visible in the decision log and reporting.

Any additional ambiguity discovered during source profiling must be added to the decision log with its impact, treatment and status. The team must not silently resolve material business-rule ambiguity.

## 12. Delivery Controls and Approval Gate

### 12.1 First Data Slice

The initial development work is limited to:

- Loading the twelve monthly source files.
- Recording source file and row counts.
- Reconciling the loaded records against the original files.
- Joining one month of public market price data as the first integration slice.
- Demonstrating source-row traceability and documenting any issues found.

### 12.2 Approval Requirement

The revised design document must be reviewed and receive written client approval or written permission to proceed before development progresses beyond the first data slice.

Until written approval is received, the following work will remain paused:

- Full data-cleaning implementation.
- Production analytical table development.
- Complete public market data integration.
- Final measure calculations.
- Dashboard development.
- Final reporting.

Any changes requested by the client will be documented in the decision log and reflected in the design document. The team must not treat submission of the revised document or a pull request as client approval.

## 13. Client Approval Record

| Approval Detail | Status |
|---|---|
| Revised document version | 0.3 |
| Revised document shared for team / PR review | Pending |
| Pull request link | To be recorded after PR creation |
| Revised document submitted to client | Pending |
| Submission date | To be recorded after sending |
| Client reviewer | Nisha Thakur |
| Client approval | Pending |
| Approval date | Pending |
| Approved document version | Pending |
| Build gate lifted | Pending written approval |

## 14. Team Responsibilities

The Project work is divided among team members, with one named owned for each main area.

| Area | Owner | Responsibilities |
|---|---|---|
| Loading | Polimera Lahari | Handle Data loading and integration. |
| Validation | Paturi Sai Spandana | Validate data accuracy and quality. |
| Market Data | Muhammed Sajjad C K | Manage market data collection and updates. |
| Dashboard | Jose Mathew | Develop and Maintain the dashboard. |

---

**Document Status:** Revised Draft – Submitted for Review  
**Project:** HarvestIQ – Apple Sales Realisation Analytics  
**Document Version:** 0.3
