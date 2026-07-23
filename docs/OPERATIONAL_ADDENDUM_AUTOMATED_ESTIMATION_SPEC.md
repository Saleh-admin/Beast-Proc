# Operational Addendum and Automated Estimation Specification

**Date:** 23 July 2026
**Status:** implementation scope
**Canonical source:** `Copy of 100126_RFP-Operational-Addendum.xlsx`

## 1. Purpose

The first web template must reproduce the attached Operational Addendum's
business questions and section order. It improves presentation and automation
without asking vendors to understand MDLBEAST's internal resource catalogue,
shipping methods, products or rates.

The operating principle is:

> The vendor describes operational facts and requirements. MDLBEAST determines
> how to fulfil and internally cost them.

The Operational Addendum is not the vendor's Commercial cost sheet. Vendor
answers create proposed internal estimation lines, specialist decisions,
compliance reviews or clarifications. Internal rates remain confidential.

## 2. Two connected views

### 2.1 Vendor Operational Addendum

The vendor receives a guided section navigator:

`Event → Supplier → Shipping → Storage → Crew → Transport → Catering → Onsite → Plant → Insurance → HSE → Additional`

Each applicable section provides:

- the original business questions;
- typed factual inputs;
- repeatable open-text requirement lines;
- `Not applicable`;
- attachments and additional notes;
- autosave and a completion status.

### 2.2 Internal Operational Cost Estimate

After submission, authorized MDLBEAST estimators see:

- the vendor's original answer;
- automatically derived quantities;
- proposed internal cost resources;
- confidential internal rate and source;
- calculation trace and assumptions;
- confidence, clarification and approval status;
- section owner and final Procurement review.

## 3. Exact vendor form and estimation behavior

### 3.1 Event Essentials

Read-only from the PR/event:

- Event Name
- Venue
- Pre-Production Dates
- Event Live Dates
- Load Out Dates
- Festival Contact
- RFP Title, Scope or Reference
- Category Package/Department Code
- Scope Description

**Estimation:** no direct cost. These values supply dates and context to later
quantity derivations.

### 3.2 Supplier Information

Read-only from Vendor Onboarding:

- official English and Arabic names;
- known-as/trading name;
- VAT number;
- registered contacts.

The bid asks only for:

- selected Supplier Contact;
- mobile, WhatsApp and email;
- Date of Submission;
- Supplier Quote Reference Number;
- Exclusions/Items Not Included;
- Scope Description as understood by the Supplier.

**Estimation:** no automatic cost. Exclusions can trigger Procurement review.
The bid must not silently update vendor master data.

### 3.3 MDLBEAST-Provided Shipping

Question:

> Does any of this scope require shipment by MDLBEAST?

One repeatable row per cargo requirement:

- cargo description;
- container quantity and type, if known;
- approximate weight;
- packaging, dimensions and package count;
- truck quantity and type, if known;
- required delivery date onsite;
- pickup date onsite;
- origin and return location;
- permanent import;
- return required;
- hazardous/special handling;
- notes and attachment/packing list.

The vendor does not choose sea, air or ground freight when it does not know.

**Estimation:** create a Logistics task and propose applicable inbound freight,
customs, handling and return movements. Logistics confirms the method,
quantities, assumptions and rates.

### 3.4 Supplier-Provided Shipping

Question:

> Are you self-shipping goods from domestic or international destinations to
> the festival site?

Capture:

- cargo description;
- container quantity/type;
- approximate weight;
- truck quantity/type;
- delivery and pickup dates;
- origin/return location;
- permanent import;
- notes and evidence;
- Commercial treatment: `included`, `separately priced`, `excluded`, or
  `unsure`.

**Estimation:**

- `included`: no MDLBEAST operational cost;
- `separately priced`: verify the Vendor Commercial envelope;
- `excluded`: create an internal estimation task;
- `unsure`: create a clarification.

### 3.5 Storage Requirements

Question:

> Does your product require laydown or specific storage?

Capture:

- material/item being stored;
- boneyard m²;
- laydown m²;
- covered, outdoor, dry, refrigerated or controlled conditions;
- start and end dates;
- crew-welfare cabins/tents/restrooms being brought;
- security/access requirements;
- MDLBEAST support: `yes`, `no`, or `unsure`;
- notes and attachments.

**Estimation examples:**

- `area × days = m²-days`;
- `pallet count × days = pallet-days`;
- `container count × days = container-days`;
- handling as movement or equipment-hour.

For 100 m² of covered storage for 26 days, derive 2,600 m²-days and apply the
approved internal covered-storage rate.

### 3.6 Staffing and Crew

One row per job title/category:

