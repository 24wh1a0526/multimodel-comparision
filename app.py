import streamlit as st
from main import ask, MODELS, PRICES
from openai import APITimeoutError, APIStatusError, APIConnectionError

if "running" not in st.session_state:
    st.session_state.running = False
if "results" not in st.session_state:
    st.session_state.results = []

st.title("Multi-Model Comparison Tool")
st.caption("Ask one question and compare answers, speed, and cost across four LLMs side by side.")

st.divider()

question = st.text_area(
    "Your question",
    placeholder="e.g. What is the capital of France, and why is it historically significant?",
    height=120,
)

if not question:
    st.warning("Type a question above to get started.")

selected_models = st.multiselect(
    "Models to compare",
    options=MODELS,
    default=MODELS,
)

run = st.button(
    "Compare models",
    type="primary",
    disabled=not question or not selected_models or st.session_state.running,
)

# Phase 1: button clicked — mark as running and rerun so the button disables immediately
if run and not st.session_state.running:
    st.session_state.running = True
    st.session_state.results = []
    st.rerun()

# Phase 2: running — do the work, then clear the flag and rerun to show results
if st.session_state.running:
    results = []
    with st.spinner("Querying models…"):
        for model in selected_models:
            try:
                answer, latency, input_toks, output_toks, cost = ask(question, model)
                results.append({
                    "model": model,
                    "answer": answer,
                    "latency": latency,
                    "input_toks": input_toks,
                    "output_toks": output_toks,
                    "cost": cost,
                    "error": None,
                })
            except APITimeoutError:
                results.append({"model": model, "error": "Request timed out."})
            except APIStatusError as e:
                results.append({"model": model, "error": f"HTTP {e.status_code}: {e.message}"})
            except APIConnectionError as e:
                results.append({"model": model, "error": f"Connection error: {e}"})
    st.session_state.results = results
    st.session_state.running = False
    st.rerun()

# Phase 3: show results from the last completed run
if st.session_state.results:
    st.divider()
    cols = st.columns(len(st.session_state.results))
    for col, r in zip(cols, st.session_state.results):
        with col:
            st.subheader(r["model"])
            if r.get("error"):
                st.error(r["error"])
            else:
                st.metric("Latency", f"{r['latency']:.2f}s")
                st.metric("Cost (USD)", f"${r['cost']:.6f}")
                st.markdown(r["answer"])
    st.caption("* Prices are illustrative estimates based on published per-million-token rates and may not reflect current OpenRouter pricing.")
