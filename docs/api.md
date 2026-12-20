# HTTP API contract

Base URL for local use: `http://127.0.0.1:8000`. Request/response bodies are JSON; errors are `{"error":"reason"}` with 4xx status. All records are in-memory, synthetic and reset on restart. Query parameters are URL encoded. The exact route table is `app.api.ROUTES`; `tests/test_docs_compliance.py` checks this document against it.

## System and creative

- `GET /api/health` — health and synthetic-dataset marker.
- `GET /api/bootstrap` — counts, industries and deterministic adapter declaration.
- `POST /api/creative/generate` — body: `prompt` (required), `style`, `palette` (`"indigo / brass"`), optional `reference_asset_id`. Returns concept, two series variants, two CSS material previews and three transaction modes. No commercial model call.
- `GET /api/commerce/modes` — co-design, limited-edition/archive and licensed-collection data models.

## Authorized pattern library

- `GET /api/assets` — all synthetic assets.
- `POST /api/assets` — required `title`, `text`, `authorization_source`, `usage_scope`; optional `tags` array, `industry`, `modality` (`text`, `reference_image`, `tag_set`). Missing rights metadata returns 422.
- `GET /api/assets/search` — query `q`, optional comma-separated `tags` and `industry`. Returns stable `2*lexical + 3*tag_hits` scores and explanations.

Example authorized intake:

```json
{"title":"Synthetic orbit","text":"original orbital brass arcs","tags":["orbit"],"modality":"text","authorization_source":"Original synthetic demo","usage_scope":"Internal demo retrieval only"}
```

## Manufacturability

- `GET /api/manufacturability/concepts` — ten input fixtures with expected results and any assessments.
- `POST /api/manufacturability/evaluate` — body `{"concept_id":"C002"}`; returns AI/YAML pre-check, precise reasons/suggestions and pending craft review.
- `POST /api/manufacturability/review` — body `concept_id`, `decision` (`approved` or `rejected`), required `reviewer_role` and `note`; returns completed review record.

## C2M order state machine

- `GET /api/orders` — all orders, history and ledgers.
- `POST /api/orders` — required `design_id`; optional `industry`, `customer_alias`, `sale_mode`, `quantity`, `unit_price_cents`.
- `GET /api/orders/{order_id}` — one order and all subrecords.
- `POST /api/orders/{order_id}/transition` — body `to`; only `ORDER_PLACED → CRAFT_WORK_ORDER → DISPATCHED → QUALITY_CONTROL → SHIPPED → REVENUE_SHARED` is accepted, one stage at a time.
- `POST /api/orders/{order_id}/refund` — body `reason`; refunds eligible unsettled/disputed orders and adds a negative ledger entry.
- `POST /api/orders/{order_id}/dispute` — required `reason`; eligible from dispatched, QC or shipped.
- `POST /api/orders/{order_id}/resolve` — body `resolution` (`refund` or `quality_control`) and `note`.

## Enterprise agent and growth

- `GET /api/enterprise/{industry}/knowledge` — `industry` is `jewelry` or `hardwood`; query `q`.
- `POST /api/enterprise/{industry}/agent` — body `task`; returns retrieved evidence IDs, deterministic plan and data boundary.
- `POST /api/enterprise/{industry}/workflow` — body `trigger` (`new_design` or `new_inquiry`); returns executed step records.
- `POST /api/growth/inquiries` — required `message`; optional `locale` (`en`, `zh-CN`, `es`), `product`, `contact_alias`; creates CRM `new` record.
- `GET /api/crm/inquiries` — CRM records and history.
- `POST /api/crm/inquiries/{inquiry_id}/advance` — advances `new → contacted → qualified → proposal → closed`.

## Original IP

- `GET /api/ip/pipeline` — real generated manifest: script, storyboard, hashed SVG character assets, synthetic/demo geometric footage, flite voiceover, SRT, review and final MP4.

Static files: `/`, `/app.js`, `/styles.css`, `/growth/sites/{en|zh-CN|es}/index.html`, `/ip/assets/{name}.svg`, `/ip/output/sample.mp4` and `/ip/output/subtitles.srt`.
