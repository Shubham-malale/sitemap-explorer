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

## Check a sitemap index before a migration

Compare two `sitemapindex` files to catch a missing child sitemap. The audit reads the listed locations and dates locally. It never downloads a child file. Removing `https://example.org/archive.xml.gz` counts as **one removal**, regardless of how many pages the file contains. Changing only its `lastmod` counts as a modification.

After checkout, use two files in the GitHub Actions workspace. Both paths are relative to the workspace root.

~~~yaml
- uses: Shubham-malale/sitemap-explorer@main
  with:
    source: current/index.xml
    baseline: previous/index.xml
    max-removed: '0'
~~~

Run the same check locally with `python seo_audit.py current/index.xml --baseline previous/index.xml --max-removed 0`. A removal returns exit 1 even if another sitemap was added. Comparing an index with a `urlset`, or placing a `url` directly inside an index, returns exit 2.

To catch a page removed from a sitemap whose location stayed the same, compare the child files separately. For example, run this on local snapshots of two URL sets per release.

~~~sh
python seo_audit.py --pair previous/shop.xml current/shop.xml --pair previous/blog.xml.gz current/blog.xml.gz --max-removed 0
~~~

The CLI shares one removal budget across all pairs. Each Action step compares one pair.
