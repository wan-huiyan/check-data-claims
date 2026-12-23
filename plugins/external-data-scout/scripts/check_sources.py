#!/usr/bin/env python3
"""Test claims about data sources against the live address. Standard library only.

Input is a CSV with the columns id, claim, url, check, expect:

  check   what passes                                    expect
  page    a web page is there                            -
  field   a JSON key path or CSV column is there         daily.temperature_2m_max
  value   a JSON key path holds this value               description.cdid=EAFU
  title   the page or JSON title contains the text       construction

For a FRED series id, write fred:SERIESID as the url.

    python3 check_sources.py claims.csv --out evidence/

Writes one evidence file per claim (status, final address, SHA-256 and a short
excerpt) and a results table. The full responses go to <out>/bodies/, which
ignores itself in git: they can hold other people's content and personal details.
--no-bodies turns that off.

Verdicts: PASS, FAIL (the source says otherwise or the address does not exist),
CANNOT CHECK (blocked, rate limited, down, or not readable).
Exit codes: 0 all passed, 1 something failed, 2 something could not be checked.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import html
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PASS, FAIL, CANNOT = "PASS", "FAIL", "CANNOT CHECK"
CHECKS = ("page", "field", "value", "title")
MAX_BYTES = 10_000_000
USER_AGENT = "source-check/2.0"
SECRET = re.compile(r"(?i)([?&][^=&#]*(?:key|token|secret|password|pwd|sig|auth|appid)[^=&#]*=)([^&#\s\"'\\]+)")
BLOCKED_PAGE = re.compile(r"(?i)just a moment|access denied|captcha|are you (a )?human|attention required")
NEEDS_KEY = re.compile(r"(?i)api[_ -]?key|unauthori|authenticat|credential|access token")


def redact(text: str, secrets: tuple = ()) -> str:
    """Keep keys and tokens out of anything that is saved or printed.

    secrets holds the values sent in the address: some sources repeat them in the reply.
    """
    for value in secrets:
        text = text.replace(value, "REDACTED")
    return SECRET.sub(r"\1REDACTED", text)


def secrets_in(url: str) -> tuple:
    # Very short values would blank out ordinary text.
    sent = {m.group(2) for m in SECRET.finditer(url)}
    sent |= {urllib.parse.unquote(v) for v in sent}
    return tuple(sorted((v for v in sent if len(v) >= 6), key=len, reverse=True))


def resolve(url: str, check: str) -> str:
    if url.lower().startswith("fred:"):
        series = urllib.parse.quote(url[5:].strip())
        if check in ("title", "page"):
            return f"https://fred.stlouisfed.org/series/{series}"
        return f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("url must start with http://, https:// or fred:")
    return url


def fetch(url: str, timeout: float) -> dict:
    # Say who is asking. Some sources refuse Python's default User-Agent.
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, final, headers, body = resp.status, resp.url, resp.headers, resp.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        status, final, headers, body = exc.code, exc.url, exc.headers, exc.read(MAX_BYTES)
    return {
        "status": status,
        "final_url": final,
        "content_type": (headers.get("Content-Type") or "").split(";")[0].strip().lower(),
        "body": body,
    }


# ---------- reading the response ----------

def as_json(text: str):
    try:
        return True, json.loads(text)
    except ValueError:
        return False, None


def lookup(data, path: str):
    """Follow a dotted path. A list is read through its first item."""
    for part in path.split("."):
        while isinstance(data, list) and data and not part.isdigit():
            data = data[0]
        if isinstance(data, list) and part.isdigit() and int(part) < len(data):
            data = data[int(part)]
        elif isinstance(data, dict) and part in data:
            data = data[part]
        else:
            return False, None
    return True, data


def titles(data) -> list[str]:
    found = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "title" and isinstance(value, str):
                found.append(value)
            found += titles(value)
    elif isinstance(data, list):
        for item in data[:200]:
            found += titles(item)
    return found


def html_title(text: str) -> str:
    match = re.search(r"(?is)<title[^>]*>(.*?)</title>", text)
    return " ".join(html.unescape(match.group(1)).split()) if match else ""


def same_value(got, want: str) -> bool:
    """JSON true, null and 1.5 may be written as JSON writes them or as Python does."""
    if isinstance(got, str):
        return got.strip() == want
    return want in (str(got), json.dumps(got, ensure_ascii=False))


def sent_elsewhere(url: str, final: str) -> str:
    """A dead page often redirects to the home page or a login, with status 200."""
    was, now = urllib.parse.urlsplit(url).path, urllib.parse.urlsplit(final).path
    if was.strip("/") and not now.strip("/"):
        return "sent to the home page, so the page may be gone"
    login = r"(?i)/(log-?in|sign-?in|sso)\b"
    if re.search(login, now) and not re.search(login, was):
        return "sent to a login page"
    return ""


def judge(check: str, expect: str, resp: dict) -> tuple[str, str, str]:
    """Return (verdict, reason, excerpt)."""
    status, body = resp["status"], resp["body"]
    text = body[:MAX_BYTES].decode("utf-8-sig", "replace")
    start = " ".join(text[:200].split())
    is_html = "html" in resp["content_type"] or text.lstrip()[:15].lower().startswith(("<!doctype html", "<html"))
    title = html_title(text) if is_html else ""

    if status in (404, 410):
        return FAIL, f"HTTP {status}: nothing at this address", title or start
    if status in (401, 403, 407, 429) or status >= 500:
        return CANNOT, f"HTTP {status}: blocked, limited or down", title or start
    if status == 400:
        if NEEDS_KEY.search(text[:2000]):
            return CANNOT, "HTTP 400: the source wants a key or a login", start
        return FAIL, "HTTP 400: the source rejects this request", start
    if not 200 <= status < 300:
        return CANNOT, f"HTTP {status}", title or start
    if not text.strip():
        return CANNOT, f"HTTP {status} with an empty body", ""
    if len(body) > MAX_BYTES:
        return CANNOT, "response is too large to read in full", start
    if is_html and BLOCKED_PAGE.search(title):
        return CANNOT, "the page is a bot check or a block notice", title

    ok_json, data = as_json(text)

    if check == "page":
        if is_html and re.search(r"(?i)not found|\b404\b", title):
            return FAIL, "the page says it was not found", title
        return PASS, f"HTTP {status}", title or start

    if check == "title":
        if ok_json:
            found = titles(data)
        else:
            found = [title] if title else []
        if not found:
            return CANNOT, "the response has no title to read", start
        hit = next((t for t in found if expect.lower() in t.lower()), None)
        if hit:
            return PASS, "title matches", hit[:200]
        return FAIL, f"title does not contain {expect!r}", found[0][:200]

    if is_html:
        return CANNOT, "got a web page, not data", title or start

    if check == "value":
        path, equals, want = expect.partition("=")
        if not equals:
            return CANNOT, "a value check needs path=value in 'expect'", ""
        if not ok_json:
            return CANNOT, "not JSON", start
        present, got = lookup(data, path.strip())
        if not present:
            return FAIL, f"no key {path!r}", "top keys: " + ", ".join(list(data)[:10]) if isinstance(data, dict) else start
        same = same_value(got, want.strip())
        return (PASS if same else FAIL), f"{path} = {str(got)[:100]!r}", f"{path} = {str(got)[:200]}"

    # field
    if ok_json:
        present, got = lookup(data, expect)
        if present:
            return PASS, "key is there", f"{expect} = {json.dumps(got, ensure_ascii=False)[:160]}"
        keys = list(data)[:10] if isinstance(data, dict) else []
        return FAIL, f"no key {expect!r}", "top keys: " + ", ".join(keys)
    if "\0" in text[:5000]:
        return CANNOT, "a binary file, not JSON or CSV", ""
    rows = list(csv.reader(io.StringIO(text[:5000])))
    if len(rows) >= 1 and len(rows[0]) >= 2:
        header = [c.strip() for c in rows[0]]
        excerpt = ",".join(header)[:160] + (" | " + ",".join(rows[1])[:80] if len(rows) > 1 else "")
        if expect in header:
            return PASS, "column is there", excerpt
        return FAIL, f"no column {expect!r}", excerpt
    return CANNOT, "neither JSON nor CSV", start


def save_body(folder: Path, claim_id: str, resp: dict) -> str:
    """Keep the live response, with keys removed. The folder ignores itself in git."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ".gitignore").write_text("*\n")
    kind = resp["content_type"]
    suffix = next((s for s in ("json", "csv", "html") if s in kind), "txt")
    path = folder / f"{claim_id}.{suffix}"
    path.write_bytes(resp["body"])
    return f"{folder.name}/{path.name}"


