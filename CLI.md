# Sitemap SEO Audit CLI

Run local structural checks in CI with Python 3.10+ and no packages. No URLs are fetched. Supply a UTF-8 XML file or a gzip file. The compressed and expanded limits are 5 MB each. Up to 50,000 entries are supported.

## Check for lost URLs in a release

Run **python seo_audit.py current.xml --baseline previous.xml --max-removed 0** to fail with exit 1 on any removal. The summary reports counts only. Add --json for exact changes in lastmod text and URL membership. CSV remains the audit of the current file. Duplicate or invalid locations and mismatched sitemap types stop comparison with exit 2. Unlike the interactive preview, this CI check refuses ambiguous duplicate entries.

~~~sh
python seo_audit.py sample-sitemap.xml
python seo_audit.py sample-sitemap.xml --json
python seo_audit.py sample-sitemap.xml --csv review.csv
python seo_audit.py sample-sitemap.xml --strict
python -m unittest test_seo_audit -v
~~~

The default summary omits URLs. JSON and CSV include full URLs and lastmod values. Use a fresh CSV path and avoid sharing sensitive reports.

The command handles urlset and sitemapindex, checks the sitemap namespace, exact duplicate groups, missing or invalid locations, changes of host, query strings, fragments, URL length, lastmod dates, priority and changefreq. Each row in a duplicate group is marked. HTTP, query strings and multiple hosts can be intentional.

Default exit 0 means parsing succeeded. With --strict, warnings or namespace issues produce exit 1. Invalid documents or file errors produce exit 2. This is not a full XML schema, crawling or search indexing service.
