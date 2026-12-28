# Chat Source Review

An open, offline QA aid from CloseNexa. Compare **manually recorded evidence** for the expected workspace, reviewed source, source version and handoff outcome. Use it after updating a policy or importing a catalogue.

The project includes a Python CLI, a browser checker, synthetic examples and seven practical guides in English, Spanish, Hebrew, Russian, German, Japanese and Chinese. A matching log still needs human review of the answer wording. The log schema is an example review format; provider integration is a separate step.

## Try the examples

Python 3.9+; standard library only. No API keys, model calls or subscriptions.

```sh
python3 review_log.py examples/pass.json
python3 review_log.py examples/fail.json
```

Exit codes: **0** recorded fields match, **1** mismatches found, **2** invalid input. The failing fixture deliberately records an old source version and a lost human-review outcome.

## Browser checker and guide

The generated `docs/` directory is a static GitHub Pages site. The checker processes observations inside the browser tab. There is no log upload, account system, storage or analytics. The optional YouTube product overview loads only after the visitor clicks its load button.

The source, expected Pages hostname and repository owner are in `site.json`. Confirm the actual organization and repository before publication. Configure GitHub Pages to deploy from **main /docs**. Public repositories are supported by GitHub Free for organizations. No custom domain is required.

## Build and verify locally

The [published project](https://closenexa.github.io/chat-source-review/) has seven localized tool homepages, 49 guide versions and seven privacy pages. The original English guide URL is retained. JSON keys and synthetic questions stay in English; the guide explains this in each language. The optional product demo is also in English.

The guides cover knowledge readiness, WordPress launch checks, WooCommerce catalogue snapshots, policy changes, sales handoff, JavaScript compatibility and product comparisons. Each includes a runnable synthetic log, expected findings and limits. Translations live in `content/locales/`; `scripts/expand_site.py` builds the reciprocal language links and sitemap. Add or change a topic only when it has a distinct useful procedure.

Python 3.9+ and Node.js 18+ are needed for the full checks. There are no npm or Python dependencies to install.

```sh
python3 scripts/build_site.py
python3 -m unittest discover -s tests -v
node --test tests/review-core.test.mjs
python3 scripts/check_site.py
python3 scripts/preview.py --port 8127
```

The preview serves only generated public files at `/chat-source-review/`. The tests compare the JavaScript and Python implementations on shared fixtures, malformed evidence, duplicate IDs and workspace mismatches. Check rendering, keyboard access and responsive layouts in a browser after site changes.

## Review workflow

1. Record the reviewed business source and version.
2. Ask an ordinary policy question and a policy-exception question on a test site.
3. Record expected and observed evidence using the included schema.
4. Run the checker and investigate each mismatch.
5. Review answer wording, source freshness and the supported human workflow separately.

The supplied data is entirely synthetic. Use opaque identifiers in shared QA logs. An unknown source remains unresolved until a reviewer can supply evidence; empty evidence is rejected.

## Product context

CloseNexa provides AI-assisted website chat from reviewed business information, with supported human replies. The [AI live chat and human handoff workflow](https://closenexa.com/solutions/customer-support) explains the product context. WordPress is the primary installation path; AI activation and plan conditions apply.

Written by the CloseNexa team with AI assistance. This project is an independent review aid with an example log schema. It does not establish that an answer is correct from matching labels alone.

## License

MIT. See [LICENSE](LICENSE).
