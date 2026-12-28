# BrandWatch

**Live demo:** https://brandwatch-jfv9zqlgkyy6th6vekw3qm.streamlit.app/

Early warning for impersonation scams. Independent student concept inspired by UBS's public fraud alert; not affiliated with UBS.

## Features
- Machine learning model (TF-IDF and logistic regression) trained on the public UCI SMS Spam Collection plus 48 hand-written finance examples
- Model report page: accuracy, precision, recall and confusion matrix on messages the model never saw
- Shows which words made the model suspicious
- Rule-based scoring for urgency, OTP or KYC requests, money asks, account threats, short links, IP links and lookalike domains
- Final score combines both: the ML can raise the rule score but never lower it
- Lookalike domain scan with DNS and registration-age checks, shown as risk cards
- Downloadable report, and automatic tests on GitHub

## Results
On 1,125 unseen test messages: accuracy 98.1%, precision 94.0%, recall 92.2%, F1 93.1%.

## Run
`pip install -r requirements.txt` then `streamlit run app.py`
Tests: `python test_core.py`

## Known limitations
- Trained mostly on English SMS spam, so it is weaker on Hinglish. Rules cover some Hinglish phrases.
- Genuine security warnings such as "never share your OTP" can be flagged as medium risk. This is intentional, because scammers copy that wording.
- 48 of the training messages were written by me, so results on real bank scams are not proven.
- A similar domain is not proof of fraud. Registration age comes from a public service and may be missing.

## Data
Almeida and Hidalgo, SMS Spam Collection (UCI Machine Learning Repository). It is general spam.