- Job Title or Category;
- locality: Riyadh local, KSA regional or international;
- Crew Quantity;
- Onsite Start and End Dates;
- Visa Quantity;
- Flight Quantity;
- Airport Transfer Quantity;
- Single Hotel Room Quantity;
- Shared Hotel Room Quantity;
- origin, if relevant;
- Notes.

**Estimation:** propose visas, return flights, transfer movements and
room-nights. Travel confirms region/class and internal rates. Example:
six single rooms for 26 nights creates 156 room-nights.

### 3.7 Local Transport

Retain:

- Will the Supplier provide its own shuttles?
- Shuttle Vehicle Quantity/VAPP passes;
- Private Vehicle Quantity/VAPP passes;
- Onsite Start and End Dates;
- Approximate Daily Arrival and Departure Times;
- passenger/crew quantity;
- MDLBEAST support required;
- Notes.

**Estimation:** supplier-provided transport normally creates compliance/VAPP
requirements only. MDLBEAST support can propose airport transfers, shuttle
trips, vehicle-days, driver shifts or exceptional late-night transport.

### 3.8 Catering

One row per crew group:

- Will Crew require Catering?
- Crew Quantity;
- Shift Start and End Times;
- Onsite Start and End Dates;
- Estimated Lunch Meals Per Day;
- Estimated Dinner Meals Per Day;
- breakfast and late-night meals where applicable;
- dietary requirements;
- MDLBEAST catering required;
- Notes.

**Estimation:** meal quantity per service × service days. Breakfast, lunch,
dinner and late-night service remain distinct resources. Prevent double
counting where meals are already included or supplied by the vendor.

### 3.9 Onsite Operations

Retain:

- Will the Supplier provide its own operational resources?
- Cabin Requirements;
- Workspace/Desk Quantity;
- Radio Quantity;
- Radio Speaker-Mic Quantity;
- Radio Earpiece Quantity;
- Radio Battery-Charging-Bank Quantity;
- Buggy Type and Quantity;
- Bike Quantity;
- required dates;
- MDLBEAST support required;
- Notes.

**Estimation:** derive unit-days for MDLBEAST-provided equipment. Ten radios for
26 days creates 260 radio-days. Apply the confidential internal Event
Operational Pricelist.

### 3.10 Plant and Heavy Equipment

Retain and extend:

- Will the Supplier provide its own transport/equipment resources?
- operational task;
- Plant/Machine Quantity;
- Plant/Machine Description;
- required capacity, weight or reach;
- Onsite Start and End Dates;
- Crew Licensed to Operate;
- Operators Required;
- shifts;
- mobilization location;
- Notes and certifications.

The vendor may describe the task if it cannot identify the machine.

**Estimation:** Site Operations confirms equipment type, unit-days, operators,
mobilization, fuel/charging and supporting resources. Uncertain equipment
creates a specialist decision, not a zero-cost line.

### 3.11 Insurance

Retain:

- General Liability insurance and coverage amount;
- Workers' Compensation;
- Vehicle Insurance;
- other scope-specific insurance;
- policy evidence and expiry;
- Notes.

**Estimation:** normally compliance only. Insufficient coverage creates a Risk
review. It creates an internal cost only if MDLBEAST must obtain additional
coverage.

### 3.12 Health and Safety

Retain:

- supplier HSE officer name/contact;
- work at height;
- night work after 19:00;
- welding/hot work;
- pyrotechnics;
- supplier fire suppression;
- electrical works;
- crane/heavy plant use;
- supplier PPE;
- Notes and evidence.

**Estimation:** answers create compliance tasks. They create cost proposals only
when MDLBEAST must provide something, such as fire watch, lighting, access
equipment, PPE, plant/operator support or HSE personnel.

### 3.13 Additional Information

Retain:

- Are there additional requests required to complete the scope?
- Is additional information needed to answer any item accurately?

Each repeatable line captures:

- requirement;
- reason;
- quantity and dates, if known;
- MDLBEAST support: `yes`, `no`, or `unsure`;
- attachment and Notes.

Classify each line as:

- no cost effect;
- automatically mapped;
- internal estimation required;
- vendor clarification required;
- compliance review required.

## 4. Responsibility and double-counting control

Every cost-relevant requirement must resolve to:

- `MDLBEAST-provided`;
- `Vendor-provided and included`;
- `Vendor-provided and separately priced`;
- `Third-party/subcontracted`;
- `Not required`;
- `Unsure`.

Responsibility determines whether the system creates an internal estimate,
checks the Vendor Commercial envelope, starts subcontractor review or requests
clarification. One requirement must not be charged both internally and in the
vendor price without an explicit justified exception.

## 5. Internal estimation workspace

Show one card per section:

