from core import check_message, variants, rate, level, is_official
assert "ubs-login.com" in variants() and "ubs.com" not in variants()
assert check_message("URGENT: send your OTP at http://ubs-secure.com")[0] >= 80
assert check_message("Mail from help@ubs.com about our meeting")[0] == 0
assert check_message("visit https://ubs.com.evil.net")[0] >= 40
assert check_message("pay at http://192.168.4.5/login")[0] >= 30
assert check_message("Your account will be blocked, click bit.ly/x")[0] >= 35
assert is_official("wealth.ubs.com") and not is_official("ubs.com.evil.net")
assert rate("keyword", {"live": True, "age_days": 10}) == 100
assert rate("other ending", {"live": False, "age_days": None}) == 10
assert level(65) == "High" and level(35) == "Medium" and level(5) == "Low"
print("All tests passed")
from ui import highlight, gauge_svg, domain_card
assert "<mark>" in highlight("URGENT send OTP http://ubs-login.com")
assert "<mark>https://www.ubs.com" not in highlight("see https://www.ubs.com/in")
assert "&lt;script&gt;" in highlight("<script>")
assert "HIGH RISK" in gauge_svg(80, "High")
assert "unknown" in domain_card({"Risk": "Low", "Domain": "a.com", "Type": "typo", "Age (days)": None, "Score": 1})
print("UI helpers ok")
import ml
model = ml.train_on(ml.EXTRA)
assert ml.predict(model, "URGENT send your OTP now or account blocked") > ml.predict(model, "Dinner at 8 tonight? Let me know.")
assert isinstance(ml.explain(model, "send your OTP now"), list)
assert ml.combine(80, 0.1) == 80 and ml.combine(0, 0.9) == 45 and ml.combine(90, 1.0) == 95
assert model["metrics"]["test"] > 0
print("ML ok")
