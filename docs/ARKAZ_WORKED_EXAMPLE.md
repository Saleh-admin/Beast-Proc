# Arkaz Worked Example — the R5 reconciliation fixture

**Source:** `SS24_Cleaning_Category_Cheat Sheet_2024_v2 (3).xlsx`, sheet
*Arkaz Saudi - Approx Ops Costs* (extracted 2026-07-24). Per ruling N1:
this is the **MDLBEAST internal operational support estimate** derived
from Arkaz's stated requirements and MDLBEAST's confidential internal
rates — it is **not Arkaz's price list** and never becomes a universal
rate card.

## The nine internal estimate lines (SAR, ex-VAT)

| Section | Resource | Qty | Days | Internal rate | Line |
|---|---|--:|--:|--:|--:|
| Catering | Lunch (Non Show Days) | 100 | 31 | 45.50 | 141,050.00 |
| Catering | Dinner (Non Show Days) | 100 | 31 | 45.50 | 141,050.00 |
| Catering | Lunch (Show Days) | 1,800 | 3 | 45.50 | 245,700.00 |
| Catering | Dinner (Show Days) | 1,800 | 3 | 45.50 | 245,700.00 |
| Onsite | Radio | 70 | 34 | 21.44 | 51,027.20 |
| Onsite | Radio - Secret Service (earpiece) | 70 | 34 | 2.68 | 6,378.40 |
| Onsite | Buggy - 2pax Utility | 4 | 34 | 210.00 | 28,560.00 |
| Onsite | Buggy - 4pax Passenger | 2 | 34 | 250.00 | 17,000.00 |
| Onsite | Buggy - 6pax Passenger | 4 | 34 | 250.00 | 34,000.00 |
| **TOTAL OPERATIONAL COSTS** | | | | | **910,465.60** |

Every line is `billable quantity × internal unit rate` with
quantity = `count × days` (radios, buggies) or
`people × service-days` (meals) — exactly the spec §6.4 safe patterns;
no formula language exists in the sheet beyond qty × days × rate.

## The internal rate card the sheet carries (Event Operational Pricelist seed)

Non-exhaustive; the full sheet's rate column feeds the confidential
pricelist fixture: Production Assistant day 700; flights RT by region
(Americas 9,379 / UK-Eur-Asia 5,628 / MENA-SthAsia 3,376 / AUS-NZ
10,505; visa-run 3,376); airport transfer 460; hotel room-night 850;
rental car day 51.42; meals 45.50 (breakfast/lunch/dinner/overnight);
perimeter kit 75; buy-out 281.25; radio-day 21.44; radio earpiece-day
2.68; buggy-day 210 (2pax utility) / 230 (flatbed) / 250 (4-8pax);
gator 262; scooter 10; telehandler-day 650; forklifts 135-815;
boom lifts 516-3,175; cranes w/operator 1,350-10,000; pallet jack 20;
scissor lifts 260-795; reefer truck 275; diesel tower light 115.

**Event window facts implied:** 34 equipment days (build+show+strike),
31 non-show catering days, 3 show days, show-day crew 1,800 vs
non-show 100.

## What the R5 reconciliation test must prove

Feed the engine Arkaz's FACTS (typed addendum answers: catering rows
100 crew × 31 days and 1,800 × 3; onsite radios 70 for 34 days with
earpieces; buggies 4+2+4 for 34 days), apply the approved pricelist
rates above, and the finalized internal estimate totals
**SAR 910,465.60** — with every line traceable to its vendor
requirement, rate source and driver (acceptance #10/#12).
