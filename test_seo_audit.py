import unittest
import gzip
import tempfile
from pathlib import Path
from seo_audit import audit,read,safe


class SitemapTests(unittest.TestCase):
    def snapshot(self, paths):
        return audit("<urlset>"+"".join(
            "<url><loc>https://example.org/"+path+"</loc>"+metadata+"</url>"
            for path,metadata in paths)+"</urlset>")

    def test_comparison(self):
        from seo_audit import diff
        old=self.snapshot([("x",""),("y",""),("z","")])
        new=self.snapshot([("y",""),("z","<lastmod>2025-02-01</lastmod>"),("a","")])
        self.assertEqual(diff(old,new),dict(added=1,removed=1,unchanged=1,modified=1))
        self.assertEqual(len(diff(old,new,True)["changes"]),3)

    def test_duplicate_baseline(self):
        from seo_audit import diff
        report=self.snapshot([("x",""),("x","")])
        self.assertRaises(ValueError,diff,report,report)

    def test_metadata(self):
        report=self.snapshot([("x","<priority>2</priority><changefreq>rare</changefreq>")])
        self.assertEqual(report["issue_counts"],{"invalid-priority":1,"invalid-changefreq":1})
        for bad in ("0.", "1.", ".5"):
            bad_report=self.snapshot([("x",f"<priority>{bad}</priority>")])
            self.assertEqual(bad_report["issue_counts"],{"invalid-priority":1}, bad)
        for ok in ("0", "0.5", "1", "1.0"):
            ok_report=self.snapshot([("x",f"<priority>{ok}</priority>")])
            self.assertEqual(ok_report["review"],0, ok)

    def test_default_port_same_host(self):
        report=audit(
            "<urlset>"
            "<url><loc>https://example.org/a</loc></url>"
            "<url><loc>https://example.org:443/b</loc></url>"
            "<url><loc>https://example.org:8443/c</loc></url>"
            "</urlset>"
        )
        self.assertEqual(report["issue_counts"], {"different-host": 1})

    def test_valid_fractional_date(self):
        report=self.snapshot([("x","<lastmod>2024-01-01T10:20:00.1Z</lastmod>")])
        self.assertEqual(report["review"],0)

    def test_duplicates(self):
        row="<url><loc>https://example.org/a</loc></url>"
        self.assertEqual(audit("<urlset>"+row*2+"</urlset>")["duplicate_groups"],1)

    def test_invalid_date(self):
        r=audit("<urlset><url><loc>bad</loc><lastmod>2026-02-30</lastmod></url></urlset>")
        self.assertEqual(r["rows"][0]["issues"],["invalid-url","invalid-date"])

    def test_dtd(self):
        self.assertRaises(ValueError,audit,"<!DOCTYPE urlset><urlset/>")

    def test_gzip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.gz"
            path.write_bytes(gzip.compress(b"hello"))
            self.assertEqual(read(path),"hello")
            path.write_bytes(gzip.compress(b"x"*5000001))
            self.assertRaises(ValueError,read,path)

    def test_csv(self):
        self.assertTrue(safe("=123").startswith("'"))
        self.assertTrue(safe("\t=123").startswith("'"))
        self.assertTrue(safe("\r=123").startswith("'"))

    def test_sitemapindex_baseline(self):
        from seo_audit import diff

        def index(name, date):
            return audit(
                '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                '<sitemap><loc>https://example.org/shop.xml</loc>'
                f'<lastmod>{date}</lastmod></sitemap>'
                f'<sitemap><loc>https://example.org/{name}.xml.gz</loc></sitemap>'
                '</sitemapindex>'
            )

        old = index("archive", "2025-01-01")
        new = index("blog", "2025-01-02")
        self.assertEqual(old["type"], "sitemapindex")
        self.assertTrue(old["namespace_ok"])
        self.assertEqual(old["review"], 0)
        self.assertEqual(new["review"], 0)
        self.assertEqual(diff(old, old), dict(added=0, removed=0, modified=0, unchanged=2))
        result = diff(old, new, details=True)
        changes = {row["url"]: row["change"] for row in result.pop("changes")}
        self.assertEqual(result, dict(added=1, removed=1, modified=1, unchanged=0))
        self.assertEqual(changes, {
            "https://example.org/archive.xml.gz": "removed",
            "https://example.org/blog.xml.gz": "added",
            "https://example.org/shop.xml": "modified",
        })
        pages = self.snapshot([("shop.xml", "")])
        for pair in ((old, pages), (pages, old)):
            with self.assertRaisesRegex(ValueError, "same type"):
                diff(*pair)

    def test_sitemapindex_rejects_url_children(self):
        with self.assertRaisesRegex(ValueError, "Unexpected entry"):
            audit("<sitemapindex><url><loc>https://example.org/a</loc></url></sitemapindex>")
