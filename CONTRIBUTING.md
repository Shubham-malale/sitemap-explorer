# Contributing to Sitemap Explorer

Contributions, bug reports, and documentation improvements are welcome.

## Development Setup

1. Fork and clone the repository.
2. Ensure Python 3.10+ is installed for `seo_audit.py`.
3. Run the CLI tests:

~~~sh
python -m unittest discover -v
python seo_audit.py sample-sitemap.xml --baseline sample-sitemap.xml --max-removed 0 --csv report.csv
~~~

4. For browser tools, serve the directory locally on `localhost` and open `checks.html` in a modern browser.

## Pull Request Guidelines

- Always use `example.org` synthetic URLs in fixtures, screenshots, and bug reports.
- Keep the browser tools standalone and offline-friendly (no external CDN dependencies).
- Keep the Python CLI standard-library-only.
- Ensure Windows and Linux CI checks pass before requesting a review.