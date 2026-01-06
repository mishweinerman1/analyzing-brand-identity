---
name: analyzing-brand-identity
description: Analyzes a company's website to extract brand messaging, mission statement, product types, pricing, and generates 3 target audience personas. Use when the user asks to analyze a brand, understand a company's identity, extract brand information, or generate audience personas from a website.
allowed-tools: Bash, Read, Write
---

# Analyzing Brand Identity

This skill analyzes a company's website to extract comprehensive brand information and generate audience personas.

## What This Skill Does

Given a company URL, this skill will:
1. **Scrape the website** using Playwright to gather content from key pages
2. **Extract brand elements**:
   - Brand messaging and value propositions
   - Mission statement and company values
   - Product types and categories
   - Average pricing (if available)
3. **Generate 3 audience personas** based on the brand's positioning and products
4. **Output results** in both JSON and Markdown formats

## Usage

When the user provides a company URL for brand analysis, follow these steps:

### Step 1: Validate Prerequisites

Check that required dependencies are installed:

```bash
cd ~/.claude/skills/analyzing-brand-identity && npm list playwright
```

If not installed, run:
```bash
cd ~/.claude/skills/analyzing-brand-identity && npm install
npx playwright install chromium
```

For Python dependencies:
```bash
pip3 install anthropic
```

Verify the user has set their `ANTHROPIC_API_KEY`:
```bash
echo $ANTHROPIC_API_KEY
```

If not set, ask the user to export it:
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

### Step 2: Run the Scraper

Execute the Playwright scraper with the company URL:

```bash
cd ~/.claude/skills/analyzing-brand-identity && node scraper.js "https://example.com"
```

This will:
- Crawl the homepage and key pages (about, products, pricing)
- Save scraped content to `scraped-content.json`
- Display progress and pages crawled

### Step 3: Analyze with AI

Run the Python analyzer to process the scraped content:

```bash
cd ~/.claude/skills/analyzing-brand-identity && python3 analyzer.py
```

This will:
- Read `scraped-content.json`
- Use Claude API to analyze brand elements
- Generate 3 detailed audience personas
- Save results to:
  - `brand-analysis.json` (structured data)
  - `brand-analysis.md` (readable report)

### Step 4: Present Results

Read and display the generated `brand-analysis.md` to the user, highlighting:
- Key brand messaging
- Mission statement
- Product categories and pricing
- The 3 audience personas with details

## Output Format

The skill generates two files:

**brand-analysis.json**: Structured data
```json
{
  "company_url": "https://example.com",
  "brand_messaging": ["message1", "message2"],
  "mission_statement": "...",
  "product_types": ["type1", "type2"],
  "pricing": {"range": "$X-$Y", "notes": "..."},
  "audience_personas": [
    {
      "name": "Busy Parents",
      "description": "...",
      "demographics": "...",
      "pain_points": ["..."],
      "goals": ["..."]
    }
  ]
}
```

**brand-analysis.md**: Human-readable report with sections for each element

## Error Handling

- **Scraper fails**: Check URL is valid and accessible
- **API key missing**: Ask user to set ANTHROPIC_API_KEY
- **No pricing found**: This is normal; note in report that pricing is not publicly listed
- **Limited content**: Inform user that the website may have limited public information

## Tips

- For best results, ensure the URL is the company's main website (not a subdomain or specific product page)
- The skill focuses on publicly available information only
- Analysis quality depends on the amount of content available on the website
- Personas are generated based on the brand positioning and target market indicators found on the site
