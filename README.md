# BrandWatch
Early warning for impersonation scams. Independent student concept inspired by UBS's public fraud alert; not affiliated.

## Features
- Machine learning model (TF-IDF and logistic regression) trained on the public UCI SMS Spam Collection plus 48 hand-written finance examples
- Model report page: accuracy, precision, recall and confusion matrix on unseen messages
- Shows which words made the model suspicious
- Scores a suspicious message from 0 to 100 with a risk level and reasons
- Catches urgency, OTP and KYC requests, fake money asks, short links, IP links and lookalike domains
- Generates lookalike domains, checks DNS and registration age, and rates each one
- Downloadable report, tests run automatically on GitHub
- Security-console design: risk gauge, highlighted message, domain cards

## Run
`pip install -r requirements.txt` then `streamlit run app.py`. Tests: `python test_core.py`

## Limits
Rule-based and mostly English. Similar domains are not proof of fraud. Registration age comes from a public service and may be missing.

## Data
Public data: Almeida and Hidalgo, SMS Spam Collection (UCI). It is general spam, so results do not prove it catches every bank scam.
