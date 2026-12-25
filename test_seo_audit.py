import unittest
import gzip
import tempfile
from pathlib import Path
from seo_audit import audit,read,safe


class SitemapTests(unittest.TestCase):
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
