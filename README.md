# AdaptEd

**Accessible test adaptation for every student.**

AdaptEd helps teachers adapt tests and assessments for students with ADHD and Dyslexia using AI and evidence-based practices. Upload a test, select conditions, and download an accessible version — formatted with research-backed accommodations.

## Features

- **Upload PDF, Word (.docx), or paste text** — the app extracts content automatically
- **Image-aware** — images are extracted from uploaded files and placed in the adapted test
- **ADHD accommodations** — chunked text, break suggestions, bold key words, clear numbering
- **Dyslexia accommodations** — sans-serif font, large text, generous spacing, cream background
- **Customizable settings** — font, size, spacing, colors, break frequency
- **Downloadable PDF** — print-ready accessible test with teacher guide
- **Extensible** — adding new conditions requires only a config change

## How It Works

1. Teacher uploads a test (PDF, Word, or plain text)
2. The app extracts text and images from the file
3. If images are present, Claude Vision analyzes them to understand their context
4. Claude adapts the test following evidence-based accommodation rules
5. A formatted PDF is generated with accessible layout, fonts, and spacing
6. Teacher downloads the adapted test and an accompanying teacher guide

## Quick Start

### Prerequisites

- Python 3.9+
- An [Anthropic API key](https://console.anthropic.com/)

### Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/adapted.git
cd adapted

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set your API key (option 1: environment file)
cp .env.example .env
# Edit .env and add your Anthropic API key

# Run the app
streamlit run app.py
```

You can also enter your API key directly in the app sidebar instead of using a `.env` file.

## Research Behind the Accommodations

AdaptEd's accommodation rules are based on peer-reviewed research:

### ADHD
- **Read-aloud support** has the strongest evidence (PMC: Academic Testing Accommodations for ADHD)
- **Strategic breaks** show significant score improvements (Tandfonline: Test breaks with small-group testing)
- Extended time alone is **not reliably effective** without training (EdWeek)

### Dyslexia
- **Sans-serif fonts** with generous spacing reduce visual confusion (PMC: Inter-letter spacing study)
- **1.5x line height** is the single most impactful formatting change (Dyslexia Reading Well)
- **Cream/off-white backgrounds** reduce visual stress compared to bright white

### Universal Design for Learning (UDL)
- Adapted formatting benefits **all** students, not just those with diagnosed conditions
- Proactive design removes stigma of "special accommodations" (Cornell Center for Teaching Innovation)

## Project Structure

```
adapted/
├── app.py                    # Main entry point
├── pages/
│   ├── 1_Home.py             # Best practices information
│   ├── 2_Test_Adapter.py     # Core adaptation workflow
│   └── 3_Settings.py         # Customization options
├── core/
│   ├── parser.py             # Text + image extraction
│   ├── adapter.py            # Claude API integration
│   ├── renderer.py           # PDF generation
│   └── image_handler.py      # Image contextualization
└── config/
    ├── accommodations.py     # Condition rules
    └── prompts.py            # Claude prompt templates
```

## Adding New Conditions

To add support for a new condition (e.g., Dyscalculia):

1. Add a new entry to `ACCOMMODATIONS` in `config/accommodations.py`
2. Add condition-specific prompt rules in `config/prompts.py`
3. The UI checkboxes and rendering will work automatically

## Contributing

Contributions are welcome! Some ideas:

- Add more conditions (Dyscalculia, Autism Spectrum, Test Anxiety)
- Improve PDF formatting and layout
- Add Word (.docx) output format
- Add support for more input languages
- Improve image placement accuracy

## License

MIT — see [LICENSE](LICENSE) for details.
