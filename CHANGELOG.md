# Changelog

## 1.0.0 — 2026-12-08

- Renamed from `advice` to `advize`. Install with `claude plugin marketplace add bold-minds/advize_botz`, then `claude plugin install advize@advize`.
- Moved into its own repository, with its history, as its own marketplace.
- Added the `humanize-copy` skill: rewrites customer-facing words so they read like a person wrote them, then cold-reads each line. `/business` runs it before customer-facing words go for approval.
- Pointers to the old coding plugin's `/software` room now say "build work" and name the appz plugin where it helps.
- CI: `claude plugin validate --strict`, the wiring lint and the reply-shape lint run on every push to `main` and every pull request.