def run_claim(claim: dict, timeout: float, bodies: Path | None = None) -> dict:
    record = {k: (claim.get(k) or "").strip() for k in ("id", "claim", "url", "check", "expect")}
    record["checked_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw_url = record["url"]
    secrets = secrets_in(raw_url)
    record["url"] = redact(raw_url, secrets)

    def done(verdict, reason, excerpt=""):
        record.update(verdict=verdict, reason=redact(reason, secrets), excerpt=redact(excerpt, secrets))
        return record

    check, expect = record["check"].lower(), record["expect"]
    if check not in CHECKS:
        return done(CANNOT, f"unknown check {check!r}; use one of {', '.join(CHECKS)}")
    if check != "page" and not expect:
        return done(CANNOT, f"a {check} check needs a value in 'expect'")
    try:
        url = resolve(raw_url, check)
        resp = fetch(url, timeout)
    except Exception as exc:  # DNS, TLS, timeout, bad address
        return done(CANNOT, f"request failed: {exc}")
    record.update(
        status=resp["status"],
        final_url=redact(resp["final_url"], secrets),
        content_type=resp["content_type"],
        bytes=len(resp["body"]),
        sha256=hashlib.sha256(resp["body"]).hexdigest(),
    )
    # latin-1 maps every byte to one character and back, so only secrets change.
    clean = {**resp, "body": redact(resp["body"].decode("latin-1"), secrets).encode("latin-1")}
    if bodies:
        record["saved_body"] = save_body(bodies, record["id"], clean)
    try:
        # The verdict comes from the reply as it was sent. The words that are saved come from the
        # redacted copy, unless hiding a value changed what was found; then only the verdict is kept.
        verdict, reason, excerpt = judge(check, expect, resp)
        shown, clean_reason, clean_excerpt = judge(check, expect, clean)
        if shown == verdict:
            reason, excerpt = clean_reason, clean_excerpt
        elif clean["body"] != resp["body"]:
            reason, excerpt = "read before a key-like value was hidden from the saved copy", ""
    except Exception as exc:  # one odd response must not lose the other claims
        return done(CANNOT, f"could not read the response: {exc!r}")
    if verdict == PASS and resp["final_url"] != url:
        elsewhere = sent_elsewhere(url, resp["final_url"]) if check == "page" else ""
        if elsewhere:
            return done(CANNOT, elsewhere, excerpt)
        reason += "; redirected, update the address"
    return done(verdict, reason, excerpt)


def table(records: list[dict]) -> str:
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = ["| Claim | Result | What the source returned |", "|---|---|---|"]
    for r in records:
        seen = r["reason"]
        if r.get("excerpt") and r["verdict"] != PASS:
            seen += f". `{r['excerpt'][:110]}`"
        lines.append(f"| {cell(r['claim'])} | {r['verdict']} | {cell(seen)} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("claims", help="CSV with id, claim, url, check, expect")
    p.add_argument("--out", default="evidence", help="folder for the saved results")
    p.add_argument("--timeout", type=float, default=40)
    p.add_argument("--no-bodies", action="store_true", help="do not keep the full responses")
    args = p.parse_args(argv)

    try:
        with open(args.claims, newline="", encoding="utf-8-sig") as fh:
            claims = list(csv.DictReader(fh))
    except (OSError, csv.Error, UnicodeError) as exc:
        print(f"{CANNOT}  {exc}", file=sys.stderr)
        return 2
    if not claims:
        print(f"{CANNOT}  no claims in {args.claims}", file=sys.stderr)
        return 2
    ids = [(c.get("id") or "").strip() for c in claims]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[A-Za-z0-9_-]+", i) for i in ids):
        print(f"{CANNOT}  every claim needs its own id (letters, digits, - or _)", file=sys.stderr)
        return 2

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for claim in claims:
        record = run_claim(claim, args.timeout, None if args.no_bodies else out / "bodies")
        records.append(record)
        (out / f"{record['id']}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{record['verdict']:<13}{record['id']:<28}{record['reason'][:90]}", flush=True)
    (out / "results.md").write_text(table(records), encoding="utf-8")

    verdicts = [r["verdict"] for r in records]
    print(f"{verdicts.count(PASS)} passed, {verdicts.count(FAIL)} failed, "
          f"{verdicts.count(CANNOT)} could not be checked. Saved in {out}/")
    return 1 if FAIL in verdicts else 2 if CANNOT in verdicts else 0


if __name__ == "__main__":
    sys.exit(main())
