import csv, io
import streamlit as st
from core import check_message, scan, level
import ml
from ui import gauge_svg, highlight, domain_card, COLORS

st.set_page_config(page_title="BrandWatch", page_icon="🔎", layout="wide")

@st.cache_resource
def get_model():
    try:
        return ml.train()
    except FileNotFoundError:
        return None
model = get_model()
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@600;800&family=Inter&display=swap');
html, body, p, label, li {font-family:'Inter',sans-serif}
h1,h2,h3,h4 {font-family:'Outfit',sans-serif!important}
header[data-testid="stHeader"] {background:transparent}
.topbar {display:flex;align-items:center;gap:14px;padding:6px 0 18px;border-bottom:3px solid #e60000;margin-bottom:22px}
.logo {background:#e60000;color:#fff;font:800 20px Outfit;width:44px;height:44px;border-radius:8px;display:flex;align-items:center;justify-content:center}
.topbar h2 {margin:0;padding:0} .topbar span {color:#666}
mark {background:#ffd9d9;color:#a30000;padding:1px 4px;border-radius:4px;font-weight:600}
.msg {background:#f4f4f4;border-left:4px solid #e60000;padding:14px 16px;border-radius:6px;line-height:1.7}
.reason {display:flex;justify-content:space-between;background:#fff;border:1px solid #e3e3e3;border-radius:8px;padding:10px 14px;margin:6px 0}
.reason b {color:#e60000}
.grid {display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-top:12px}
.card {background:#fff;border:1px solid #e3e3e3;border-top:4px solid #1a1a1a;border-radius:10px;padding:14px;box-shadow:0 1px 4px #0001}
.card h4 {margin:8px 0 4px;word-break:break-all} .card p {color:#555;font-size:14px;margin:0}
.badge {color:#fff;font-weight:700;font-size:12px;padding:3px 10px;border-radius:99px}
.stButton button {border-radius:8px;font-weight:700}
</style>
<div class="topbar"><div class="logo">BW</div><div><h2>BrandWatch</h2>
<span>Impersonation scam console</span></div></div>""", unsafe_allow_html=True)

EXAMPLES = {
    "Scam example": "URGENT: Your UBS KYC expires today. Send your OTP and a small fee to avoid account suspension: http://ubs-secure-login.com or WhatsApp us now.",
    "Genuine-looking example": "Hello, your quarterly statement is ready. Please sign in at https://www.ubs.com/in/en.html to view it.",
}
with st.sidebar:
    st.markdown("### Menu")
    page = st.radio("Go to", ["Check a message", "Scan domains", "Model report", "How it works"], label_visibility="collapsed")
    st.caption("Independent student concept inspired by UBS's public fraud alert. Not affiliated with UBS.")

if page == "Check a message":
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        st.subheader("Suspicious message")
        a, b = st.columns(2)
        for column, name in zip((a, b), EXAMPLES):
            if column.button(name, use_container_width=True):
                st.session_state.text = EXAMPLES[name]
        text = st.text_area("Paste it here", key="text", height=190, label_visibility="collapsed")
        run = st.button("Analyse message", type="primary", use_container_width=True)
    with right:
        st.subheader("Result")
        if run and text.strip():
            score, reasons = check_message(text)
            words = []
            if model:
                prob = ml.predict(model, text)
                words = ml.explain(model, text)
                score = ml.combine(score, prob)
            risk = level(score)
            st.markdown(f'<div style="text-align:center">{gauge_svg(score, risk)}</div>', unsafe_allow_html=True)
            if model:
                st.metric("ML scam probability", f"{prob:.0%}")
                if words:
                    st.markdown("**Words the model found suspicious:** " + " ".join(f"`{w}`" for w in words))
            else:
                st.caption("ML model not loaded. Add data/SMSSpamCollection to enable it.")
            st.markdown("**Warning signs**")
            for points, reason in sorted(reasons, reverse=True):
                st.markdown(f'<div class="reason"><span>{reason}</span><b>+{points}</b></div>', unsafe_allow_html=True)
            if not reasons:
                st.write("No warning signs found.")
            st.session_state.shown = highlight(text)
        else:
            st.info("Paste a message or load an example, then click Analyse.")
    if run and text.strip():
        st.markdown("**What raised the score**")
        st.markdown(f'<div class="msg">{st.session_state.shown}</div>', unsafe_allow_html=True)
        st.caption("A low score does not prove a message is safe. Never share OTPs or passwords, and contact UBS through its official website.")
elif page == "Scan domains":
    st.subheader("Lookalike domain scan")
    st.write("Builds lookalike names for ubs.com, finds the ones that exist and rates them. It never opens the sites.")
    if st.button("Start scan", type="primary"):
        with st.spinner("Checking DNS and registration dates"):
            st.session_state.rows = scan()
    rows = st.session_state.get("rows")
    if rows is not None:
        a, b, c = st.columns(3)
        a.metric("Registered lookalikes", len(rows))
        b.metric("High risk", sum(r["Risk"] == "High" for r in rows))
        c.metric("Registered in last 90 days", sum(r["Age (days)"] is not None and r["Age (days)"] < 90 for r in rows))
        st.markdown('<div class="grid">' + "".join(domain_card(r) for r in rows) + "</div>", unsafe_allow_html=True)
        out = io.StringIO()
        if rows:
            writer = csv.DictWriter(out, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
        st.download_button("Download report", out.getvalue(), "brandwatch_report.csv")
        st.caption("Similar does not mean malicious. Some may belong to UBS or unrelated owners. Verify before reporting, and do not open them.")
elif page == "Model report":
    st.subheader("Model report")
    if not model:
        st.warning("Add data/SMSSpamCollection to train the model.")
    else:
        m = model["metrics"]
        a, b, c, d = st.columns(4)
        a.metric("Accuracy", f"{m['accuracy']:.1%}")
        b.metric("Precision", f"{m['precision']:.1%}")
        c.metric("Recall", f"{m['recall']:.1%}")
        d.metric("F1 score", f"{m['f1']:.1%}")
        st.write(f"Tested on {m['test']} messages the model never saw during training ({m['train']} used for training).")
        st.markdown("**Confusion matrix**")
        st.dataframe({"": ["Actually legitimate", "Actually scam"],
                      "Predicted legitimate": [m["tn"], m["fn"]], "Predicted scam": [m["fp"], m["tp"]]}, hide_index=True)
        st.markdown(f"""
- **Precision:** of the messages flagged as scams, how many really were. Low precision means many false alarms ({m['fp']} here).
- **Recall:** of the real scams, how many were caught. Low recall means scams slip through ({m['fn']} here).
- **Training data:** the public UCI SMS Spam Collection plus 48 finance examples I wrote myself.
- **Limit:** the public data is general spam, so these numbers do not prove it catches every bank-impersonation scam.
""")
else:
    st.subheader("How it works")
    st.markdown("""
0. **ML model:** learns scam wording from thousands of labelled messages and can raise the rule score.
1. **Message check:** looks for scam patterns such as urgency, requests for OTPs or money, short links and fake domains.
2. **Scoring:** every warning sign adds points. 0-29 is Low, 30-59 is Medium and 60+ is High.
3. **Domain scan:** generates lookalike names, checks which exist, and adds risk for recent registration.
4. **Limits:** rule-based, mostly English, and a similar domain is not proof of fraud.
""")
