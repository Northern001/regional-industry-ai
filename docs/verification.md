# Verification record

Environment actually used: Windows, Python 3.14.5, PyYAML 6.0.3, ffmpeg/ffprobe 9.0.2 (libflite and libx264). Commands below were run from the repository root. No external service was called.

| Command | Input / fixture | Expected output | Actual result |
|---|---|---|---|
| `py -3 -m compileall -q app scripts run.py` | All Python entrypoints | Exit 0, no syntax errors | Passed after running from repository root |
| `py -3 scripts/generate_sites.py` | `config/growth.yaml` | en, zh-CN, es static pages | Passed; three paths printed and files generated |
| `py -3 scripts/generate_ip_sample.py` | Three-scene `ip/script.yaml`, three original SVG assets | Eight stage artifacts plus playable MP4 | Passed on final run; 12.000 s, 197,193 bytes, SHA-256 `1131e47a5421a5b68225ff48d001ebb158a00097178e52371309e03a919c234a` |
| `ffprobe -v error -show_entries format=duration,size:stream=codec_name,codec_type,width,height -of json ip/output/sample.mp4` | Checked-in generated `sample.mp4` | Video, audio and subtitle streams | Passed: H.264 640x360 + AAC + mov_text; 12.000 s, 197,193 bytes |
| `py -3 scripts/verify.py` | All 37 unittest cases and ffprobe check | 37 tests pass; route/docs/compliance and media assertions pass | `Ran 37 tests ... OK`; `FFPROBE PASS`; `VERIFY PASS` |
| `py -3 run.py --host 127.0.0.1 --port 8000` | Fresh in-memory application | Local HTTP service starts | Passed; service used by the following black-box test |
| `py -3 scripts/smoke_test.py --base http://127.0.0.1:8000` | Live loopback server | Four workflows, enterprise/growth and static/media GET all pass | `HTTP SMOKE PASS`; six PASS groups; `ORD-0001=REVENUE_SHARED`, 5 ledger entries, `INQ-0001=contacted` |

## Detailed acceptance evidence

- Authorization tests add a valid synthetic asset and remove each of `authorization_source` / `usage_scope` in turn; service errors and HTTP 422 were observed. Repeating `tidal brass` plus `tidal` retrieval produced the same score/explanation.
- Manufacturing test iterates all ten IDs in `data/manufacturing_cases.json`; observed status matched every hand-authored expected value. C002, C003, C006 and C008 each produced the asserted reason and modification suggestion. C002 craft review ended `completed/rejected` with reviewer role and note.
- Order tests walked all six states, checked work order, dispatch, QC, shipment and four shares; exercised illegal skip/replay, refund and both dispute resolutions. All totals from 0 through 249 cents reconciled in the rounding unit test.
- Real HTTP integration starts `ThreadingHTTPServer` on an ephemeral loopback port and executes creative generation, authorized library intake/search, C002 assessment/review and an order through revenue sharing. Separate HTTP tests cover both industry workflows, inquiry/CRM and static UI/sites/MP4 bytes.
- Static generation tests assert locale, description, canonical, three hreflang links and inquiry endpoint in each locale. CRM was advanced through `closed` in the service test; smoke confirms `new → contacted` over separately started HTTP.
- Compliance tests scan all text-like repository files for common private-key/cloud-key/password assignment/email patterns, assert rights metadata and cultural non-exclusivity, and compare every `app.api.ROUTES` entry with `docs/api.md`.

## Corrections made during verification

The first IP run stopped because `-shortest` ended encoding at the 8.18-second narration while 12 seconds of frames were being written. The final command uses `apad` and explicit 12-second duration; rerun succeeded. The first full test run had 36/37 passes because the creative response exposed `commercial_model_called` only inside the concept; the field was added at top level and all 37 then passed.

## Not verified / not claimed

No graphical browser click-through, screenshot comparison, assistive-technology audit or visual playback review was performed. HTTP responses, JavaScript presence and MP4 stream structure were verified, but that is not a substitute for browser interaction. No production deployment, real external model, payment, logistics, CRM SaaS or factory integration was tested.
