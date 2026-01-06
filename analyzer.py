#!/usr/bin/env python3
"""
Brand Identity Analyzer

Uses Claude API to analyze scraped website content and extract:
- Brand messaging and value propositions
- Mission statement
- Product types and categories
- Pricing information
- 3 target audience personas
"""

import json
import os
import sys
from datetime import datetime
from anthropic import Anthropic

# Constants
SCRAPED_FILE = 'scraped-content.json'
OUTPUT_JSON = 'brand-analysis.json'
OUTPUT_MD = 'brand-analysis.md'

def load_scraped_content():
    """Load the scraped content from JSON file."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, SCRAPED_FILE)

    if not os.path.exists(file_path):
        print(f"❌ Error: {SCRAPED_FILE} not found!")
        print(f"   Please run the scraper first: node scraper.js <url>")
        sys.exit(1)

    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def prepare_content_for_analysis(scraped_data):
    """Prepare scraped content into a format suitable for AI analysis."""
    pages = scraped_data.get('pages', [])

    formatted_content = []
    for page in pages:
        page_text = f"""
PAGE: {page.get('title', 'Untitled')}
URL: {page.get('url', '')}
CATEGORY: {page.get('category', 'unknown')}
META DESCRIPTION: {page.get('description', '')}

HEADINGS:
{chr(10).join('- ' + h for h in page.get('headings', []))}

CONTENT:
{page.get('text', '')[:5000]}
"""
        formatted_content.append(page_text)

    return "\n\n" + "="*80 + "\n\n".join(formatted_content)

def analyze_with_claude(content, company_url):
    """Use Claude API to analyze the brand content."""

    # Check for API key
    api_key = os.environ.get('ANTHROPIC_API_KEY')
    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set!")
        print("   Please set it with: export ANTHROPIC_API_KEY='your-key-here'")
        sys.exit(1)

    print("🤖 Analyzing content with Claude API...")
    print("   This may take 30-60 seconds...\n")

    client = Anthropic(api_key=api_key)

    prompt = f"""You are a brand strategy analyst. Analyze the following website content from {company_url} and extract comprehensive brand information.

WEBSITE CONTENT:
{content}

Please analyze this content and provide a detailed response in the following JSON format:

{{
  "brand_messaging": [
    "Primary brand message or value proposition",
    "Secondary brand message",
    "Additional key messaging points"
  ],
  "mission_statement": "The company's mission statement or core purpose (if explicitly stated, otherwise infer from content)",
  "brand_values": [
    "Core value 1",
    "Core value 2",
    "Core value 3"
  ],
  "product_types": [
    "Product category 1",
    "Product category 2",
    "Product category 3"
  ],
  "pricing": {{
    "range": "Price range if mentioned (e.g., $50-$200, Enterprise pricing, Free tier available)",
    "model": "Pricing model (e.g., subscription, one-time, freemium, custom)",
    "notes": "Any additional pricing context or whether pricing is publicly available"
  }},
  "audience_personas": [
    {{
      "name": "Descriptive Persona Name (e.g., Busy Professional Parents)",
      "description": "2-3 sentence description of this persona",
      "demographics": "Age range, income level, education, lifestyle",
      "pain_points": [
        "Primary pain point this persona experiences",
        "Secondary pain point",
        "Additional pain point"
      ],
      "goals": [
        "Primary goal or desired outcome",
        "Secondary goal",
        "Additional goal"
      ],
      "why_this_brand": "Why this brand appeals to this persona specifically"
    }},
    {{
      "name": "Second Persona Name",
      "description": "2-3 sentence description",
      "demographics": "Age range, income level, education, lifestyle",
      "pain_points": ["pain point 1", "pain point 2", "pain point 3"],
      "goals": ["goal 1", "goal 2", "goal 3"],
      "why_this_brand": "Why this brand appeals to this persona"
    }},
    {{
      "name": "Third Persona Name",
      "description": "2-3 sentence description",
      "demographics": "Age range, income level, education, lifestyle",
      "pain_points": ["pain point 1", "pain point 2", "pain point 3"],
      "goals": ["goal 1", "goal 2", "goal 3"],
      "why_this_brand": "Why this brand appeals to this persona"
    }}
  ],
  "brand_personality": {{
    "tone": "Brand's communication tone (e.g., professional, playful, authoritative)",
    "voice_attributes": ["attribute 1", "attribute 2", "attribute 3"],
    "differentiation": "What makes this brand unique in their market"
  }}
}}

IMPORTANT INSTRUCTIONS:
1. Base all analysis on the actual content provided - do not make assumptions
2. If information is not available, note it explicitly (e.g., "Not publicly disclosed")
3. For audience personas, infer based on:
   - The language and tone used on the website
   - The problems/benefits highlighted
   - The product offerings and pricing
   - Testimonials or case studies if present
