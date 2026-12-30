import altair as alt
import pandas as pd
import streamlit as st

THEMES = {
    "White": {
        "bg": "#FBF7FA",
        "glow": "rgba(236, 72, 153, 0.16)",
        "surface": "#FFFFFF",
        "surface_alt": "#F9EDF3",
        "text": "#1A1021",
        "muted": "#6E5D75",
        "border": "#EEDAE5",
        "accent": "#E11D74",
        "accent_2": "#EC4899",
        "accent_soft": "rgba(225, 29, 116, 0.12)",
        "accent_text": "#FFFFFF",
        "nav_bg": "rgba(255, 255, 255, 0.88)",
        "shadow": "0 14px 40px rgba(225, 29, 116, 0.18)",
        "card_shadow": "0 4px 20px rgba(26, 16, 33, 0.05)",
        "color_scheme": "light",
    },
    "Dark": {
        "bg": "#100C14",
        "glow": "rgba(244, 114, 182, 0.20)",
        "surface": "#1B1523",
        "surface_alt": "#271D33",
        "text": "#FDF2F8",
        "muted": "#C9B8D4",
        "border": "#3A2C4A",
        "accent": "#F472B6",
        "accent_2": "#E11D74",
        "accent_soft": "rgba(244, 114, 182, 0.18)",
        "accent_text": "#140B18",
        "nav_bg": "rgba(27, 21, 35, 0.88)",
        "shadow": "0 14px 44px rgba(0, 0, 0, 0.62)",
        "card_shadow": "0 6px 24px rgba(0, 0, 0, 0.35)",
        "color_scheme": "dark",
    },
}

SENTIMENT_COLORS = {
    "Positive": "#10B981",
    "Negative": "#E11D74",
    "Mixed": "#F59E0B",
    "Neutral": "#94A3B8",
}


def get_theme(mode):
    return THEMES.get(mode, THEMES["White"])


