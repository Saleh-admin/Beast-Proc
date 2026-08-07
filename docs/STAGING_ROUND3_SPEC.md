# BEAST PROC — Round-3 Agreed Changes (2026-08-07)

**Status:** RULED — R3-1/2/3 locked for build; R3-4 DROPPED (user ruling:
competition is already governed by the per-route stage gates — strategy
approved / submissions closed / evaluation completed are hard exits on
competitive routes; an award-time invariant would only catch route
misconfiguration, which is config review's job).
**Builds on:** round-2 (GL chain line > item > L3 > L2 > L1, FP&A mapping,
reserve gate).

## R3-1 — Domain auto-generated fallback PRODUCT (GL stays manual)
Every L1 spend domain auto-creates its fallback service product at
creation, named "<Domain name> — General Services" (ruling: convention
accepted). Migration backfills existing domains. The GL is NEVER
auto-created — FP&A designates GLs deliberately (round-2 chain).

## R3-2 — Post-award "PO Control" split stage
New PR workflow stage between Awarded and Purchase Order (Bidding-split
precedent: workflow data + auto-advance hooks). Entered when the award
locks / beast.po.control spawns; exited at PO confirm/issue. Ruling:
the stage EXPLAINS ITSELF TO THE REQUESTER (plain-language description
on the stage + requester-facing hint: "your award is being turned into
the purchase order sent to the vendor"). "RFQ ready to ship" = the
native draft PO, never the sourcing RFQ. New workflow instances only.

## R3-3 — Delivery confirmation gates billing + billing policy
Ruling: PROCUREMENT DESIGNATES THE CONFIRMER — any user, assigned on
the whole request or per line (their choice); that person must record
delivered quantities (closes the F6 gap). Billing policy at catalogue
item level with domain-level inheritance (L1-default pattern):
bill-on-ordered vs bill-on-delivered. Gate at vendor-bill posting when
policy = delivered: billed qty <= confirmed delivered qty; config
family off/flag/enforce like B7 (seeded off). B3 consumption hook
unchanged (downstream).
