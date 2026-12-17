# HarvestIQ – Apple Sales Realisation Analytics

## Design Document

| Document Detail | Information |
|---|---|
| Project | HarvestIQ – Apple Sales Realisation Analytics |
| Client | Kotgarh Hills Apple Growers Society |
| Project Reference | LV/DEL/BRD/2026-158 |
| BRD Version | 1.0 |
| Prepared for | LogicVeda |
| Document Version | 0.2 |
| Date | 15 December 2026 |
| Status | Draft for Client Approval |

## 1. Purpose

HarvestIQ is an analytics solution designed to analyse apple sales realisation for Kotgarh Hills Apple Growers Society.

The solution will process the society's annual transaction records and public market data to provide insights into sales prices, net realisation, market comparisons, margins and agent payment delays.

The system will provide clean, validated data tables, a dashboard, a findings report and a data-quality report.

## 2. Project Scope

The project covers:

- Twelve monthly society register files from December 2025 to November 2026.
- Daily public apple market prices and arrivals from Agmarknet.
- Markets: Azadpur, Parala and Shimla (Bhattakufar).
- Transaction, quantity, rate and deduction analysis.
- Market price comparisons.
- Net realisation analysis by market, variety, size and week.
- Agent payment delay analysis.
- Data validation and reconciliation.
- Dashboard and findings report.

Forecasting prices and arrivals and orchard-level production costs are outside the scope of Release 1.0.

## 3. Data Flow

### 3.1 Input Files

- Twelve monthly society register exports covering December 2025 to November 2026.
- Agmarknet daily apple modal-price and arrivals data for Azadpur, Parala and Shimla (Bhattakufar).

### 3.2 Data Cleaning and Transformation

- Preserve the original source files without manual modification.
- Standardise column names, dates, transaction types, market names, varieties and size grades.
- Convert all analytical quantities into kilograms.
- Apply the agreed rate, commission, freight and labour rules.
- Identify missing values, invalid records, exact duplicates and test rows.
- Record every source row as loaded, corrected or set aside with a reason.
- Convert public market prices from ₹/quintal to ₹/kg.
- Maintain traceability between source records and processed data.

### 3.3 Output

Processed data will be stored in Parquet format and queried through DuckDB.

The output will consist of fact tables, dimension tables, audit records and data-quality records for analysis and reporting.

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

The data model will use fact tables for transactions and public market data, supported by dimension tables.

### 5.1 Fact Tables

#### `fact_patti`

Stores individual society transaction or patti records.

Proposed fields:

- `patti_line_id`
- `source_file`
- `source_row_number`
- `transaction_date`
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
- `labour`
- `net_realisation`
- `payment_status`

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

### 5.2 Dimension Tables

| Table | Purpose |
|---|---|
| `dim_member` | Stores generated farmer/member codes only |
| `dim_agent` | Stores standardised agent information |
| `dim_market` | Stores market names and market identifiers |
| `dim_variety` | Stores standardised apple varieties |
| `dim_size` | Stores approved apple size and grade categories |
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

## 6. Data Privacy and Security

- Farmers must be represented only by generated member codes in analytical tables, dashboards and reports.
- Farmer names and phone numbers must not appear outside the original raw client files.
- No personal data will be included in GitHub commits, logs, screenshots or reporting outputs.
- Raw client files must be stored securely with access restricted to authorised project members.
- Member codes must be used consistently across all relevant tables.
- Data processing must maintain traceability without exposing personal information.

## 7. Business Rules and Transformations

The following rules are based on the BRD.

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

### 7.4 Freight

- Azadpur: ₹120 per box.
- Parala and Bhattakufar: ₹40 per box.
- A different written freight amount takes precedence over the default.
- Freight values appearing only in remarks require clarification where precedence is unclear.

### 7.5 Labour

- Standard labour deduction: ₹25 per box.

### 7.6 Net Realisation

Net realisation will be calculated as:

`Net Realisation = Gross Value - Commission - Freight - Labour`

All deductions will be recorded and traceable to the relevant transaction.

### 7.7 Payment Status

An agent will be considered paid only when the full net amount has been received.

Payment dates and outstanding amounts will be retained for payment-delay analysis.

### 7.8 CA Store

CA store transactions will be treated as a separate market. Their valuation method requires client confirmation.

### 7.9 Public Market Data

