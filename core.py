"""BrandWatch logic: score suspicious messages and rate lookalike domains."""
import re, socket, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from difflib import SequenceMatcher

BRAND, OFFICIAL = "ubs", "ubs.com"
RULES = [  # (pattern, points, reason)
    (r"urgent|immediately|within 24 hours|last chance|turant|aaj hi", 20, "Creates urgency"),
    (r"guaranteed|double your|high returns?|assured returns?|risk[- ]free", 25, "Promises unrealistic returns"),
    (r"\botp\b|password|\bpin\b|\bcvv\b|\bkyc\b|bank details|aadhaar", 30, "Asks for sensitive data"),
    (r"transfer|payment|deposit|\bfee\b|processing charge", 20, "Asks for money"),
    (r"whatsapp|telegram", 15, "Moves you to a chat app"),
    (r"account (will be )?(blocked|suspended|closed)|khata band", 20, "Threatens your account"),
]
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "is.gd"}

def is_official(host):
    return host == OFFICIAL or host.endswith("." + OFFICIAL)

def level(score):
    return "High" if score >= 60 else "Medium" if score >= 30 else "Low"

def check_message(text):
    """Returns (score, reasons); every reason is (points, text)."""
    low, score, reasons = text.lower(), 0, []
    for pattern, points, reason in RULES:
        if re.search(pattern, low):
            score += points
            reasons.append((points, reason))
    for host in {h.strip(".") for h in re.findall(r"(?:https?://|www\.|@|\b)((?:[a-z0-9-]+\.)+[a-z]{2,}|\d+(?:\.\d+){3})", low)}:
        if is_official(host):
            continue
        root = ".".join(host.split(".")[-2:])
        name = root.split(".")[0]
        if host in SHORTENERS:
            score += 15; reasons.append((15, f"Shortened link hides the real site: {host}"))
        elif re.fullmatch(r"\d+(\.\d+){3}", host):
            score += 30; reasons.append((30, f"Link goes to a raw IP address: {host}"))
        elif BRAND in host or SequenceMatcher(None, name, BRAND).ratio() >= 0.75:
            score += 40; reasons.append((40, f"Lookalike domain: {host}"))
    return min(score, 100), reasons

def variants(extra=("secure", "login", "support", "invest", "india", "wealth", "kyc")):
    out = {}
    for k in extra:
        for d in (f"{BRAND}-{k}.com", f"{BRAND}{k}.com", f"{k}-{BRAND}.com"):
            out[d] = "keyword"
    for tld in ("co", "net", "org", "in", "info", "online", "xyz"):
        out[f"{BRAND}.{tld}"] = "other ending"
    for i, c in enumerate(BRAND):
        out[BRAND[:i] + c + BRAND[i:] + ".com"] = "typo"
    out[f"{BRAND}.com.in"] = "other ending"
    out.pop(OFFICIAL, None)
    return out

def lookup(domain):
    """DNS check plus registration date from the public RDAP service. Never visits the site."""
    info = {"domain": domain, "live": False, "age_days": None}
    try:
        socket.gethostbyname(domain); info["live"] = True
    except (OSError, UnicodeError):
        return info
    try:
        with urllib.request.urlopen(f"https://rdap.org/domain/{domain}", timeout=6) as r:
            for e in json.load(r).get("events", []):
                if e.get("eventAction") == "registration":
                    when = datetime.fromisoformat(e["eventDate"].replace("Z", "+00:00"))
                    info["age_days"] = (datetime.now(timezone.utc) - when).days
    except Exception:
        pass
    return info

def rate(kind, info):
    score = {"keyword": 30, "typo": 20}.get(kind, 10)
    if info["live"]:
        score += 30
    age = info["age_days"]
    if age is not None:
        score += 40 if age < 90 else 15 if age < 365 else 0
    return min(score, 100)

def scan():
    found = variants()
    with ThreadPoolExecutor(8) as pool:
        infos = list(pool.map(lookup, found))
    rows = [{"Risk": level(rate(found[i["domain"]], i)), "Score": rate(found[i["domain"]], i),
             "Domain": i["domain"], "Type": found[i["domain"]],
             "Age (days)": i["age_days"]} for i in infos if i["live"]]
    return sorted(rows, key=lambda r: -r["Score"])
