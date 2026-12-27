# Sitemap Explorer & Sitemap Diff

[![Project checks](https://github.com/Shubham-malale/sitemap-explorer/actions/workflows/checks.yml/badge.svg)](https://github.com/Shubham-malale/sitemap-explorer/actions/workflows/checks.yml)
[![Live Demo](https://img.shields.io/badge/demo-GitHub%20Pages-blue.svg)](https://shubham-malale.github.io/sitemap-explorer/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/Shubham-malale/sitemap-explorer/blob/main/LICENSE)

[Contributing](https://github.com/Shubham-malale/sitemap-explorer/blob/main/CONTRIBUTING.md) | [Security](https://github.com/Shubham-malale/sitemap-explorer/blob/main/SECURITY.md) | [Changelog](https://github.com/Shubham-malale/sitemap-explorer/blob/main/CHANGELOG.md) | [Code of Conduct](https://github.com/Shubham-malale/sitemap-explorer/blob/main/CODE_OF_CONDUCT.md) | [AGENTS.md](https://github.com/Shubham-malale/sitemap-explorer/blob/main/AGENTS.md)

[Run an SEO audit](https://shubham-malale.github.io/sitemap-explorer/) · [Compare two snapshots](https://shubham-malale.github.io/sitemap-explorer/diff.html) · [Sample XML](sample-sitemap.xml)

Two standalone browser tools for checking a sitemap before publishing or after migrating a site. No install, account or server-side XML processing. Save index.html and diff.html in the same directory and open either locally to work offline. The legacy sitemap-explorer.html file also contains the full audit tool.

## Compare multiple sitemap pairs

~~~sh
python seo_audit.py --pair old-pages.xml new-pages.xml --pair old-blog.xml.gz new-blog.xml.gz --max-removed 5 --strict
~~~

Each pair is previous first, current second. The JSON summary includes one numbered row per pair and totals without URLs or local paths. A removal budget of 5 allows five removals across all pairs. Files are compared independently, so moving a URL between two shards counts as removal and addition. Strict mode checks both snapshots. Exit 1 flags review or budget failure. Exit 2 identifies an invalid pair. XML and gzip inputs retain the existing per-file limits. No linked sitemaps are fetched.

## Audit from the command line

[SEO Audit CLI](https://github.com/Shubham-malale/sitemap-explorer/blob/main/CLI.md) checks local XML and gzip files with Python 3.10+ and no external packages. From the repository root, try the sample first.

~~~sh
python seo_audit.py sample-sitemap.xml
~~~

Use --strict for a failing exit code on warnings or --csv review.csv for a new report. Full exports include URLs, so keep reports private.

## Audit one XML file

Choose or drop a UTF-8 .xml or .xml.gz file, or paste a urlset or sitemapindex and select **Run audit**. Review duplicate groups, missing or invalid locations, lastmod dates, priority, changefreq and namespace warnings. HTTP, mixed hosts, fragments and query strings deserve review and may be intentional.

## Compare a migration

Open **Sitemap Diff**, put the previous export on the left and the new export on the right. Filter by Removed to check for pages accidentally excluded during the migration. Modified means the lastmod string changed. Exact URL matching preserves query strings, fragments and trailing slashes. Repeated URLs use their first entry.

CSV export includes every matching row across all pages. Spreadsheet formula prefixes are escaped. URLs can contain private parameters, so check the CSV before sharing it.

## Quick verification

[Run browser checks](https://shubham-malale.github.io/sitemap-explorer/checks.html) in a modern browser. The checks use synthetic fixtures and cover invalid URLs, duplicates, date errors, mobile layout, comparisons and gzip where supported. To run them locally, serve this directory on localhost and open checks.html through that server. Browsers may isolate iframes opened directly from disk.

To test CSV downloads, filter the audit example to Duplicate and select Export CSV (2). Open the file and check for a header and two matching rows.

| Input | Expected result |
| --- | --- |
| Explorer → Try example | 4 entries, 3 unique URLs and 2 rows in a duplicate group |
| Explorer → Duplicate filter | 2 rows in the export, plus the header |
| Diff → Try example | 1 added, 1 removed, 1 modified and 1 unchanged |
| Unclosed XML tag | Parse error with no stale results |

## Limits

5 MB before and after decompression, up to 50,000 entries per file. For browsers without gzip support, unzip locally before opening. DTDs and entity declarations are rejected. These are structural checks, not comprehensive XML schema validation. The tools do not crawl URLs, fetch child sitemaps or determine index status.

## Install CLI & GitHub Action

~~~sh
python -m pip install git+https://github.com/Shubham-malale/sitemap-explorer.git
seo-audit --help
~~~

~~~yaml
- uses: Shubham-malale/sitemap-explorer@main
  with:
    source: sitemap.xml
    baseline: baseline-sitemap.xml
    max-removed: '0'
~~~

(Pin to a release tag or commit SHA in production workflows.)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

MIT licensed. For bug reports, share a minimal example using `example.org` instead of private URLs.