4. Make personas diverse and realistic
5. Return ONLY valid JSON with no additional text or markdown formatting
"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        response_text = message.content[0].text

        # Strip markdown code fences if present
        response_text = response_text.strip()
        if response_text.startswith('```json'):
            response_text = response_text[7:]  # Remove ```json
        elif response_text.startswith('```'):
            response_text = response_text[3:]  # Remove ```
        if response_text.endswith('```'):
            response_text = response_text[:-3]  # Remove trailing ```
        response_text = response_text.strip()

        # Parse JSON response
        analysis = json.loads(response_text)

        print("✅ Analysis complete!\n")
        return analysis

    except json.JSONDecodeError as e:
        print(f"❌ Error: Failed to parse Claude's response as JSON")
        print(f"   Response: {response_text[:500]}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error calling Claude API: {str(e)}")
        sys.exit(1)

def save_json_output(analysis, company_url):
    """Save analysis results as JSON."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, OUTPUT_JSON)

    output = {
        "company_url": company_url,
        "analysis_date": datetime.now().isoformat(),
        **analysis
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"💾 JSON saved to: {output_path}")
    return output_path

def save_markdown_output(analysis, company_url):
    """Save analysis results as a readable Markdown report."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, OUTPUT_MD)

    md_content = f"""# Brand Analysis Report

**Company:** {company_url}
**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 🎯 Brand Messaging

{chr(10).join(f"{i+1}. {msg}" for i, msg in enumerate(analysis.get('brand_messaging', [])))}

---

## 🚀 Mission Statement

{analysis.get('mission_statement', 'Not found')}

---

## 💎 Brand Values

{chr(10).join(f"- {value}" for value in analysis.get('brand_values', []))}

---

## 🛍️ Product Types

{chr(10).join(f"- {product}" for product in analysis.get('product_types', []))}

---

## 💰 Pricing Information

- **Range:** {analysis.get('pricing', {}).get('range', 'Not disclosed')}
- **Model:** {analysis.get('pricing', {}).get('model', 'Not specified')}
- **Notes:** {analysis.get('pricing', {}).get('notes', 'N/A')}

---

## 👥 Target Audience Personas

"""

    # Add each persona
    for i, persona in enumerate(analysis.get('audience_personas', []), 1):
        md_content += f"""
### Persona {i}: {persona.get('name', 'Unnamed')}

**Description:**
{persona.get('description', 'No description')}

**Demographics:**
{persona.get('demographics', 'Not specified')}

**Pain Points:**
{chr(10).join(f"- {point}" for point in persona.get('pain_points', []))}

**Goals:**
{chr(10).join(f"- {goal}" for goal in persona.get('goals', []))}

**Why This Brand:**
{persona.get('why_this_brand', 'Not specified')}

---
"""

    # Add brand personality
    personality = analysis.get('brand_personality', {})
    md_content += f"""
## 🎨 Brand Personality

**Tone:** {personality.get('tone', 'Not specified')}

**Voice Attributes:**
{chr(10).join(f"- {attr}" for attr in personality.get('voice_attributes', []))}

**Differentiation:**
{personality.get('differentiation', 'Not specified')}

---

## 📊 Summary

This brand analysis extracted insights from {company_url}. The analysis identified {len(analysis.get('brand_messaging', []))} key brand messages, {len(analysis.get('product_types', []))} product categories, and generated {len(analysis.get('audience_personas', []))} detailed audience personas.

*Report generated by Claude Code's Brand Analysis Skill*
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f"📄 Markdown report saved to: {output_path}")
    return output_path

def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("🎨 BRAND IDENTITY ANALYZER")
    print("="*60 + "\n")

    # Load scraped content
    print("📂 Loading scraped content...")
    scraped_data = load_scraped_content()
    company_url = scraped_data.get('company_url', 'Unknown')
    pages_count = scraped_data.get('pages_scraped', 0)
    print(f"   ✅ Loaded {pages_count} pages from {company_url}\n")

    # Prepare content
    print("📝 Preparing content for analysis...")
    content = prepare_content_for_analysis(scraped_data)
    print(f"   ✅ Content prepared ({len(content)} characters)\n")

    # Analyze with Claude
    analysis = analyze_with_claude(content, company_url)

    # Save outputs
    print("💾 Saving results...\n")
    json_path = save_json_output(analysis, company_url)
    md_path = save_markdown_output(analysis, company_url)

    print("\n" + "="*60)
    print("✅ ANALYSIS COMPLETE!")
    print("="*60)
    print(f"\n📊 Results:")
    print(f"   - Brand messages: {len(analysis.get('brand_messaging', []))}")
    print(f"   - Product types: {len(analysis.get('product_types', []))}")
    print(f"   - Audience personas: {len(analysis.get('audience_personas', []))}")
    print(f"\n📁 Output files:")
    print(f"   - {json_path}")
    print(f"   - {md_path}")
    print()

if __name__ == "__main__":
    main()