- Public market data will be sourced from Agmarknet.
- Modal prices supplied in ₹/quintal will be converted to ₹/kg by dividing by 100.
- Market names and dates will be standardised.
- Missing market-day prices will be reported separately.
- Public modal prices will not be treated as actual society transaction prices.

## 8. Measures and Required Analysis

The following measures and analysis will be included in Release 1.0.

| Measure | Description |
|---|---|
| Gross Value | Total transaction value before deductions |
| Gross Price per kg | Gross transaction value divided by quantity in kg |
| Market Modal Price | Public market modal price for the same market and date |
| Price Difference | Difference between the society's gross price per kg and the public market modal price on the same day |
| Net Realisation | Gross value after commission, freight and labour deductions |
| Net Realisation per kg | Net realisation divided by quantity in kg |
| Margin | Difference between the relevant society price and market benchmark, using a clearly documented calculation basis |
| Commission per kg | Commission divided by quantity in kg |
| Freight per kg | Freight divided by quantity in kg |
| Labour per kg | Labour divided by quantity in kg |
| Payment Delay | Time between the relevant dispatch date and receipt of the full net payment |
| Outstanding Amount | Net amount not yet fully received |
| Market Performance | Net realisation by market, variety, size and week |
| Quantity Analysis | Total quantity by market, variety, size and week |

### Required BRD Analysis

- Compare each market's gross price with the public mandi modal price on the same day.
- Analyse net realisation per kg after deductions by market, variety, size and week.
- Compare Azadpur against Parala for Royal Delicious, size M, in August.
- Show agent payment delays.
- Explain the net realisation calculation for one patti line by line.

All measures will use consistent units and documented calculation definitions. Missing benchmark prices will not be silently estimated.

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
- Commission, freight and labour values.
- Payment dates and payment information.
- Invalid identifiers and relationships between tables.

These checks will run every time the processing pipeline runs. A failed mandatory validation check will stop the run with a clear error message.

### 9.2 Duplicate and Test Row Checks

- Identify exact duplicate records.
- Identify test or sample rows.
- Set aside duplicate and test rows.
- Maintain a separate list of affected rows.
- Record source filename, source row number and reason for setting aside.

### 9.3 Row Reconciliation

Every source row must have one processing outcome:

1. Loaded successfully.
2. Loaded with a documented correction.
3. Set aside with a documented reason.

The original source row count must reconcile with the total of loaded, corrected and set-aside rows.

Any unaccounted-for row will cause the processing run to fail.

### 9.4 Quantity Validation

- Standardise all analytical quantities to kilograms.
- Validate box and crate conversions.
- Preserve original quantity and unit.
- Flag missing or unrecognised units.
- Check for zero, negative or invalid quantities.

### 9.5 Business Rule Validation

- Validate rate interpretation and conversion.
- Check commission, freight and labour deductions.
- Validate net realisation calculations.
- Check payment status against the full-net-payment rule.
- Record unresolved or conflicting values for review.

### 9.6 Public Market Data Validation

- Validate market names and dates.
- Check modal prices and arrivals.
- Validate price-unit conversion.
- Identify missing market-day records.
- Preserve the original public data.

### 9.7 Measure and Output Validation

- Test measures using known transaction examples.
- Reconcile calculated totals against accepted records.
- Explain one patti's net realisation line by line.
- Validate the required Azadpur-versus-Parala comparison.
- Run the pipeline twice in a clean environment and confirm that the output tables and row counts match.

A data-quality report will list identified issues, their handling and the number of affected rows.

## 10. Dashboard and Reporting

The proposed Streamlit dashboard will include:

1. **Overview:** Total quantity, gross value and net realisation.
2. **Market Analysis:** Society gross price compared with public market modal prices.
3. **Realisation Analysis:** Net realisation by market, variety, size and week.
4. **Agent Analysis:** Agent payment delays and outstanding amounts.
5. **Size Analysis:** Quantity and realisation by size category.
6. **Payment Analysis:** Payment status and outstanding amounts.
7. **Data Quality:** Validation issues, duplicate records, test rows and set-aside records.

The findings report will present the main analysis and findings, with each finding traceable to the underlying data.

The data-quality report will document validation results and how issues were handled.

## 11. Client Clarifications and Confirmed Business Decisions 

The following clarifications were received from the client and will be used to guide the project design, data processing and analytical implementation.

