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
        for name in ("priority", "changefreq"):
            elements = node.findall(prefix + name)
            if not elements:
                continue
            field = (elements[0].text or "").strip()
            invalid = kind == "sitemapindex" or len(elements) != 1 or len(elements[0]) > 0
            if name == "priority":
                invalid |= not re.fullmatch(r"(?:0(?:\.[0-9]+)?|1(?:\.0+)?)", field)
            else:
                invalid |= field not in {"always","hourly","daily","weekly","monthly","yearly","never"}
            if invalid:
                flags.append("invalid-" + name)
        loc=(node.findtext(prefix+"loc") or "").strip()
        if len(node.findall(prefix+"loc"))!=1 or not loc or len(node.find(prefix+"loc")):
            flags.append("invalid-loc")
        if loc:
            try:
                u=urlsplit(loc)
                if u.scheme not in ("https","http") or not u.hostname or u.username is not None or u.port==0 or re.search(r'[\s\\<>"{}|^' + chr(96) + r']|%(?![\da-fA-F]{2})',loc):
                    raise ValueError
                default_port = 80 if u.scheme == "http" else 443
                host = u.hostname.lower()
                if ":" in host:
                    host = f"[{host}]"
                normalized_host = host if u.port in (None, default_port) else f"{host}:{u.port}"
                first = first or normalized_host
                if first != normalized_host:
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
        dates = node.findall(prefix + "lastmod")
        if dates:
            try:
                if len(dates) != 1 or len(dates[0]) or not re.fullmatch(r"\d{4}-\d\d-\d\d(?:T(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d+)?)?(?:Z|[+-](?:(?:0\d|1[0-3]):[0-5]\d|14:00)))?",date):
                    raise ValueError
                normalized = re.sub(r"\.([0-9]+)",lambda m:"."+m[1][:6].ljust(6,"0"),date)
                dt=datetime.fromisoformat(normalized.replace("Z","+00:00"))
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
            "issue_counts":dict(Counter(flag for row in rows for flag in row["issues"])),
            "duplicate_groups":sum(n>1 for n in counts.values()),
            "review":sum(bool(row["issues"]) for row in rows),"rows":rows}


def diff(previous, current, details=False):
    """Compare exact locations only after ruling out ambiguous mappings."""
    if previous["type"] != current["type"]:
        raise ValueError("Use two sitemaps of the same type")
    def index(report):
        if any({"invalid-loc","invalid-url","duplicate","too-long"}.intersection(row["issues"])
               for row in report["rows"]):
            raise ValueError("Resolve duplicate or invalid locations before comparison")
        return {row["url"]:row["lastmod"] for row in report["rows"]}
    old, new = index(previous), index(current)
    results = {"added":0, "removed":0, "modified":0, "unchanged":0}
    changes = []
    for loc in sorted(old.keys() | new.keys()):
        if loc not in old:
            status = "added"
        elif loc not in new:
            status = "removed"
        elif old[loc] != new[loc]:
            status = "modified"
        else:
            status = "unchanged"
        results[status] += 1
        if details and status != "unchanged":
            changes.append({"url":loc,"change":status,"before":old.get(loc),"after":new.get(loc)})
    if details:
        results["changes"] = changes
    return results


def safe(value):
    return "'"+value if value.startswith(("\t","\r")) or value.lstrip().startswith(("=","+","-","@")) else value


def batch(pairs, max_removed=None, strict=False):
    """Check pairs in order. Keep only aggregate counts between comparisons."""
    totals = dict(added=0, removed=0, modified=0, unchanged=0)
    rows = []
    for number, (before, after) in enumerate(pairs, 1):
        try:
            old, new = audit(read(before)), audit(read(after))
            changes = diff(old, new)
        except (ValueError, OSError, EOFError, ET.ParseError, zlib.error) as exc:
            raise ValueError(f"Pair {number}: could not compare input snapshots ({type(exc).__name__})") from None
        flagged = any(x["review"] or not x["namespace_ok"] for x in (old, new))
        rows.append(dict(pair=number, review=bool(flagged), **changes))
        for key, count in changes.items():
            totals[key] += count
    failed = (max_removed is not None and totals["removed"] > max_removed
              or strict and any(row["review"] for row in rows))
    return {"pairs": rows, "total": totals}, int(failed)


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", nargs="?")
    cli.add_argument("--pair", nargs=2, action="append", metavar=("BEFORE", "AFTER"),
                     help="Repeat for bulk comparison, with a single removal budget")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--csv")
    cli.add_argument("--strict",action="store_true")
    cli.add_argument("--baseline",help="Previous sitemap XML or gzip snapshot")
    cli.add_argument("--max-removed",type=int,help="Fail when removals exceed this count")
    a=cli.parse_args(argv)
    if a.pair:
        if a.source or a.baseline or a.csv:
            cli.error("Use --pair without source, --baseline or --csv")
        if a.max_removed is not None and a.max_removed < 0:
            cli.error("Removal budget must be nonnegative")
        try:
            result, status = batch(a.pair, a.max_removed, a.strict)
        except ValueError as error:
            cli.error(str(error))
        print(json.dumps(result, indent=2))
        return status
    if not a.source:
        cli.error("Supply a source or --pair BEFORE AFTER")
    if a.max_removed is not None and (not a.baseline or a.max_removed < 0):
        cli.error("--max-removed requires --baseline and a nonnegative integer")
    try:
        report=audit(read(a.source))
        if a.baseline:
            report["comparison"]=diff(audit(read(a.baseline)),report,a.json)
        print(json.dumps(report if a.json else {k:v for k,v in report.items() if k!="rows"},indent=2))
        if a.csv:
            with open(a.csv,"x",encoding="utf-8-sig",newline="") as target:
                writer=csv.writer(target)
                writer.writerow(["entry","url","lastmod","issues"])
                for row in report["rows"]:
                    writer.writerow([row["entry"],safe(row["url"]),safe(row["lastmod"]),",".join(row["issues"])])
        if a.max_removed is not None and report["comparison"]["removed"] > a.max_removed:
            return 1
        if a.strict and (report["review"] or not report["namespace_ok"]):
            return 1
        return 0
    except (ValueError,OSError,EOFError,ET.ParseError,zlib.error) as error:
        cli.error(str(error))


if __name__=="__main__":
    raise SystemExit(main())
