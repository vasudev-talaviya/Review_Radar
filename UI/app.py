import importlib
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import streamlit as st

import src.config
import src.prompts
import src.llm.client
import src.llm.chain
import src.data_loader
import src.services.insights
import src.services.pdf_export
import main as pipeline_main

for mod in (
    src.config,
    src.prompts,
    src.llm.client,
    src.llm.chain,
    src.data_loader,
    src.services.insights,
    src.services.pdf_export,
    pipeline_main,
):
    importlib.reload(mod)

from main import run_analysis
from src.config import DEFAULT_REPLY_TONE, OUTPUT_PATH, REPLY_TONES
from src.services.insights import ask_reviews
from src.services.pdf_export import build_summary_pdf
from UI.theme import apply_theme, bottom_navbar, sentiment_chart, theme_toggle

PAGES = ["Charts", "Reviews", "Top 5", "Summary", "Replies", "Ask"]


def load_saved_report():
    if not OUTPUT_PATH.exists():
        return None
    with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def show_suspicious_toasts(report):
    flagged = [
        rec for rec in report.get("records", [])
        if (rec.get("ai_classification") or {}).get("is_suspicious")
    ]
    if not flagged:
        return

    key = f"{report['summary'].get('total_classified')}-{len(flagged)}"
    if st.session_state.get("toast_key") == key:
        return

    for rec in flagged[:5]:
        reason = rec["ai_classification"].get("suspicious_reason") or "Flagged as suspicious"
        st.toast(f"Suspicious review #{rec['ai_row_id']}: {reason}", icon="⚠️")

    st.session_state["toast_key"] = key


def show_header():
    left, right = st.columns([11, 1], vertical_alignment="center")
    with left:
        st.markdown(
            '<div class="rr-brand">'
            '<span class="rr-logo">R</span>'
            '<span class="rr-title">ReviewRadar<span class="rr-dot">.</span></span>'
            '</div>',
            unsafe_allow_html=True,
        )
    with right:
        return theme_toggle()


def show_upload():
    with st.expander("Upload CSV", expanded=False):
        col1, col2 = st.columns([2, 1])
        with col1:
            uploaded = st.file_uploader("CSV", type=["csv"], label_visibility="collapsed")
        with col2:
            tone = st.selectbox(
                "Tone",
                REPLY_TONES,
                index=REPLY_TONES.index(DEFAULT_REPLY_TONE),
                label_visibility="collapsed",
            )

        if st.button("Analyze", type="primary", disabled=uploaded is None):
            with st.spinner("Analyzing..."):
                st.session_state["report"] = run_analysis(uploaded, tone)
                st.session_state["toast_key"] = None
                st.session_state["chat"] = []
            st.rerun()


def show_overview(report, mode):
    summary = report["summary"]
    sentiment = summary.get("sentiment_distribution", {})

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Reviews", summary.get("total_classified", 0))
    c2.metric("Positive", sentiment.get("Positive", 0))
    c3.metric("Negative", sentiment.get("Negative", 0))
    c4.metric("Suspicious", summary.get("total_suspicious", 0))

    st.write("")
    with st.container(border=True):
        st.subheader("Sentiment")
        if sentiment:
            sentiment_chart(sentiment, mode)


def show_top5(report):
    grouped = report.get("grouped_insights") or {}

    left, right = st.columns(2)
    with left:
        st.subheader("Top 5 Complaints")
        for item in grouped.get("top_5_complaints", []):
            with st.container(border=True):
                st.markdown(f"**{item['theme']}** · {item['count']}")
                st.caption(item["description"])

    with right:
        st.subheader("Top 5 Praises")
        for item in grouped.get("top_5_praises", []):
            with st.container(border=True):
                st.markdown(f"**{item['theme']}** · {item['count']}")
                st.caption(item["description"])


def show_summary(report):
    left, right = st.columns([4, 1], vertical_alignment="center")
    with left:
        st.subheader("Action Summary")
    with right:
        st.download_button(
            "Download PDF",
            data=build_summary_pdf(report),
            file_name="review_summary.pdf",
            mime="application/pdf",
            type="primary",
        )

    action_summary = report.get("action_summary")
    if not action_summary:
        st.info("No action summary available yet.")
        return

    with st.container(border=True):
        st.markdown(action_summary)


def show_replies(report):
    st.subheader("Replies")
    replies = report.get("negative_replies") or []
    if not replies:
        return

    for item in replies:
        with st.container(border=True):
            st.caption(f"#{item['row_number']} · {item.get('tone', '')}")
            st.write(item["reply"])


def show_reviews(report):
    st.subheader("Reviews")
    rows = []
    for rec in report.get("records", []):
        orig = rec.get("original_data") or {}
        ai = rec.get("ai_classification") or {}
        row = {"ID": rec["ai_row_id"]}
        row.update(orig)
        row.update({
            "Sentiment": ai.get("sentiment"),
            "Topic": ai.get("topic"),
            "Suspicious": ai.get("is_suspicious", False),
            "Reason": ai.get("suspicious_reason", ""),
        })
        rows.append(row)

    df = pd.DataFrame(rows)
    if st.checkbox("Suspicious only"):
        df = df[df["Suspicious"] == True]
    st.dataframe(df, width="stretch", hide_index=True)


def show_ask(report):
    st.subheader("Ask")
    if "chat" not in st.session_state:
        st.session_state["chat"] = []

    for msg in st.session_state["chat"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.text_input(
        "Ask about your reviews",
        placeholder="Ask anything about your reviews or business...",
        label_visibility="collapsed",
        key="ask_input",
    )
    col1, col2 = st.columns([1, 5])
    with col1:
        send = st.button("Send", type="primary")
    with col2:
        if st.session_state["chat"] and st.button("Clear", type="primary", key="clear_chat"):
            st.session_state["chat"] = []
            st.rerun()

    if send and question.strip():
        history = list(st.session_state["chat"])
        st.session_state["chat"].append({"role": "user", "content": question.strip()})
        with st.spinner("Thinking..."):
            answer = ask_reviews(question, report, history=history)
        st.session_state["chat"].append({"role": "assistant", "content": answer})
        st.rerun()


def main():
    st.set_page_config(page_title="ReviewRadar", page_icon="📊", layout="wide")

    mode = show_header()
    apply_theme(mode)
    show_upload()

    if "report" not in st.session_state:
        st.session_state["report"] = load_saved_report()

    report = st.session_state["report"]
    if not report:
        bottom_navbar(PAGES)
        return

    show_suspicious_toasts(report)

    page = bottom_navbar(PAGES)
    if page == "Charts":
        show_overview(report, mode)
    elif page == "Reviews":
        show_reviews(report)
    elif page == "Top 5":
        show_top5(report)
    elif page == "Summary":
        show_summary(report)
    elif page == "Replies":
        show_replies(report)
    elif page == "Ask":
        show_ask(report)


if __name__ == "__main__":
    main()
