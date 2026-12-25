# AGENTS.md — Sitemap Explorer & SEO Audit CLI

Instructions for automated coding agents (including OpenAI Codex) and contributors working on this repository.

## Project Goal
Standalone offline browser tools (`index.html`, `diff.html`, `checks.html`) plus a zero-dependency Python 3.10+ CLI and checkout-scoped GitHub Action (`seo_audit.py`) for auditing and comparing XML/gzip sitemaps.

## Verification Commands
- Python CLI tests: `python -m unittest discover -v`
- Baseline diff check: `python seo_audit.py sample-sitemap.xml --baseline sample-sitemap.xml --max-removed 0`
- Package install check: `python -m pip install . && seo-audit --help`
- Browser suite: serve the directory on `localhost` and open `checks.html`.

## Hard Invariants
- Keep both browser tools and CLI completely offline (no CDN scripts, no URL crawling).
- Enforce the 5 MB compressed/expanded input cap and reject DTDs / entity declarations.
- Escape CSV values starting with `=`, `+`, `-`, `@`, `\t`, or `\r`.
- Keep `action.yml` free of direct `${{ inputs.* }}` shell interpolation and restrict paths to `GITHUB_WORKSPACE`.
- Always use synthetic `example.org` URLs in fixtures, docs, issues, and PRs.
