"""Local SEO checks for sitemap XML. No network access."""
import argparse
import csv
import gzip
import json
import re
import sys
import zlib
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime,timezone
from urllib.parse import urlsplit

LIMIT=5_000_000
NS="{http://www.sitemaps.org/schemas/sitemap/0.9}"


def read(path):
    with open(path,"rb") as source:
        data=source.read(LIMIT+1)
    if len(data)>LIMIT:
        raise ValueError("Input exceeds 5 MB")
    if data.startswith(b"\x1f\x8b"):
        import io
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as source:
            data=source.read(LIMIT+1)
    if len(data)>LIMIT:
        raise ValueError("Expanded input exceeds 5 MB")
    return data.decode("utf-8-sig")


def audit(xml):
    if "\x00" in xml or re.search(r"<!DOCTYPE|<!ENTITY",xml,re.I):
        raise ValueError("Unsupported XML declaration or encoding")
    root=ET.fromstring(xml)
    prefix=root.tag.rpartition("}")[0]+"}" if "}" in root.tag else ""
    kind=root.tag[len(prefix):]
    if kind not in ("urlset","sitemapindex") or not 1<=len(root)<=50000:
        raise ValueError("Expected urlset or sitemapindex with 1–50000 entries")
    tag=prefix+("url" if kind=="urlset" else "sitemap")
    rows=[]
    first=None
    for i,node in enumerate(root,1):
        if node.tag!=tag:
            raise ValueError(f"Unexpected entry {i}")
        flags=[]
        loc=(node.findtext(prefix+"loc") or "").strip()
        if len(node.findall(prefix+"loc"))!=1 or not loc or len(node.find(prefix+"loc")):
            flags.append("invalid-loc")
        if loc:
            try:
                u=urlsplit(loc)
                if u.scheme not in ("https","http") or not u.hostname or u.username is not None or u.port==0 or re.search(r'[\s\\<>"{}|^' + chr(96) + r']|%(?![\da-fA-F]{2})',loc):
                    raise ValueError
                first=first or u.netloc.lower()
                if first!=u.netloc.lower():
                    flags.append("different-host")
                if u.scheme=="http":
                    flags.append("http")
                if "#" in loc:
                    flags.append("fragment")
                if u.query:
                    flags.append("query")
                if len(loc)>=2048:
                    flags.append("too-long")
            except ValueError:
                flags.append("invalid-url")
        date=(node.findtext(prefix+"lastmod") or "").strip()
        if node.find(prefix+"lastmod") is not None:
            try:
                if len(node.findall(prefix+"lastmod"))!=1 or not re.fullmatch(r"\d{4}-\d\d-\d\d(?:T\d\d:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-](?:(?:0\d|1[0-3]):[0-5]\d|14:00)))?",date):
                    raise ValueError
                dt=datetime.fromisoformat(date.replace("Z","+00:00"))
                if (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc))>datetime.now(timezone.utc):
                    flags.append("future-date")
            except ValueError:
                flags.append("invalid-date")
        rows.append({"entry":i,"url":loc,"lastmod":date,"issues":flags})
    counts=Counter(row["url"] for row in rows if row["url"])
    for row in rows:
        if counts[row["url"]]>1:
            row["issues"].append("duplicate")
    return {"type":kind,"namespace_ok":prefix==NS,"entries":len(rows),
            "duplicate_groups":sum(n>1 for n in counts.values()),
            "review":sum(bool(row["issues"]) for row in rows),"rows":rows}


def safe(value):
    return "'"+value if value.lstrip().startswith(("=","+","-","@")) else value


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--csv")
    cli.add_argument("--strict",action="store_true")
    a=cli.parse_args()
    try:
        report=audit(read(a.source))
        print(json.dumps(report if a.json else {k:v for k,v in report.items() if k!="rows"},indent=2))
        if a.csv:
            with open(a.csv,"x",encoding="utf-8-sig",newline="") as target:
                writer=csv.writer(target)
                writer.writerow(["entry","url","lastmod","issues"])
                for row in report["rows"]:
                    writer.writerow([row["entry"],safe(row["url"]),safe(row["lastmod"]),",".join(row["issues"])])
        if a.strict and (report["review"] or not report["namespace_ok"]):
            sys.exit(1)
    except (ValueError,OSError,EOFError,ET.ParseError,zlib.error) as error:
        cli.error(str(error))
