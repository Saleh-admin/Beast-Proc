# PORTAL_CONTRACT.md — Integration contract with `custom_vendor_portal`

**Required by Build Prompt directive 3** — written from the module's actual controller/model signatures **before** any BEAST portal code. BEAST adds pages *inside* this portal; it never scaffolds a new one. Sealing/hash/version/late-flag enforcement lives in BEAST models (`beast.bid.submission`); the portal is transport.

## 1. Vendor identity & auth (reused as-is)

- Auth: standard Odoo `portal` + `auth_signup` portal users. No token/API layer.
- Identity chain: `res.users.is_vendor` → `res.users.create()` auto-creates `portal.vendor` (`{'vendor_user_id': user.id, 'partner_id': partner.id}`) → `res.partner.vendor_id` (computed first-of `vendor_ids`, stored).
- `portal.vendor` main lifecycle `state`: `new` (Invited) / `pending` / `validation` / `approved` / `expired`; onboarding sub-state `pending_states`: `general/business/billing/legal/question/submitted` (+ `pending_state_index`, `action_switch_state(dir)`).
- Signup: `/web/signup` overridden (`NewAuthSignupHome.web_auth_signup`) — vendor signup params `VENDOR_SIGNUP_PARAMS = {utype, vendor_location, vendor_type, street, city, country_id, last_name}`; blocks free-mail-domain duplicates per company domain.
- **Audit attribution for BEAST:** every vendor-facing BEAST action records `request.env.user` + `user.partner_id.vendor_id` (the `portal.vendor` record) on the audit event.

## 2. Existing controller surface (do not collide)

| Route | Type/Auth | Handler | Notes |
|---|---|---|---|
| `/vendor` GET/POST | http, `auth="user"`, website | `VendorPortal.vendor_portal_access` | Multi-step onboarding form (partner + vendor + attachments + verification), state machine over `pending_states` |
| `/vendor/review/submit` GET/POST | http, user | `vendor_form_review` | `action_switch_state()` + `action_confirm()`, notifies `company.vendor_managers`, redirects `/contactus-thank-you` |
| `/vendor/sample/document/<field_name>` | http, **public** | `vendor_sample_document` | Company sample docs download |
| `/get/industry/option` | json, user | `get_industry_option` | Industry option field lookup |
| `/get/vendor/activity` | json, user | (duplicate method name in source) | Activity search_read |
| `/vendor/edit/request/submit` POST | http, user | `vendor_edit_request_submit` | Posts edit request to vendor_managers, redirects `/my` |
| `/web/signup` | http, public, website | `NewAuthSignupHome.web_auth_signup` | Vendor-aware signup override |
| `/get_portal_vendor_type_data/<int:type_id>` | http, public | `get_portal_vendor_type_data` | Vendor type info JSON |
| `web_login` / `web_auth_reset_password` / `_login_redirect` | overrides | | Vendor `state=='new'` auto-`action_grant()` on login |

### ⚠ Known behavioral constraints BEAST must live with
1. **`_login_redirect` force-redirects logins to `/vendor`** (unconditional `redirect='/vendor'` in the final `super()` call). BEAST vendor pages must therefore be reachable **from** the `/vendor` page and/or `/my` portal home (breadcrumb/menu links), not rely on login-time redirects.
2. Satellites also extend the portal: `wt_vendor_invoice_portal`, `wt_vendor_soa_request`, `wt_vendor_data_protection_form` (adds routes + `/my` counters). BEAST route names must not collide with theirs.
3. Public routes use `sudo()` heavily; BEAST vendor routes must NOT follow that pattern for submission endpoints — they authenticate as the portal user and write via models that enforce BEAST record rules, with explicit sudo only where scoped and audited.

## 3. BEAST-added portal surface (Phase 6; PR-content pages earlier if sequenced)

Namespace rule: all BEAST routes live under **`/vendor/beast/...`** (inside the existing portal UX), controllers in `beast_proc_tender/controllers/portal.py` (+ `beast_proc_po` for acknowledgements), classes inheriting `portal.CustomerPortal` — never monkey-patching `VendorPortal`.

Planned routes (all `auth="user"`, website=True, vendor-scoped by record rules; every access/attempt audit-logged):

| Route | Purpose | BEAST enforcement |
|---|---|---|
| `/vendor/beast/invitations` (+ `/<int:id>`) | Tender/RFQ invitations list & detail; accept/decline with reason | Only qualified+invited vendors see their own invitations |
| `/vendor/beast/tender/<int:id>/clarifications` | Q&A thread; questions in, published answers out (equal visibility) | Clarification window enforced by BEAST clock |
| `/vendor/beast/tender/<int:id>/addenda` | Addenda list + mandatory acknowledgement | Submission blocked until required acknowledgements |
| `/vendor/beast/tender/<int:id>/submit` | Sealed submission upload (multi-envelope: technical/commercial/administrative) | `beast.bid.submission`: envelope separation, SHA-256 hash, version chain, seal-on-submit, **late flag by BEAST server clock**; files stored against BEAST models, not `portal.vendor` |
| `/vendor/beast/submissions` | Vendor's own submission receipts (hash, timestamp, version) | Read-only; no unseal |
| `/vendor/beast/po/<int:id>/acknowledge` | PO acknowledgement (Phase 9) | Only the awarded vendor; writes ack event + audit |
| `/vendor/beast/qualification` | Deep-link to tokenized qualification survey (D7) | Survey token per vendor; BEAST wraps versioning |

Portal home integration: extend the `/my` counters (`_prepare_home_portal_values`) with BEAST counts (open invitations, pending acknowledgements) the same way `wt_vendor_soa_request` does — additive `_inherit` of `portal.CustomerPortal`.

## 4. Contract tests (Phase 6/9, HttpCase)

1. Vendor A cannot see or fetch Vendor B's invitations/submissions (record-rule + route guard).
2. Submission after deadline → stored, flagged `late`, excluded per policy, vendor notified.
3. Technical evaluator user cannot retrieve commercial envelope content via any portal or backend route before technical lock; attempt is audit-logged.
4. Sealed submission binary hash recorded at submit == recomputed hash at opening.
5. Existing portal onboarding (`/vendor` flow) still passes its happy path after BEAST modules installed (regression).
6. `/my` home renders with BEAST counters without breaking satellites' counters.