### 11.1 Client Responses and Agreed Decisions

The following table summarises the client's responses to the clarification questions and the agreed decisions that will guide the project design and development.

| No. | Clarification | Client Response / Agreed Decision |
|---|---|---|
| 1 | Availability and consistency of monthly patti files | All 12 monthly patti files are available in the Client Documents folder. Development will use the files as provided. |
| 2 | Missing commission, freight or labour charges | Missing charges will be recorded as blank (NULL) and documented in the decision log. No missing values will be estimated. |
| 3 | Missing public market prices or arrivals | Dates with unavailable market prices or arrival data will remain missing and will be documented. No values will be estimated. |
| 4 | EL and XL size classification | EL and XL will be treated as the same apple size grade for analysis and reporting. |
| 5 | Transaction type classification | The transaction type has not yet been confirmed. The pattis will be used as the basis for treating records as sales. This will remain a working assumption and will be documented in the decision log until confirmed. |
| 6 | CA store sales valuation | CA store will be treated as a separate market. Its sales will be compared against the Azadpur modal price for the corresponding sale month. |
| 7 | Annual patti coverage | The available pattis cover the full year for both Azadpur and Parala. The analysis will use the available records. |
| 8 | Agmarknet price selection | The modal price will be used for public market price comparisons. |
| 9 | Market comparison breakdown | Market comparisons will be presented at three levels: commodity-wise, month-wise and overall for the full year. |

### 11.2 Implementation Notes

Based on the client's responses, the following decisions will be applied:
1. Source Data: All 12 monthly patti files will be processed using the original client-provided records.
2. Missing Charges: Missing commission, freight and labour values will remain blank. No estimated deductions will be applied.
3. Missing Market Data: Missing prices and arrivals will remain unfilled and will be documented.
4. Size Standardisation: EL and XL will be grouped under the same size category.
5. Transaction Classification: The pattis will be used as the working basis for sales analysis until the transaction classification is confirmed. This assumption will be recorded in the decision log.
6. CA Store: CA store will remain a separate market and will be benchmarked against Azadpur's modal price for the relevant sale month.
7. Market Price Benchmark: Agmarknet modal prices will be used for comparisons.
8. Comparison Levels: Market comparisons will be presented commodity-wise, month-wise and for the full year.

### 11.3 Outstanding Clarification

Pending decision
Transaction Type Classification

The client has not yet finalised which transaction types should be treated as actual sales.

Until further clarification is received:
- Use the pattis as the basis for sales analysis.
- Record the working assumption in the decision log.
- Avoid treating the transaction classification as a confirmed business rule.
- Update the design if the client provides a final classification.

### 11.4 Client Approval and Decision Tracking

All client responses and agreed decisions will be maintained in the project decision log.

Any future clarification or changes to the business rules will be documented and reflected in the design document before implementation.

## 11. Open Points Requiring Client Confirmation

The following points require clarification before the relevant business rules are finalised:

1. Which public market should be used as the benchmark for Chandigarh?
2. Where freight is written only in remarks, which value should take precedence?
3. Are EL and XL the same size category?
4. How should CA store sales be valued?
5. How should any additional transaction types or exceptions found in the source files be treated?

All client responses and agreed decisions will be recorded in the project decision log.

## 12. Delivery Controls and Approval Gate

### First Data Slice

The initial development work is limited to:

- Loading all twelve monthly source files.
- Recording source file and row counts.
- Reconciling the loaded records against the original files.
- Joining one month of public market price data.

### Approval Requirement

The design document must receive written client approval or written permission to proceed before development progresses beyond the first data slice.

Until approval is received, the following work will remain paused:

- Full data-cleaning implementation.
- Production analytical table development.
- Complete public market data integration.
- Final measure calculations.
- Dashboard development.
- Final reporting.

Any changes requested by the client will be documented and reflected in the design.

## 13. Client Approval Record

| Approval Detail | Status |
|---|---|
| Document submitted to client | Pending |
| Submission date | To be recorded after sending |
| Client reviewer | Nisha Thakur |
| Client approval | Pending |
| Approval date | Pending |
| Approved document version | Pending |
| Build gate lifted | Pending written approval |

---

**Document Status:** Draft for Client Approval  
**Project:** HarvestIQ – Apple Sales Realisation Analytics
