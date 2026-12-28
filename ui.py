"""Small helpers that build the visual pieces (pure Python, easy to test)."""
import html, re
from core import RULES, is_official

COLORS = {"High": "#e60000", "Medium": "#f5a300", "Low": "#1b9e4b"}

def gauge_svg(score, risk):
    arc = 251.3
    return (f'<svg viewBox="0 0 200 120" width="100%" style="max-width:300px">'
            f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#e6e6e6" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{COLORS[risk]}" stroke-width="16" stroke-linecap="round" '
            f'stroke-dasharray="{arc * score / 100:.1f} {arc}"/>'
            f'<text x="100" y="88" text-anchor="middle" font-size="34" font-weight="800" fill="#1a1a1a">{score}</text>'
            f'<text x="100" y="112" text-anchor="middle" font-size="13" fill="#666">{risk.upper()} RISK</text></svg>')

def highlight(text):
    """Escape the message and mark the words and links that raised the score."""
    safe = html.escape(text)
    for pattern, _, _ in RULES:
        safe = re.sub(pattern, lambda m: f"<mark>{m.group(0)}</mark>", safe, flags=re.I)
    def link(m):
        host = re.sub(r"^(https?://|www\.)", "", m.group(0).lower()).split("/")[0]
        return m.group(0) if is_official(host) else f"<mark>{m.group(0)}</mark>"
    return re.sub(r"(?:https?://|www\.)[^\s<]+", link, safe)

def badge(risk):
    return f'<span class="badge" style="background:{COLORS[risk]}">{risk}</span>'

def domain_card(row):
    age = "unknown" if row["Age (days)"] is None else f'{row["Age (days)"]} days'
    return (f'<div class="card"><div>{badge(row["Risk"])}</div><h4>{html.escape(row["Domain"])}</h4>'
            f'<p>{row["Type"]}<br>Registered: {age}<br>Score: {row["Score"]}</p></div>')
