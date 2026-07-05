# AI Proposal Generator

An AI-powered tool that turns a few client details into a full, polished
business proposal — and exports it as a PDF.

## What it does

1. You fill in a simple form: client name, company, industry, project
   brief, budget, timeline.
2. The app sends these details to Claude (Anthropic's AI).
3. Claude writes a complete, professional proposal.
4. The app turns that text into a nicely formatted PDF you can download.

## Why this is useful

Freelancers, agencies, and small businesses spend a lot of time writing
proposals from scratch for every new client. This tool cuts that down to
under a minute while still producing something tailored to the specific
client and industry.

## How to run it (step by step)

### 1. Install Python packages
Open a terminal in this folder and run:
```
pip install -r requirements.txt
```

### 2. Get an API key
- Go to https://console.anthropic.com
- Sign up / log in
- Create an API key

### 3. Set your API key
**On Windows (Command Prompt):**
```
set ANTHROPIC_API_KEY=your-key-here
```
**On Mac/Linux (Terminal):**
```
export ANTHROPIC_API_KEY=your-key-here
```
(Do this every time you open a new terminal, or add it to your system's
environment variables so it's permanent.)

### 4. Run the app
```
python app.py
```

### 5. Open it in your browser
Go to: http://127.0.0.1:5000

Fill in the form, click "Generate Proposal", and download your PDF.

## Project structure

```
proposal-generator/
├── app.py                  -> the Python backend (Flask + AI + PDF logic)
├── templates/
│   └── index.html          -> the web form
├── static/
│   └── style.css           -> styling
├── generated_proposals/    -> PDFs get saved here
└── requirements.txt        -> packages needed to run this
```

## How it works (for your assignment writeup)

- **Frontend:** A simple HTML form styled with CSS. No JavaScript
  framework needed — just plain HTML/CSS, which keeps it lightweight
  and easy to maintain.
- **Backend:** Python (Flask) receives the form data, builds a detailed
  prompt describing exactly what kind of proposal to write, and sends
  it to Claude's API.
- **AI layer:** Claude (claude-sonnet-4-6) generates the actual proposal
  text, adapting structure and tone based on the industry given.
- **Document generation:** The `reportlab` Python library converts the
  AI's text into a formatted PDF with proper headings, spacing, and a
  cover section.
- **Output:** The user gets an instant download link to their finished,
  ready-to-send proposal.

## Ideas to extend this (stretch goals)

- Auto-email the PDF to the client using Gmail's API.
- Save all generated proposals in a small database so you can revisit
  old ones.
- Let the user pick a "tone" (formal / friendly / persuasive) as a
  dropdown in the form.
- Add a company logo/letterhead to the PDF.
