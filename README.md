# 🧠 Fine-Tuning Demo

A Streamlit app that simulates LLM fine-tuning with custom Q&A pairs.

## What it does

| Step | Action |
|------|--------|
| 1 | Add custom question-answer training pairs (manually or via JSON) |
| 2 | "Fine-tune" the model with configurable epochs, learning rate & temperature |
| 3 | Test the model — compare base vs. fine-tuned responses side by side |

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo → select `app.py` → Deploy

## How the simulation works

The app uses **keyword-overlap similarity** (Jaccard index) to match your test prompt against training Q&A pairs. The fine-tuned model returns the best-matching answer; the base model always returns a generic fallback — showing clearly what fine-tuning achieves.
