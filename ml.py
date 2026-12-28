"""The machine learning part: learns spam wording from examples."""
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent / "data" / "SMSSpamCollection"
# Small hand-written set so the model also sees bank and investment scams (True = scam).
EXTRA = [(True, t) for t in [
    "URGENT: Your UBS account will be blocked today. Send your OTP to verify.",
    "Dear customer your KYC has expired. Update now at http://ubs-kyc-update.com or account closed.",
    "Guaranteed 30% monthly returns. Join our investment group on WhatsApp today.",
    "Pay a small processing fee to release your inheritance funds immediately.",
    "Your bank account is suspended. Click the link and enter your password and PIN.",
    "Share your CVV and card number to avoid penalty. Act now.",
    "Congratulations, you won a prize. Transfer 5000 rupees fee to claim.",
    "Wealth manager here. Double your money risk free, send deposit to this account.",
    "Your net banking will be disabled in 24 hours. Verify Aadhaar and PAN at this link.",
    "Final notice: confirm your login details or your investment account will be closed.",
    "Dear client, a payment of 49000 is pending. Send OTP to cancel it urgently.",
    "Earn assured returns by trading with our expert. Message us on Telegram now.",
    "Your UBS wealth portal password expires today. Reset here: http://ubs-login-secure.net",
    "Turant apna OTP bhejein warna aapka khata band ho jayega.",
    "Aapka KYC update nahi hua. Aaj hi link par click karein aur bank details dalein.",
    "Limited offer: invest 10000 and receive 50000 guaranteed in one week.",
    "Security alert: unusual login detected. Confirm your PIN at bit.ly/secure-bank now.",
    "You are selected for a private investment scheme. Deposit the fee to activate.",
    "Your debit card is blocked. Call this number and share the OTP you receive.",
    "Tax refund pending. Provide bank details and pay a clearance fee today.",
    "Customer care here. Install this app so we can fix your account urgently.",
    "Bank officer notice: your loan is approved, pay the insurance fee first.",
    "Immediate action required: verify your identity or lose access to your funds.",
    "Crypto giveaway from UBS. Send 0.1 BTC and receive 1 BTC back.",
]] + [(False, t) for t in [
    "Your quarterly statement is ready. Sign in to the official website to view it.",
    "Reminder: your meeting with the advisor is tomorrow at 11 am.",
    "Thanks for your payment. Your receipt number is 48213.",
    "Your appointment has been confirmed for Monday at 4 pm.",
    "Happy birthday! Wishing you a wonderful year ahead.",
    "Can you send me the report by the evening? Thanks.",
    "The market closed slightly higher today according to the daily summary.",
    "Your cab will arrive in 5 minutes. Driver name is Ravi.",
    "Dinner at 8 tonight? Let me know if you can make it.",
    "Your parcel was delivered to the front desk this morning.",
    "Please find the agenda attached for the team meeting.",
    "Your monthly credit card statement has been generated. No action is needed.",
    "Reminder: never share your OTP with anyone, including bank staff.",
    "The office will be closed on Friday for the holiday.",
    "Your flight is on time. Boarding starts at 6.30 pm at gate 12.",
    "I reached home safely. Call you tomorrow.",
    "Class notes for chapter 5 are uploaded on the portal.",
    "Your electricity bill for this month is 1240 rupees, due on the 15th.",
    "Thank you for visiting our branch. We hope you had a good experience.",
    "Lunch is ready. Come downstairs when you are free.",
    "Your interview is scheduled for Wednesday at 10 am. Please bring your resume.",
    "The invoice for last month has been sent to your email.",
    "Your subscription renews next week. Manage it from your account settings.",
    "Congratulations on your new job! Let's celebrate this weekend.",
]]

def load_rows():
    rows = []
    for line in DATA.read_text(encoding="utf-8", errors="ignore").splitlines():
        label, _, text = line.partition("\t")
        if label in ("ham", "spam") and text:
            rows.append((label == "spam", text))
    return rows + EXTRA

def train_on(rows, seed=42):
    texts, labels = [t for _, t in rows], [int(l) for l, _ in rows]
    x_train, x_test, y_train, y_test = train_test_split(texts, labels, test_size=0.2, stratify=labels, random_state=seed)
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    clf = LogisticRegression(class_weight="balanced", max_iter=1000)
    clf.fit(vec.fit_transform(x_train), y_train)
    pred = clf.predict(vec.transform(x_test))
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    metrics = {"accuracy": accuracy_score(y_test, pred), "precision": precision_score(y_test, pred),
               "recall": recall_score(y_test, pred), "f1": f1_score(y_test, pred),
               "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
               "train": len(x_train), "test": len(x_test)}
    return {"vec": vec, "clf": clf, "metrics": metrics}

def train():
    return train_on(load_rows())

def predict(model, text):
    return float(model["clf"].predict_proba(model["vec"].transform([text]))[0][1])

def explain(model, text, n=6):
    """Words in this message that pushed the scam probability up the most."""
    x = model["vec"].transform([text])
    names = model["vec"].get_feature_names_out()
    contrib = x.multiply(model["clf"].coef_[0]).tocoo()
    pairs = sorted(((names[j], v) for j, v in zip(contrib.col, contrib.data) if v > 0), key=lambda p: -p[1])
    return [w for w, _ in pairs[:n]]

def combine(rule_score, prob):
    """ML can raise the rule score but never lower it."""
    return min(100, max(rule_score, round((rule_score + prob * 100) / 2)))
