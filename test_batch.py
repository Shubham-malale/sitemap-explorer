import gzip
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from seo_audit import batch


class Bulk(unittest.TestCase):
    def test_pairs_and_aggregate_budget(self):
        with TemporaryDirectory() as d:
            p, q = Path(d)/"a.xml", Path(d)/"b.gz"
            sample = b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/a</loc></url></urlset>'
            p.write_bytes(sample)
            q.write_bytes(gzip.compress(sample.replace(b"/a<", b"/b<")))
            result, code = batch([(p,q),(q,p)], 1)
            self.assertEqual(code, 1)
            self.assertEqual(result["total"]["removed"], 2)
            self.assertEqual(result["total"]["added"], 2)
            self.assertEqual(batch([(p,q),(q,p)], 2)[1], 0)
            self.assertNotIn("example.org", str(result))
            q.write_bytes(b"<!DOCTYPE xml>"+sample)
            with self.assertRaisesRegex(ValueError,"Pair 2"):
                batch([(p,p),(p,q)])
