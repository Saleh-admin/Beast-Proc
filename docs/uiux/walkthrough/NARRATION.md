# BEAST PROC — guided walkthrough: configuration → award

Open each link in your **own browser** on `beast_dev` (http://127.0.0.1:8069,
login `admin` / `admin`). Backend forms render normally in a real browser
(they only come up blank under headless automation, which is why these are a
click-path rather than a recorded video). The **portal** steps (8, 10) are also
captured in the recorded video `docs/uiux/walkthrough/video/…webm`.

---

## Configuration

**1 · Festival event** — `/web#id=4&model=beast.event&view_type=form`
The event (SoundStorm 2025). The **operational addendum is set here as the
"tender template"**, so any tender sourced for this event inherits the
cost-sheet definition automatically. *(Event Essentials — pre-production / live
/ load-out dates + emergency eligibility — is the pending redesign we scoped.)*

**2 · Operational addendum (the RFP definition)** — `/web#id=1&model=beast.operational.addendum&view_type=form`
The cost-sheet-era RFP: **qualitative questions** the vendor answers + a
**spend-classification structure** with the **expected priced line items**
(Cleaning Manager, Supervisor, Male/Female Cleaner, Consumables, Bins…).
Versioned, Tender-Admin published, immutable once published.

**3 · Category package (required documents)** — `/web#id=1&model=beast.category.package&view_type=form`
The config-first **required-documents set** for cleaning (CR, GOSI, H&S plan,
method statement, sustainability). Resolvable by context/department.

**4 · Evaluation scorecard (fixed criteria)** — `/web#id=4&model=beast.evaluation.template&view_type=form`
The policy scorecard **PP-TENDER-STD**: the **fixed** technical + commercial
criteria (C1–C5) and committee structure. Internal review scores *these* — they
don't change per tender.

## Intake → Award

**5 · Purchase request (intake)** — `/web#id=255&model=beast.proc.request&view_type=form`  *(PR/26/00255)*
A complete event-context PR: lines, **spend classification**, need date,
**department**, the four **required scope documents**, and the
**policy-suggested evaluation template**.

**6 · Sourcing case (routing)** — `/web#id=33&model=beast.sourcing.case&view_type=form`  *(SRC/2026/00033)*
The engine's **recommended route** from the value bands (this one → **TENDER**,
>2M), the **minimum-vendor threshold**, the **qualified-vendor count**, and the
transparent **recommendation basis**. Sourcing is the sole route trigger.

**7 · Tender (released)** — `/web#id=16&model=beast.tender.event&view_type=form`  *(TND/2026/00015)*
Criteria (technical 60/40 + commercial price), the operational addendum, the
submission deadline, and the **invited vendors**.

**8 · Bidding — vendor cost sheet (PORTAL)** — `/vendor/beast/tender/16/costsheet`
*(log in as `cycle_vendor` / `demo1234`)* — the bidding page: the **addendum
questions** + per spend-classification **priced lines** (Qty × Duration ×
Unit). Submitting rolls up to the **Anticipated True Cost**. *(In the video.)*

**9 · Evaluation — committee scoring** — `/web#id=10&model=beast.evaluation&view_type=form`  *(TND/2026/00016)*
Assignments, per-criterion **technical scores**, ranking. The **committee tab
no longer shows the retired survey configuration** — internal review runs off
the fixed criteria.

**10 · Evaluation — reviewer portal (PORTAL)** — `/reviewer/beast`
*(log in as `cycle_reviewer` / `demo1234`)* — the **least-exposure** external
scoring portal: the reviewer sees only their assigned criteria + bidder
identity (no commercial cost) and records per-criterion scores. *(In the video.)*

**11 · Award — purchase order** — `/web#id=11&model=purchase.order&view_type=form`  *(P00011)*
The resulting PO carries **VAT** (config-first) + payment terms + the
**withholding-tax reference** (policy §4.3.2).