def apply_theme(mode):
    t = get_theme(mode)
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Force Streamlit CSS variables for proper light/dark text everywhere */
        :root, .stApp {{
            --primary-color: {t["accent"]};
            --background-color: {t["bg"]};
            --secondary-background-color: {t["surface"]};
            --text-color: {t["text"]};
            color-scheme: {t["color_scheme"]};
        }}

        /* Hide Streamlit chrome & skills popup */
        [data-testid="stSkillsNudge"],
        .stSkillsNudge,
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        footer {{
            display: none !important;
        }}

        /* Animations */
        @keyframes rrFadeUp {{
            from {{
                opacity: 0;
                transform: translateY(14px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        @keyframes rrGlow {{
            0%, 100% {{
                background-position: 0% 0%, 100% 0%;
            }}
            50% {{
                background-position: 18% 8%, 85% 14%;
            }}
        }}
        @keyframes rrPulse {{
            0%, 100% {{
                box-shadow: 0 6px 18px {t["accent_soft"]};
            }}
            50% {{
                box-shadow: 0 6px 26px {t["glow"]};
            }}
        }}
        @keyframes rrNavIn {{
            from {{
                opacity: 0;
                transform: translate(-50%, 18px);
            }}
            to {{
                opacity: 1;
                transform: translate(-50%, 0);
            }}
        }}

        /* Global canvas & typography */
        html, body, .stApp {{
            font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
            background-color: {t["bg"]} !important;
            color: {t["text"]} !important;
        }}
        .stApp {{
            background-image: radial-gradient(circle at 10% 0%, {t["glow"]}, transparent 42%),
                              radial-gradient(circle at 90% 10%, {t["glow"]}, transparent 38%);
            background-size: 130% 130%;
            animation: rrGlow 14s ease-in-out infinite;
        }}
        .block-container {{
            max-width: 1080px;
            padding-top: 2rem;
            padding-bottom: 7rem;
        }}

        /* Explicit high-contrast text across all Streamlit elements */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
        .stApp p, .stApp li, .stApp strong, .stApp em, .stApp small,
        .stApp label, .stApp span, .stApp code,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] *,
        [data-testid="stText"] {{
            color: {t["text"]} !important;
        }}
        [data-testid="stCaptionContainer"] p,
        [data-testid="stCaptionContainer"] span {{
            color: {t["muted"]} !important;
        }}
        [data-testid="stCheckbox"] label p,
        [data-testid="stCheckbox"] span {{
            color: {t["text"]} !important;
        }}

        /* Brand mark */
        .rr-brand {{
            display: inline-flex;
            align-items: center;
            gap: 12px;
            animation: rrFadeUp 0.45s ease both;
        }}
        .rr-logo {{
            width: 40px;
            height: 40px;
            border-radius: 13px;
            background: linear-gradient(135deg, {t["accent"]}, {t["accent_2"]});
            display: inline-flex;
            align-items: center;
            justify-content: center;
            color: {t["accent_text"]} !important;
            font-weight: 800;
            font-size: 1.1rem;
            animation: rrPulse 3.5s ease-in-out infinite;
        }}
        .rr-title {{
            font-size: 1.8rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: {t["text"]} !important;
            line-height: 1;
        }}
        .rr-dot {{
            color: {t["accent"]} !important;
        }}

        /* KPI metric cards with staggered entrance & hover lift */
        [data-testid="stMetric"] {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 20px;
            padding: 20px 22px;
            box-shadow: {t["card_shadow"]};
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
            animation: rrFadeUp 0.5s ease both;
        }}
        [data-testid="stMetric"]:hover {{
            transform: translateY(-4px);
            border-color: {t["accent"]} !important;
            box-shadow: {t["shadow"]};
        }}
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricLabel"] div {{
            color: {t["muted"]} !important;
            font-size: 0.85rem;
            font-weight: 600;
        }}
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {{
            color: {t["text"]} !important;
            font-weight: 800;
            font-size: 2rem;
        }}

        /* Bordered cards */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 20px;
            padding: 12px 16px;
            box-shadow: {t["card_shadow"]};
            animation: rrFadeUp 0.55s ease both;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: {t["accent"]} !important;
        }}

        /* Expander, uploader, selectbox & dropdown popover */
        [data-testid="stExpander"] {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 18px;
            box-shadow: {t["card_shadow"]};
            animation: rrFadeUp 0.45s ease both;
        }}
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary * {{
            background-color: transparent !important;
            color: {t["text"]} !important;
            font-weight: 600;
        }}
        [data-testid="stFileUploaderDropzone"] {{
            background-color: {t["surface_alt"]} !important;
            border: 1.5px dashed {t["accent"]} !important;
            border-radius: 14px;
        }}
        [data-testid="stFileUploaderDropzone"] * {{
            color: {t["text"]} !important;
        }}
        [data-testid="stFileUploaderDropzone"] button {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 999px;
            color: {t["text"]} !important;
        }}
        [data-baseweb="select"] > div {{
            background-color: {t["surface_alt"]} !important;
            border-color: {t["border"]} !important;
            border-radius: 12px !important;
        }}
        [data-baseweb="select"] * {{
            color: {t["text"]} !important;
            fill: {t["text"]} !important;
        }}
        [data-baseweb="popover"],
        [data-baseweb="popover"] ul,
        [role="listbox"],
        [role="option"] {{
            background-color: {t["surface"]} !important;
            color: {t["text"]} !important;
            border-color: {t["border"]} !important;
        }}
        [role="option"]:hover {{
            background-color: {t["surface_alt"]} !important;
        }}

        /* Dataframe & chat surfaces */
        [data-testid="stDataFrame"] {{
            border-radius: 16px;
            overflow: hidden;
            border: 1px solid {t["border"]};
            animation: rrFadeUp 0.5s ease both;
        }}
        [data-testid="stChatMessage"] {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 18px;
            padding: 12px 16px;
            margin-bottom: 10px;
            box-shadow: {t["card_shadow"]};
            animation: rrFadeUp 0.35s ease both;
        }}
        [data-testid="stTextInput"] input {{
            background-color: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 999px !important;
            color: {t["text"]} !important;
            padding: 0.6rem 1.1rem !important;
        }}
        [data-testid="stTextInput"] input::placeholder {{
            color: {t["muted"]} !important;
        }}

        /* Primary pink gradient button & download button */
        .stButton > button,
        .stDownloadButton > button {{
            background: linear-gradient(135deg, {t["accent"]}, {t["accent_2"]}) !important;
            border: none !important;
            border-radius: 999px;
            font-weight: 700;
            padding: 0.52rem 1.4rem;
            box-shadow: 0 6px 20px {t["accent_soft"]};
            transition: transform 0.16s ease, opacity 0.16s ease;
        }}
        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            transform: translateY(-2px);
            opacity: 0.94;
        }}
        .stButton > button p,
        .stButton > button span,
        .stDownloadButton > button p,
        .stDownloadButton > button span {{
            color: {t["accent_text"]} !important;
        }}
        .stButton > button:disabled {{
            background: {t["surface_alt"]} !important;
            border: 1px solid {t["border"]} !important;
            box-shadow: none;
        }}
        .stButton > button:disabled p,
        .stButton > button:disabled span {{
            color: {t["muted"]} !important;
        }}

        /* Icon-only Dark/White circular switch */
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"] {{
            width: 44px;
            height: 44px;
            padding: 0;
            border-radius: 999px;
            background: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            box-shadow: {t["card_shadow"]};
        }}
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"]:hover {{
            border-color: {t["accent"]} !important;
            background: {t["surface_alt"]} !important;
            transform: rotate(15deg) scale(1.06);
        }}
        div[data-testid="stHorizontalBlock"] .stButton > button[kind="secondary"] p {{
            color: {t["text"]} !important;
            font-size: 1.15rem;
            line-height: 1;
        }}

        /* Centered floating bottom pill navbar (not full width) */
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor) {{
            position: fixed;
            bottom: 24px;
            left: 50%;
            transform: translateX(-50%);
            width: fit-content !important;
            min-width: unset !important;
            background: {t["nav_bg"]} !important;
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid {t["border"]} !important;
            border-radius: 999px;
            padding: 6px 8px;
            box-shadow: {t["shadow"]};
            z-index: 999;
            gap: 0 !important;
            animation: rrNavIn 0.55s ease both;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            > div.element-container:first-child {{
            display: none;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] {{
            display: flex;
            flex-direction: row;
            justify-content: center;
            align-items: center;
            gap: 4px;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label {{
            margin: 0 !important;
            padding: 9px 22px !important;
            border-radius: 999px;
            cursor: pointer;
            transition: transform 0.16s ease, background 0.16s ease;
            white-space: nowrap;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label:hover {{
            background-color: {t["accent_soft"]} !important;
            transform: translateY(-1px);
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label > div:first-child {{
            display: none;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label p {{
            font-size: 0.9rem;
            font-weight: 600;
            color: {t["muted"]} !important;
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label:has(input:checked) {{
            background: linear-gradient(135deg, {t["accent"]}, {t["accent_2"]}) !important;
            box-shadow: 0 4px 16px {t["accent_soft"]};
        }}
        div[data-testid="stVerticalBlock"]:has(> div.element-container span.rr-nav-anchor)
            [role="radiogroup"] label:has(input:checked) p {{
            color: {t["accent_text"]} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def sentiment_chart(sentiment, mode):
    t = get_theme(mode)
    labels = list(sentiment.keys())
    values = list(sentiment.values())
    colors = [SENTIMENT_COLORS.get(label, t["accent"]) for label in labels]

    df = pd.DataFrame({
        "Sentiment": labels,
        "Count": values,
        "Color": colors,
    })

    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=12, cornerRadiusTopRight=12, size=56)
        .encode(
            x=alt.X(
                "Sentiment:N",
                sort=None,
                title=None,
                axis=alt.Axis(labelAngle=0, labelColor=t["text"], labelFontSize=13, domainColor=t["border"], tickColor=t["border"]),
            ),
            y=alt.Y(
                "Count:Q",
                title=None,
                axis=alt.Axis(labelColor=t["muted"], labelFontSize=12, gridColor=t["border"], domain=False, tickColor="transparent"),
            ),
            color=alt.Color("Color:N", scale=None, legend=None),
            tooltip=["Sentiment:N", "Count:Q"],
        )
        .properties(height=300, background="transparent")
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, width="stretch")


def theme_toggle():
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "White"

    icon = "🌙" if st.session_state["theme_mode"] == "White" else "☀️"
    if st.button(icon, key="theme_btn", type="secondary"):
        st.session_state["theme_mode"] = (
            "Dark" if st.session_state["theme_mode"] == "White" else "White"
        )
        st.rerun()

    return st.session_state["theme_mode"]


def bottom_navbar(pages):
    with st.container():
        st.markdown('<span class="rr-nav-anchor"></span>', unsafe_allow_html=True)
        return st.radio(
            "Navigation",
            pages,
            horizontal=True,
            label_visibility="collapsed",
            key="active_page",
        )
