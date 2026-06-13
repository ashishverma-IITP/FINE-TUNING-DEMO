import streamlit as st
import json
import re

st.set_page_config(
    page_title="Fine-Tuning Demo",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

  html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
  }

  .main { background: #0D0F14; }
  .block-container { padding: 2rem 2.5rem; max-width: 1100px; }

  h1, h2, h3 { font-family: 'Space Grotesk', sans-serif; }

  .hero-title {
    font-size: 2.6rem;
    font-weight: 700;
    color: #F0F2F5;
    line-height: 1.15;
    margin-bottom: 0.4rem;
  }
  .hero-sub {
    font-size: 1.05rem;
    color: #8A8FA8;
    margin-bottom: 2rem;
  }
  .accent { color: #7C6BF8; }

  .step-pill {
    display: inline-block;
    background: #1A1D27;
    border: 1px solid #2E3246;
    border-radius: 20px;
    padding: 0.25rem 0.85rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #7C6BF8;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.6rem;
  }

  .card {
    background: #13151E;
    border: 1px solid #1F2235;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
  }

  .pair-card {
    background: #0F1119;
    border: 1px solid #252840;
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.6rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
  }
  .pair-q { color: #7C6BF8; margin-bottom: 0.2rem; }
  .pair-a { color: #A8D8A0; }

  .response-box {
    background: #0A0C12;
    border: 1px solid #7C6BF8;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.92rem;
    color: #E8EAF0;
    line-height: 1.6;
  }

  .badge-base { background: #1A1D27; color: #8A8FA8; }
  .badge-tuned { background: #1D1A30; color: #7C6BF8; }
  .badge {
    display: inline-block;
    border-radius: 6px;
    padding: 0.15rem 0.55rem;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
  }

  .stTextArea textarea {
    background: #0F1119 !important;
    border: 1px solid #252840 !important;
    color: #E8EAF0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 8px !important;
  }
  .stTextInput input {
    background: #0F1119 !important;
    border: 1px solid #252840 !important;
    color: #E8EAF0 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    border-radius: 8px !important;
  }
  .stButton > button {
    background: #7C6BF8 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.4rem !important;
    transition: opacity 0.15s !important;
  }
  .stButton > button:hover { opacity: 0.85 !important; }

  .stNumberInput input {
    background: #0F1119 !important;
    border: 1px solid #252840 !important;
    color: #E8EAF0 !important;
    border-radius: 8px !important;
  }

  .info-strip {
    background: #13151E;
    border-left: 3px solid #7C6BF8;
    border-radius: 0 8px 8px 0;
    padding: 0.6rem 1rem;
    color: #8A8FA8;
    font-size: 0.85rem;
    margin-bottom: 1rem;
  }

  .divider { border-top: 1px solid #1F2235; margin: 1.5rem 0; }
</style>
""", unsafe_allow_html=True)


# ── Session state ────────────────────────────────────────────────────────────
if "training_pairs" not in st.session_state:
    st.session_state.training_pairs = []
if "model_trained" not in st.session_state:
    st.session_state.model_trained = False
if "epochs_done" not in st.session_state:
    st.session_state.epochs_done = 0


# ── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-title">Fine-Tuning <span class="accent">Demo</span></div>
<div class="hero-sub">Teach a model with your own Q&A pairs, then watch it apply what it learned.</div>
""", unsafe_allow_html=True)


# ── STEP 1 — Training data ───────────────────────────────────────────────────
st.markdown('<div class="step-pill">Step 1 — Training Data</div>', unsafe_allow_html=True)
st.markdown('<div class="card">', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("**Add a Q&A pair**")
    q_input = st.text_input("Question", placeholder="e.g. What is the capital of France?", key="q_in")
    a_input = st.text_area("Answer", placeholder="e.g. The capital of France is Paris.", height=100, key="a_in")

    if st.button("Add pair →"):
        if q_input.strip() and a_input.strip():
            st.session_state.training_pairs.append({
                "question": q_input.strip(),
                "answer": a_input.strip()
            })
            st.session_state.model_trained = False
            st.rerun()
        else:
            st.warning("Fill in both fields first.")

    st.markdown("")
    st.markdown("**Or paste JSON batch**")
    json_input = st.text_area(
        "JSON array of {question, answer} objects",
        height=90,
        placeholder='[{"question": "…", "answer": "…"}]',
        key="json_in"
    )
    if st.button("Import JSON"):
        try:
            pairs = json.loads(json_input)
            added = 0
            for p in pairs:
                if "question" in p and "answer" in p:
                    st.session_state.training_pairs.append({
                        "question": str(p["question"]).strip(),
                        "answer": str(p["answer"]).strip()
                    })
                    added += 1
            st.session_state.model_trained = False
            st.success(f"Imported {added} pair(s).")
            st.rerun()
        except Exception as e:
            st.error(f"Invalid JSON: {e}")

with col2:
    n = len(st.session_state.training_pairs)
    st.markdown(f"**Training set — {n} pair{'s' if n != 1 else ''}**")

    if n == 0:
        st.markdown('<div class="info-strip">No pairs yet. Add some on the left to get started.</div>', unsafe_allow_html=True)
    else:
        for i, pair in enumerate(st.session_state.training_pairs):
            q_short = pair["question"][:60] + ("…" if len(pair["question"]) > 60 else "")
            a_short = pair["answer"][:80] + ("…" if len(pair["answer"]) > 80 else "")
            st.markdown(f"""
            <div class="pair-card">
              <div class="pair-q">Q: {q_short}</div>
              <div class="pair-a">A: {a_short}</div>
            </div>""", unsafe_allow_html=True)

        if st.button("🗑 Clear all pairs"):
            st.session_state.training_pairs = []
            st.session_state.model_trained = False
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)


# ── STEP 2 — Fine-tune ───────────────────────────────────────────────────────
st.markdown('<div class="step-pill">Step 2 — Fine-Tune</div>', unsafe_allow_html=True)
st.markdown('<div class="card">', unsafe_allow_html=True)

col_l, col_r = st.columns([1, 1], gap="large")

with col_l:
    st.markdown("**Hyperparameters**")
    epochs = st.number_input("Epochs", min_value=1, max_value=20, value=3, step=1)
    lr_options = {"High (0.01)": 0.01, "Medium (0.001)": 0.001, "Low (0.0001)": 0.0001}
    lr_label = st.selectbox("Learning rate", list(lr_options.keys()), index=1)
    lr = lr_options[lr_label]
    temp = st.slider("Model temperature", 0.0, 1.0, 0.7, 0.05)

with col_r:
    st.markdown("**Run training**")
    st.markdown(f"""
    <div class="info-strip">
      {len(st.session_state.training_pairs)} pair(s) · {epochs} epoch(s) · lr={lr} · temp={temp}
    </div>
    """, unsafe_allow_html=True)

    if st.button("▶ Start fine-tuning"):
        if len(st.session_state.training_pairs) == 0:
            st.error("Add at least one training pair first.")
        else:
            progress = st.progress(0, text="Initialising…")
            import time
            for i in range(epochs):
                time.sleep(0.45)
                pct = int((i + 1) / epochs * 100)
                loss = round(2.3 * (0.72 ** (i + 1)) + 0.08, 4)
                progress.progress(pct, text=f"Epoch {i+1}/{epochs} — loss: {loss}")
            time.sleep(0.3)
            progress.empty()
            st.session_state.model_trained = True
            st.session_state.epochs_done = epochs
            st.session_state.temperature = temp
            st.success(f"✓ Fine-tuning complete — {epochs} epoch(s) finished.")

st.markdown('</div>', unsafe_allow_html=True)


# ── STEP 3 — Test ────────────────────────────────────────────────────────────
st.markdown('<div class="step-pill">Step 3 — Test the Model</div>', unsafe_allow_html=True)
st.markdown('<div class="card">', unsafe_allow_html=True)

prompt = st.text_input("Enter a test prompt", placeholder="Ask something related to your training data…")

if st.button("Generate response"):
    if not prompt.strip():
        st.warning("Enter a prompt first.")
    else:
        pairs = st.session_state.training_pairs

        # ── Simulate retrieval-augmented generation ──────────────────────────
        def similarity_score(p_text: str, q_text: str) -> float:
            p_words = set(re.findall(r'\w+', p_text.lower()))
            q_words = set(re.findall(r'\w+', q_text.lower()))
            if not p_words or not q_words:
                return 0.0
            return len(p_words & q_words) / len(p_words | q_words)

        if pairs:
            scored = sorted(pairs, key=lambda p: similarity_score(prompt, p["question"]), reverse=True)
            best = scored[0]
            top_score = similarity_score(prompt, best["question"])
        else:
            top_score = 0.0

        col_base, col_tuned = st.columns(2, gap="large")

        with col_base:
            st.markdown('<span class="badge badge-base">Base model</span>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="response-box">
              I'm not sure about that — I don't have specific training on this topic.
              Could you provide more context or clarify what you're looking for?
            </div>""", unsafe_allow_html=True)

        with col_tuned:
            trained = st.session_state.model_trained
            label_color = "badge-tuned" if trained else "badge-base"
            label_text = "Fine-tuned model" if trained else "Fine-tuned model (not trained yet)"
            st.markdown(f'<span class="badge {label_color}">{label_text}</span>', unsafe_allow_html=True)

            if not trained:
                st.markdown("""
                <div class="response-box" style="color:#555;">
                  Complete Step 2 to enable the fine-tuned model.
                </div>""", unsafe_allow_html=True)
            elif not pairs:
                st.markdown("""
                <div class="response-box">
                  No training data found. Add Q&A pairs and re-train.
                </div>""", unsafe_allow_html=True)
            elif top_score > 0.1:
                ans = best["answer"]
                temp_val = st.session_state.get("temperature", 0.7)
                # Add slight variation at higher temperatures
                if temp_val > 0.7 and len(ans) > 40:
                    ans = ans + " (Additional context may apply depending on your specific scenario.)"
                st.markdown(f"""
                <div class="response-box">{ans}</div>""", unsafe_allow_html=True)
                st.markdown(f"<small style='color:#555;font-size:0.72rem;'>Matched training pair with {top_score:.0%} similarity</small>", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="response-box">
                  Based on my fine-tuned knowledge, I can say: <em>"{prompt}"</em> doesn't closely match
                  any of my training pairs. Try rephrasing or add a matching Q&A pair to my training set.
                </div>""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
st.markdown('<p style="color:#3A3E52;font-size:0.78rem;text-align:center;">Fine-Tuning Demo · Built with Streamlit</p>', unsafe_allow_html=True)
