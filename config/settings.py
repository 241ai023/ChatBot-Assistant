PAGE_TITLE = "Shafan’s Chat Bot"
HOST = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen3.5:0.8b"
CLOUD = "nemotron-3-ultra:cloud"
SEARCH = "Search only"
DEFAULT_SYSTEM_PROMPT = (
    "You are Shafan's assistant. Be clear and precise. Admit uncertainty."
)
SAMPLE = """# Evaluation notes
Accuracy measures the share of all predictions that are correct. With rare events, high accuracy can hide missed cases.

Precision measures how many predicted positives are correct. For example, if 8 of 10 flagged emails are spam, precision is 80%.

Recall measures how many actual positives were found. If a filter finds 8 out of 20 spam emails, recall is 40%.

Overfitting happens when a model learns training noise. A large gap between training and validation performance can be a warning sign. Try simpler models, regularization or more representative data.

Data leakage happens when training uses information unavailable at prediction time. Split before fitting preprocessing steps and keep the test set untouched until final evaluation."""
