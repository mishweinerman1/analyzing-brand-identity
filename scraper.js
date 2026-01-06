const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

// Get URL from command line argument
const targetUrl = process.argv[2];

if (!targetUrl) {
  console.error('Error: Please provide a URL to scrape');
  console.error('Usage: node scraper.js "https://example.com"');
  process.exit(1);
}

// Normalize URL
function normalizeUrl(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.href;
  } catch (e) {
    console.error(`Invalid URL: ${url}`);
    process.exit(1);
  }
}

// Extract domain from URL
function getDomain(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.hostname;
  } catch (e) {
    return null;
  }
}

// Check if URL is from the same domain
function isSameDomain(url, baseDomain) {
  const domain = getDomain(url);
  return domain && (domain === baseDomain || domain.endsWith('.' + baseDomain));
}

// Keywords for identifying key pages
const KEY_PAGE_KEYWORDS = {
  about: ['about', 'about-us', 'who-we-are', 'our-story', 'company'],
  products: ['products', 'shop', 'store', 'catalog', 'solutions', 'services'],
  pricing: ['pricing', 'price', 'plans', 'packages', 'buy'],
  mission: ['mission', 'values', 'vision', 'purpose'],
  contact: ['contact', 'contact-us', 'get-in-touch']
};

// Score a URL to determine if it's a key page
function scoreUrl(url) {
  const urlLower = url.toLowerCase();
  let score = 0;
  let category = 'other';

  for (const [cat, keywords] of Object.entries(KEY_PAGE_KEYWORDS)) {
    for (const keyword of keywords) {
      if (urlLower.includes(keyword)) {
        score += 10;
        if (category === 'other') category = cat;
      }
    }
  }

  return { score, category };
}

// Extract clean text from page
async function extractPageContent(page) {
  return await page.evaluate(() => {
    // Remove script, style, and navigation elements
    const elementsToRemove = document.querySelectorAll('script, style, nav, header, footer, [role="navigation"]');
    elementsToRemove.forEach(el => el.remove());

    // Get main content
    const main = document.querySelector('main') || document.body;

    // Get text content
    const text = main.innerText;

    // Get meta description
    const metaDesc = document.querySelector('meta[name="description"]');
    const description = metaDesc ? metaDesc.getAttribute('content') : '';

    // Get title
    const title = document.title;

    // Get headings
    const headings = Array.from(document.querySelectorAll('h1, h2, h3')).map(h => h.innerText.trim());

    return {
      title,
      description,
      headings,
      text: text.replace(/\s+/g, ' ').trim()
    };
  });
}

// Find links on the page
async function findLinks(page, baseUrl, baseDomain) {
  const links = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('a[href]'))
      .map(a => a.href)
      .filter(href => href && !href.startsWith('#') && !href.startsWith('mailto:') && !href.startsWith('tel:'));
  });

  // Filter to same-domain links and score them
  const scoredLinks = links
    .filter(link => isSameDomain(link, baseDomain))
    .map(link => {
      const { score, category } = scoreUrl(link);
      return { url: link, score, category };
    })
    .filter(link => link.score > 0)
    .sort((a, b) => b.score - a.score);

  return scoredLinks;
}

async function scrapeWebsite(url) {
  console.log(`\n🚀 Starting brand analysis scraper for: ${url}\n`);

  const normalizedUrl = normalizeUrl(url);
  const baseDomain = getDomain(normalizedUrl);

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
  });
  const page = await context.newPage();

  const scrapedPages = [];
  const visitedUrls = new Set();

  try {
    // 1. Scrape homepage
    console.log('📄 Scraping homepage...');
    await page.goto(normalizedUrl, { waitUntil: 'networkidle', timeout: 30000 });
    await page.waitForTimeout(2000); // Wait for dynamic content

    const homeContent = await extractPageContent(page);
    scrapedPages.push({
      url: normalizedUrl,
      category: 'homepage',
      ...homeContent
    });
    visitedUrls.add(normalizedUrl);
    console.log('   ✅ Homepage scraped');

    // 2. Find key pages from homepage
    console.log('\n🔍 Finding key pages...');
    const keyLinks = await findLinks(page, normalizedUrl, baseDomain);

    // Select top pages from each category
    const pagesToVisit = [];
    const categoriesSeen = new Set();

    for (const link of keyLinks) {
      if (!visitedUrls.has(link.url) && !categoriesSeen.has(link.category)) {
        pagesToVisit.push(link);
        categoriesSeen.add(link.category);
        if (pagesToVisit.length >= 5) break; // Limit to 5 key pages
      }
    }

    console.log(`   Found ${pagesToVisit.length} key pages to scrape\n`);

    // 3. Scrape key pages
    for (const link of pagesToVisit) {
      try {
        console.log(`📄 Scraping ${link.category}: ${link.url}`);
        await page.goto(link.url, { waitUntil: 'networkidle', timeout: 30000 });
        await page.waitForTimeout(1500);

        const content = await extractPageContent(page);
        scrapedPages.push({
          url: link.url,
          category: link.category,
          ...content
        });
        visitedUrls.add(link.url);
        console.log(`   ✅ ${link.category} page scraped`);
      } catch (error) {
        console.log(`   ⚠️  Failed to scrape ${link.url}: ${error.message}`);
      }
    }

    // 4. Save results
    const outputPath = path.join(__dirname, 'scraped-content.json');
    const output = {
      company_url: normalizedUrl,
      scrape_date: new Date().toISOString(),
      pages_scraped: scrapedPages.length,
      pages: scrapedPages
    };

    fs.writeFileSync(outputPath, JSON.stringify(output, null, 2));

    console.log(`\n✅ Scraping complete!`);
    console.log(`   Pages scraped: ${scrapedPages.length}`);
    console.log(`   Output saved to: ${outputPath}\n`);

  } catch (error) {
    console.error(`\n❌ Error during scraping: ${error.message}\n`);
    throw error;
  } finally {
    await browser.close();
  }
}

// Run the scraper
scrapeWebsite(targetUrl).catch(error => {
  console.error('Fatal error:', error);
  process.exit(1);
});
