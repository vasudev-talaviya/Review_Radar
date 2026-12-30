from datetime import datetime

from fpdf import FPDF

BRAND_PINK = (225, 29, 116)
SOFT_BLUSH = (251, 243, 247)
INK_DARK = (26, 16, 33)
MUTED = (110, 93, 117)
BORDER = (232, 214, 224)


def clean_text(value):
    text = str(value or "")
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2011": "-",
        "\u2010": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u202f": " ",
        "\u00a0": " ",
        "\u2022": "-",
        "**": "",
        "__": "",
        "`": "",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "ignore").decode("latin-1").strip()


class SummaryPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*MUTED)
        self.cell(0, 8, "ReviewRadar  |  Executive Summary", align="L")
        self.ln(10)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(*BORDER)
        self.line(15, self.get_y(), 195, self.get_y())
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 8, f"ReviewRadar Customer Review Insights  -  Page {self.page_no()}/{{nb}}", align="C")


def section_title(pdf, title):
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*BRAND_PINK)
    pdf.cell(0, 8, clean_text(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*BORDER)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)


def draw_kpi_row(pdf, items):
    width = 42
    gap = 4
    start_x = 15
    y = pdf.get_y()

    for index, (label, value) in enumerate(items):
        x = start_x + index * (width + gap)
        pdf.set_fill_color(*SOFT_BLUSH)
        pdf.set_draw_color(*BORDER)
        pdf.rect(x, y, width, 20, style="DF")

        pdf.set_xy(x, y + 3)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*MUTED)
        pdf.cell(width, 5, clean_text(label), align="C")

        pdf.set_xy(x, y + 9)
        pdf.set_font("Helvetica", "B", 15)
        pdf.set_text_color(*INK_DARK)
        pdf.cell(width, 8, clean_text(value), align="C")

    pdf.set_xy(15, y + 24)


def draw_kv_table(pdf, title, data_dict):
    if not data_dict:
        return
    section_title(pdf, title)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*SOFT_BLUSH)
    pdf.set_text_color(*INK_DARK)
    pdf.cell(120, 7, "  Category", border=1, fill=True)
    pdf.cell(60, 7, "Count", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    for key, val in data_dict.items():
        pdf.cell(120, 7, f"  {clean_text(key)}", border=1)
        pdf.cell(60, 7, clean_text(val), border=1, align="C", new_x="LMARGIN", new_y="NEXT")


def draw_theme_table(pdf, title, items):
    section_title(pdf, title)
    if not items:
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(*MUTED)
        pdf.cell(0, 6, "No items recorded.", new_x="LMARGIN", new_y="NEXT")
        return

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*SOFT_BLUSH)
    pdf.set_text_color(*INK_DARK)
    pdf.cell(45, 7, "  Theme", border=1, fill=True)
    pdf.cell(15, 7, "Count", border=1, fill=True, align="C")
    pdf.cell(95, 7, "  Details", border=1, fill=True)
    pdf.cell(25, 7, "IDs", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.5)
    for item in items:
        ids = ", ".join(f"#{i}" for i in item.get("supporting_review_ids", [])[:6])
        pdf.cell(45, 7, f"  {clean_text(item.get('theme', ''))[:24]}", border=1)
        pdf.cell(15, 7, clean_text(item.get("count", 0)), border=1, align="C")
        pdf.cell(95, 7, f"  {clean_text(item.get('description', ''))[:58]}", border=1)
        pdf.cell(25, 7, clean_text(ids), border=1, align="C", new_x="LMARGIN", new_y="NEXT")


def draw_markdown_summary(pdf, markdown_text):
    section_title(pdf, "Manager Action Plan & Summary")
    if not markdown_text:
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(*MUTED)
        pdf.cell(0, 6, "No summary generated yet.", new_x="LMARGIN", new_y="NEXT")
        return

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line or line == "---" or line.startswith("|---") or line.startswith("| ---"):
            continue
        if line.startswith("|") and line.endswith("|"):
            cells = [clean_text(c) for c in line.strip("|").split("|")]
            pdf.set_font("Helvetica", "", 8.5)
            pdf.set_text_color(*INK_DARK)
            pdf.multi_cell(180, 5.5, "  |  ".join(cells), new_x="LMARGIN", new_y="NEXT")
        elif line.startswith("#"):
            heading = clean_text(line.lstrip("#").strip())
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(*INK_DARK)
            pdf.multi_cell(180, 6, heading, new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(*INK_DARK)
            pdf.multi_cell(180, 5.8, clean_text(line), new_x="LMARGIN", new_y="NEXT")


def build_summary_pdf(report):
    summary = report.get("summary") or {}
    grouped = report.get("grouped_insights") or {}
    sentiment = summary.get("sentiment_distribution") or {}
    replies = report.get("negative_replies") or []

    pdf = SummaryPDF(format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    # Pink executive header banner
    pdf.set_fill_color(*BRAND_PINK)
    pdf.rect(15, 15, 180, 28, style="F")
    pdf.set_xy(22, 20)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(100, 10, "ReviewRadar")

    pdf.set_xy(22, 31)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(255, 235, 245)
    pdf.cell(100, 6, "Executive Customer Review Summary Report")

    pdf.set_xy(125, 21)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(62, 6, f"Source: {clean_text(summary.get('source_file', 'N/A'))}", align="R")
    pdf.set_xy(125, 28)
    pdf.cell(62, 6, f"Generated: {datetime.now().strftime('%d %b %Y')}", align="R")

    pdf.set_xy(15, 49)
    draw_kpi_row(pdf, [
        ("TOTAL REVIEWS", summary.get("total_classified", 0)),
        ("POSITIVE", sentiment.get("Positive", 0)),
        ("NEGATIVE", sentiment.get("Negative", 0)),
        ("SUSPICIOUS", summary.get("total_suspicious", 0)),
    ])

    draw_kv_table(pdf, "Sentiment Distribution", sentiment)
    draw_kv_table(pdf, "Topic Distribution", summary.get("topic_distribution") or {})
    draw_kv_table(pdf, "Urgency Distribution", summary.get("urgency_distribution") or {})

    draw_theme_table(pdf, "Top 5 Complaints", grouped.get("top_5_complaints") or [])
    draw_theme_table(pdf, "Top 5 Praises", grouped.get("top_5_praises") or [])

    draw_markdown_summary(pdf, report.get("action_summary"))

    # Suspicious review watchlist
    flagged = [
        rec for rec in report.get("records", [])
        if (rec.get("ai_classification") or {}).get("is_suspicious")
    ]
    section_title(pdf, "Suspicious Review Watchlist")
    if not flagged:
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(*MUTED)
        pdf.cell(0, 6, "No fake or suspicious reviews flagged.", new_x="LMARGIN", new_y="NEXT")
    else:
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*INK_DARK)
        for rec in flagged:
            reason = rec["ai_classification"].get("suspicious_reason") or "Flagged"
            pdf.multi_cell(180, 6, clean_text(f"- Review #{rec['ai_row_id']}: {reason}"), new_x="LMARGIN", new_y="NEXT")

    # Drafted replies (if available)
    if replies:
        section_title(pdf, "Drafted Replies to Negative Reviews")
        for item in replies:
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(*INK_DARK)
            pdf.cell(0, 6, clean_text(f"Review #{item.get('row_number')}  ({item.get('tone', '')})"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(180, 5.5, clean_text(item.get("reply", "")), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

    return bytes(pdf.output())
