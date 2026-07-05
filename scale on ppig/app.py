"""
AI Proposal Generator
======================
WHAT THIS FILE DOES (in plain English):
1. Shows a web form where you enter client/project details.
2. When you submit the form, it sends those details to an AI (Claude).
3. The AI writes a full, professional business proposal.
4. We turn that text into a nicely formatted PDF.
5. You get a link to download the PDF.

You don't need to understand every line right now - just run it and
read the comments when you're curious.
"""

import os
import re
from datetime import datetime

from flask import Flask, render_template, request, send_from_directory, jsonify
from google import genai
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Image, Table, TableStyle
)

# Path to your logo, used as a letterhead on every generated PDF
LOGO_PATH = os.path.join("static", "logo.jpeg")

# ---------------------------------------------------------------
# STEP 1: Basic setup
# ---------------------------------------------------------------
app = Flask(__name__)

# Folder where generated PDFs will be saved
OUTPUT_FOLDER = "generated_proposals"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# This reads your free Gemini API key from an environment variable so you
# never have to paste your secret key directly into the code.
# Get your free key at: https://aistudio.google.com/apikey
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


# ---------------------------------------------------------------
# STEP 2: Home page - shows the form
# ---------------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


# ---------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------
# We want to be permissive here: real names and company names can
# contain numbers ("7-Eleven"), symbols ("AT&T", "Yahoo!"), emoji,
# or be written in any language (Chinese, Hindi, Arabic, etc).
# Python's str.isalpha() correctly recognizes letters from ANY
# language/script, not just English - so this works globally.
#
# The only thing we actually reject is input with ZERO real letters
# in it at all - e.g. "#### 727" or "12345" - because that can't be
# a name in any language, it's just noise.

# Matches emoji and other pictographic symbols so we can strip them
# before generating the PDF (PDF fonts render emoji as black boxes,
# which looks broken - this is a font limitation, not a preference).
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001FAFF"  # symbols & pictographs, supplemental symbols
    "\U00002600-\U000027BF"  # misc symbols, dingbats
    "\U0001F1E6-\U0001F1FF"  # regional indicator (flags)
    "\U00002B00-\U00002BFF"  # arrows/stars block used by some emoji
    "\U0000FE00-\U0000FE0F"  # variation selectors
    "\U0001F000-\U0001F0FF"  # mahjong/dominoes/playing cards
    "]+",
    flags=re.UNICODE,
)


def strip_emoji(text):
    """Remove emoji/pictographic characters. Used only when building
    the PDF, since reportlab's fonts can't render them properly."""
    return EMOJI_PATTERN.sub("", text).strip()


def has_real_letters(text):
    """True if the text contains at least one actual letter, in ANY
    language/script. Rejects pure symbol/number noise like '#### 727'
    while happily accepting '3M', 'AT&T', '7-Eleven', '王芳', 'Priya123', etc.
    """
    return any(ch.isalpha() for ch in text)


def validate_required_field(value, field_label):
    """Returns an error message string if invalid, or None if OK."""
    if not value or not value.strip():
        return f"{field_label} is required."
    if not has_real_letters(value):
        return (
            f'"{value}" doesn\'t look like a real {field_label.lower()} - '
            f"it needs at least one actual letter. Mind trying again?"
        )
    return None


# ---------------------------------------------------------------
# STEP 3: Handle form submission -> generate proposal -> make PDF
# ---------------------------------------------------------------
@app.route("/generate", methods=["POST"])
def generate():
    # Grab everything the user typed into the form.
    # We deliberately do NOT restrict which characters are allowed here -
    # numbers, symbols, emoji, and any language are all fine.
    client_name = request.form.get("client_name", "").strip()
    company_name = request.form.get("company_name", "").strip()
    industry = request.form.get("industry", "").strip()
    project_brief = request.form.get("project_brief", "").strip()
    budget = request.form.get("budget", "").strip()
    timeline = request.form.get("timeline", "").strip()

    # Validate the fields that need to actually mean something.
    # Budget and timeline are intentionally NOT checked this strictly -
    # people write money and dates completely differently across
    # currencies and countries ($50k, ₹50,000, 50000 RMB, "6 weeks",
    # "by Diwali", etc), so we accept whatever they type there.
    for value, label in [
        (client_name, "Client name"),
        (company_name, "Company name"),
        (industry, "Industry"),
        (project_brief, "Project brief"),
    ]:
        error = validate_required_field(value, label)
        if error:
            return jsonify(success=False, error=error), 400

    # Build the instructions we send to the AI.
    # This is called a "prompt" - basically, we describe exactly what
    # kind of document we want, and give it the details to work with.
    prompt = f"""
You are an expert business consultant writing on behalf of a company called
Scaleon. You are writing a winning proposal FROM Scaleon TO the client below.

Write a complete, professional business proposal using the details below.
Adapt the structure and tone to fit the industry given.

OUR COMPANY (the one sending this proposal): Scaleon

CLIENT DETAILS (the one receiving this proposal):
- Client name: {client_name}
- Client's company: {company_name}
- Industry: {industry}
- Project brief (what they need): {project_brief}
- Budget range: {budget}
- Desired timeline: {timeline}

Structure the proposal with these sections, using clear section headers:
1. Introduction / Executive Summary
2. Understanding of the Client's Needs
3. Proposed Solution / Approach
4. Scope of Work (use a short bulleted list)
5. Timeline
6. Investment / Pricing (reference the budget given)
7. Why Choose Us
8. Next Steps

Rules:
- CRITICAL: "We", "us", "our", and "the team" always refer to Scaleon -
  the company SENDING this proposal. They must NEVER refer to
  {company_name}, since {company_name} is the CLIENT'S OWN company
  and is only ever the one RECEIVING this proposal, never the sender.
- Wherever you would normally write "[Your Company Name]" or similar
  placeholder text for the company sending the proposal, write "Scaleon"
  instead. Never leave bracketed placeholders anywhere in the output.
- Do NOT include a date, letterhead, "From/To" header block, or subject
  line at the top - that's already handled separately. Start directly
  with the Introduction / Executive Summary section.
- Do NOT use markdown symbols like #, *, or ** anywhere.
- Write section headers as plain text on their own line.
- Keep bullet points as plain lines starting with a dash (-).
- Keep the tone confident, warm, and professional.
- Keep it concise: aim for around 500-700 words total.
"""

    # Send the prompt to Gemini and get the generated proposal text back
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        proposal_text = response.text
    except Exception as e:
        # Something went wrong talking to the AI (bad key, rate limit, etc.)
        # Show a friendly message instead of crashing.
        return jsonify(success=False, error=f"The AI couldn't generate a proposal right now ({e}). Please try again in a moment."), 500

    # Turn the AI's text into a downloadable PDF
    try:
        filename = make_pdf(proposal_text, client_name, company_name)
    except Exception as e:
        return jsonify(success=False, error=f"The proposal was written but the PDF couldn't be created ({e})."), 500

    return jsonify(
        success=True,
        proposal_text=proposal_text,
        pdf_filename=filename,
    )


