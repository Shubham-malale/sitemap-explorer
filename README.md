# Sitemap Explorer & Sitemap Diff

[Run an SEO audit](https://shubham-malale.github.io/sitemap-explorer/) · [Compare two snapshots](https://shubham-malale.github.io/sitemap-explorer/diff.html) · [Sample XML](sample-sitemap.xml)

Two standalone browser tools for checking a sitemap before publishing or after migrating a site. No install, account or server-side XML processing. Open index.html or diff.html locally to work offline.

## Audit one XML file

Choose a UTF-8 .xml file or paste a urlset or sitemapindex and select **Run audit**. Review duplicate groups, missing or invalid locations, lastmod dates, priority, changefreq and namespace warnings. HTTP, mixed hosts, fragments and query strings deserve review and may be intentional.

## Compare a migration

Open **Sitemap Diff**, put the previous export on the left and the new export on the right. Filter by Removed to check for pages accidentally excluded during the migration. Modified means the lastmod string changed. Exact URL matching preserves query strings, fragments and trailing slashes. Repeated URLs use their first entry.

CSV export includes every matching row across all pages. Spreadsheet formula prefixes are escaped. URLs can contain private parameters, so check the CSV before sharing it.

## Quick verification

| Input | Expected result |
| --- | --- |
| Explorer → Try example | 4 entries, 3 unique URLs and 2 rows in a duplicate group |
| Explorer → Duplicate filter | 2 rows in the export, plus the header |
| Diff → Try example | 1 added, 1 removed, 1 modified and 1 unchanged |
| Unclosed XML tag | Parse error with no stale results |

## Limits

5 MB and 50,000 entries per uncompressed file. DTDs and entity declarations are rejected. These are structural checks, not comprehensive XML schema validation. The tools do not crawl URLs, fetch child sitemaps or determine index status.

MIT licensed. For bug reports, share a minimal example using example.org instead of private URLs.