| Section | Requirements | Proposed estimate | Owner | Status |
|---|---:|---:|---|---|
| Shipping | 2 | Calculated/proposed | Logistics | Confirm |
| Storage | 1 | Calculated | Event Operations | Ready |
| Crew/Travel | 1 | Calculated/proposed | Travel | Confirm |
| Catering | 1 | Calculated | Catering | Ready |
| Onsite | 3 | Calculated | Event Operations | Ready |
| Plant | 1 | Incomplete | Site Operations | Clarification |
| Insurance | Evidence | — | Risk | Compliant |
| HSE | Answers | — | HSE | Review |

Section statuses:

- `No cost impact`;
- `Ready to estimate`;
- `Estimated`;
- `Clarification required`;
- `Missing internal rate`;
- `Not applicable`.

The estimate cannot be finalized while a cost-relevant requirement has an
unresolved clarification or missing rate.

## 6. Configuration required

### 6.1 Versioned addendum template

Configure:

- template/category/context;
- sections and sequence;
- instructions and applicability;
- published version/state;
- envelope classification;
- event and vendor-profile bindings.

Published templates are immutable. Changes create version n+1. Tender release
freezes the applicable schema snapshot.

### 6.2 Sections and questions

Each section defines:

- sequence and applicability;
- single or repeatable answer layout;
- responsible estimating team;
- vendor/reviewer visibility;
- estimation-task behavior.

Each question defines:

- prompt, help and example;
- answer type;
- required/optional;
- conditional visibility;
- validation and evidence;
- Administrative or Technical envelope;
- cost relevance and clarification behavior.

Supported types include yes/no/unsure, number, date/range, time, selection,
multi-selection, location, text, attachment and repeatable table.

### 6.3 Internal resource catalogue

Each resource defines:

- resource and spend classification;
- technical Odoo product;
- billable UoM;
- operational section;
- quantity basis;
- responsible team;
- evidence/validation;
- comparison group and active dates.

Examples include radio-day, covered-storage m²-day, meal, room-night, return
flight, freight movement and equipment-day.

### 6.4 Quantity-driver mappings

Map vendor facts to proposed resources using safe patterns:

- count;
- count × days;
- area × days;
- people × service days;
- rooms × nights;
- trips;
- weight;
- distance × trips;
- fixed package.

The commercial/internal line remains `billable quantity × internal unit rate`.
Do not permit arbitrary Python or spreadsheet formula execution.

### 6.5 Event Operational Pricelist

Configure:

- event, version and currency;
- effective dates;
- resource and UoM;
- internal rate and evidence/source;
- approval state and owner;
- confidentiality;
- approved fallback behavior.

Rates are hidden from vendors and Technical evaluators. Freeze the relevant
rate snapshot for the evaluation and retain correction history.

### 6.6 Routing and access

Default ownership:

- Shipping → Logistics;
- Storage/Onsite → Event Operations;
- Crew/Travel → Travel;
- Transport → Transport Operations;
- Catering → Catering;
- Plant → Site Operations;
- Insurance → Risk/Legal;
- HSE → HSE;
- consolidation/finalization → Procurement.

Support one authorized Procurement estimator for small events. Vendors can edit
their addendum responses only during the bid window. Estimators edit assigned
internal sections; Procurement finalizes and freezes the complete estimate.

### 6.7 Automation governance

Configure:

- automatic calculation thresholds;
- specialist confirmation requirements;
- high-value review thresholds;
- missing-rate and low-confidence behavior;
- clarification deadlines;
- finalizer/correction authority;
- freeze and audit rules.

## 7. Day-one seed

Ship:

- the exact sections and business fields above;
- the Cleaning applicability package;
- operational resources and UoMs;
- quantity-driver mappings;
- internal-team routing;
- internal rate examples/fixtures;
- the Arkaz requirement example;
- a reconciliation test producing SAR 910,465.60.

The Arkaz total is the estimated MDLBEAST operational support cost created from
Arkaz's requirements and internal rates. It is not Arkaz's price list.

## 8. Acceptance criteria

1. The web form preserves the attached addendum's content and order.
2. Event and onboarding data are not re-entered.
3. Vendors describe facts and requirements without choosing internal products,
   fulfilment methods or rates.
4. Clear answers generate proposed resources and quantities.
5. Ambiguous answers generate specialist decisions or targeted clarification.
6. Internal rates remain invisible to vendors and Technical evaluators.
7. Responsibility rules prevent double counting.
8. Compliance-only answers do not silently create cost.
9. Missing rates and unresolved cost requirements block finalization.
10. Procurement can trace every internal cost line to a vendor requirement,
    rate source and confirmed assumption.
11. Historic published addenda and submitted responses remain readable.
12. Arkaz reconciles to SAR 910,465.60 without becoming a universal rate card.