# ---------------------------------------------------------------
# Draws a faint, repeating "SCALEON" watermark behind the text on
# every page. reportlab lets us hook into "before content is drawn"
# for each page via onFirstPage/onLaterPages - we draw here, then
# the actual proposal text gets drawn on top of it afterward.
# ---------------------------------------------------------------
def draw_watermark(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica-Bold", 46)
    canvas.setFillColor(colors.HexColor("#c9a227"))
    canvas.setFillAlpha(0.07)  # very light, so it sits behind the text without distracting

    page_width, page_height = letter
    canvas.translate(page_width / 2, page_height / 2)
    canvas.rotate(38)

    # Repeat the word a few times diagonally so it tiles across the whole page
    for offset in range(-2, 3):
        canvas.drawCentredString(0, offset * 130, "SCALEON")

    canvas.restoreState()


# ---------------------------------------------------------------
# STEP 4: Turn plain text into a formatted PDF
# ---------------------------------------------------------------
def make_pdf(text, client_name, company_name):
    # Emoji look broken in PDFs (reportlab's fonts render them as solid
    # black boxes), so we strip them here - but only for the PDF, not
    # the on-screen preview, so nothing is silently changed for the user
    # without them seeing it happen.
    text = strip_emoji(text)
    company_name = strip_emoji(company_name)

    # Build a filesystem-safe filename. re.sub with a Unicode pattern
    # keeps letters/numbers from ANY language (Chinese, Hindi, Arabic,
    # etc.) rather than only English ones, so names aren't reduced to
    # a string of underscores. If nothing usable remains, fall back to
    # a generic name instead of an all-underscore filename.
    safe_name = re.sub(r"[^\w\-]", "_", client_name or "", flags=re.UNICODE).strip("_")
    if not safe_name:
        safe_name = "client"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"proposal_{safe_name}_{timestamp}.pdf"
    filepath = os.path.join(OUTPUT_FOLDER, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        topMargin=0.9 * inch,
        bottomMargin=0.9 * inch,
        leftMargin=0.9 * inch,
        rightMargin=0.9 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], fontSize=20,
        textColor=colors.HexColor("#1a1a2e"), spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "SubtitleStyle", parent=styles["Normal"], fontSize=11,
        textColor=colors.HexColor("#555555"), spaceAfter=20,
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], fontSize=13,
        textColor=colors.HexColor("#16213e"), spaceBefore=16, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyStyle", parent=styles["Normal"], fontSize=10.5,
        leading=16, spaceAfter=8,
    )

    # Words/phrases that we treat as section headers (so we can bold them)
    section_words = [
        "introduction", "executive summary", "understanding",
        "proposed solution", "approach", "scope of work", "timeline",
        "investment", "pricing", "why choose us", "next steps",
    ]

    brand_style = ParagraphStyle(
        "BrandStyle", parent=styles["Normal"], fontSize=16,
        textColor=colors.HexColor("#1a1a2e"), leading=20,
    )

    story = []

    # Letterhead: logo + "Scaleon" side by side, if the logo file exists
    if os.path.exists(LOGO_PATH):
        logo_img = Image(LOGO_PATH, width=0.5 * inch, height=0.5 * inch)
        letterhead = Table(
            [[logo_img, Paragraph("<b>Scaleon</b>", brand_style)]],
            colWidths=[0.6 * inch, 4 * inch],
        )
        letterhead.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(letterhead)
        story.append(Spacer(1, 14))

    story.append(Paragraph("Business Proposal", title_style))
    story.append(Paragraph(f"Prepared for {client_name} - {company_name}", subtitle_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#c9a227"), thickness=1.5))
    story.append(Spacer(1, 12))

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        lower = line.lower().rstrip(":")
        is_heading = any(lower == w or lower.endswith(w) for w in section_words) and len(line) < 60
        if is_heading:
            story.append(Paragraph(line, heading_style))
        elif line.startswith("-"):
            story.append(Paragraph(f"&bull; {line[1:].strip()}", body_style))
        else:
            story.append(Paragraph(line, body_style))

    doc.build(story, onFirstPage=draw_watermark, onLaterPages=draw_watermark)
    return filename


# ---------------------------------------------------------------
# STEP 5: Let the user download the finished PDF
# ---------------------------------------------------------------
@app.route("/download/<filename>")
def download(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
