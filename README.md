# Brand Identity Analyzer Skill

A Claude Code skill that analyzes company websites to extract brand messaging, mission, products, pricing, and generates target audience personas.

## What It Does

Given a company URL, this skill will:

1. **Scrape** the website using Playwright (homepage + key pages like About, Products, Pricing)
2. **Extract** brand elements:
   - Brand messaging and value propositions
   - Mission statement and company values
   - Product types and categories
   - Average pricing (if available)
3. **Generate** 3 detailed audience personas based on brand positioning
4. **Output** results in both JSON and Markdown formats

## Installation

### 1. Install Node.js Dependencies

```bash
cd ~/.claude/skills/analyzing-brand-identity
npm install
npx playwright install chromium
```

### 2. Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Set Your Anthropic API Key

```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

Or add it to your `~/.zshrc` or `~/.bashrc`:

```bash
echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

## Usage

### From Claude Code

Simply ask Claude to analyze a brand:

```
"Analyze the brand identity for https://example.com"
"What are the audience personas for https://shopify.com?"
"Extract brand messaging from https://notion.so"
```

Claude will automatically use this skill and:
1. Run the scraper
2. Analyze the content with AI
3. Present the results to you

### Manual Usage

You can also run the scripts directly:

```bash
# Step 1: Scrape the website
cd ~/.claude/skills/analyzing-brand-identity
node scraper.js "https://example.com"

# Step 2: Analyze with AI
python3 analyzer.py
```

## Output Files

The skill generates two files in the skill directory:

- **`brand-analysis.json`**: Structured data with all extracted information
- **`brand-analysis.md`**: Human-readable report with sections for each element

## Example Output

### Brand Messaging
1. "Simplify your workflow with powerful tools"
2. "Built for teams of all sizes"
3. "Enterprise-grade security you can trust"

### Audience Personas

**Persona 1: Busy Startup Founders**
- Demographics: 25-40, tech-savvy, fast-paced lifestyle
- Pain Points: Limited time, need for efficiency, team coordination
- Goals: Scale quickly, automate processes, stay organized
- Why This Brand: Offers quick setup and integrations that save time

*[2 more personas...]*

## How It Works

1. **Smart Crawling**: The scraper identifies key pages (About, Products, Pricing) by analyzing link text and URLs
2. **Content Extraction**: Removes navigation, scripts, and styling to get clean text content
3. **AI Analysis**: Uses Claude's advanced language understanding to extract brand elements
4. **Persona Generation**: Infers target audiences based on language, tone, and positioning

## Limitations

- Only analyzes publicly available information
- Pricing may not be available if not publicly listed
- Quality depends on the amount of content on the website
- Best results with standard website structures

## Troubleshooting

**"ANTHROPIC_API_KEY not set"**
- Make sure you've exported your API key in the current terminal session

**"scraped-content.json not found"**
- Run the scraper first: `node scraper.js "https://example.com"`

**Scraper times out**
- The website may be slow or blocking automated access
- Try increasing the timeout in scraper.js

**Limited analysis results**
- The website may have limited public content
- Try analyzing a more content-rich page

## Files

- `SKILL.md` - Skill configuration and instructions for Claude
- `scraper.js` - Playwright-based web scraper
- `analyzer.py` - AI-powered brand analysis
- `package.json` - Node.js dependencies
- `requirements.txt` - Python dependencies
- `README.md` - This file

## License

MIT
