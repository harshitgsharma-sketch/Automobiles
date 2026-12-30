"""Download FADA's monthly vehicle-retail press releases (PDF) into cache/fada/pdf/.

Source: https://fada.in/press-release-list.php (FADA's own public press-release list). FADA's robots.txt
sets no disallow rules; we fetch each PDF once, slowly (1 request a second), with a browser user agent
because the site refuses the default curl/urllib one. Nothing is fetched that is not linked from that list.

Run monthly (see knowledge/research/REFRESH.md):
    python3 scripts/sales/fada_fetch.py      # new PDFs only
    python3 scripts/sales/fada_parse.py      # rebuild the CSVs
"""
import pathlib, re, time, urllib.parse, urllib.request, datetime

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / "cache" / "fada"
LIST = "https://fada.in/press-release-list.php"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
# Retail-data releases only (plus the two 2018-19 ones with older titles); events and policy notes are skipped.
WANT = re.compile(r"retail|registration|PR_Dec_2018|Press_Release_Oct_26", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def list_pdfs(max_pages=30):
    seen = []
    for p in range(1, max_pages + 1):
        html = get(f"{LIST}?page={p}").decode("utf-8", "replace")
        found = re.findall(r'href="(images/press-release/[^"]+\.pdf)"', html)
        if not found: break
        for f in found:
            if f not in seen: seen.append(f)
        time.sleep(1)
    return seen


def main():
    (CACHE / "pdf").mkdir(parents=True, exist_ok=True)
    log = CACHE / "fetched.tsv"
    done = {l.split("\t")[0] for l in log.read_text().splitlines()} if log.exists() else set()
    today = datetime.date.today().isoformat()
    new = 0
    for rel in list_pdfs():
        name = rel.rsplit("/", 1)[1]
        if not WANT.search(name) or name in done: continue
        url = "https://fada.in/" + urllib.parse.quote(rel)
        data = get(url)
        if not data.startswith(b"%PDF"):
            print("not a PDF, skipped:", name); continue
        (CACHE / "pdf" / name).write_bytes(data)
        with log.open("a") as f: f.write(f"{name}\t{url}\t{today}\n")
        new += 1; time.sleep(1)
    print(new, "new PDFs in", CACHE / "pdf")


if __name__ == "__main__":
    main()
