# 816 Underground Nuclear Military Engineering - Content Archive

A scraper and documentation tool for preserving the QR code tour content from China's declassified 816 Underground Nuclear Military Engineering facility.

## Background

The **816 Nuclear Military Plant** (816工程) is a declassified underground nuclear facility located in Fuling District, Chongqing, China. Built during the Cold War as part of China's "Third Front" construction initiative, it represents one of the most ambitious underground engineering projects in history.

### Key Facts

| Aspect | Details |
|--------|---------|
| **Construction Period** | 1966 - 1984 (18 years) |
| **Workers** | Over 60,000 engineering soldiers |
| **Total Tunnel Length** | 25 kilometers |
| **Main Cavern Height** | 79.6 meters |
| **Status** | Never operational; halted due to improved international relations |
| **Declassified** | 2002 |
| **Opened to Public** | 2010 |

The facility was designed to house China's second nuclear reactor—a graphite water-cooled thermal neutron reactor capable of producing Plutonium-239 for nuclear weapons. When construction was halted at 85% completion, it had consumed the equivalent of 130 billion yuan in today's currency.

## Project Purpose

The 816 scenic area provides information to visitors via QR codes that link to web pages with exhibit descriptions in Chinese and English. This project:

1. **Scrapes** all exhibit content from the museum's website
2. **Extracts** English content where available
3. **Translates** Chinese-only content to English
4. **Compiles** everything into a comprehensive markdown guide

## Output

- **`816_Museum_Guide_English.md`** - Complete English guide with all 37 exhibits
  - 19 exhibits with original English content
  - 18 exhibits translated from Chinese (marked with †)

## Scripts

### `scraper.py`

Scrapes exhibit content from the museum website using Playwright (headless browser).

```bash
# Install dependencies
pip install playwright beautifulsoup4 requests
python -m playwright install chromium

# Run the scraper
python scraper.py
```

**Output:** Creates `scraped_data/` directory with:
- Individual JSON files for each exhibit (`exhibit_001.json`, etc.)
- Plain text versions (`exhibit_001.txt`, etc.)
- Combined `all_exhibits.json`

### `create_english_guide.py`

Processes scraped content and generates the English markdown guide.

```bash
python create_english_guide.py
```

**Output:** `816_Museum_Guide_English.md`

## Directory Structure

```
816-Scraper/
├── README.md
├── scraper.py                    # Web scraper using Playwright
├── create_english_guide.py       # Markdown guide generator
├── 816_Museum_Guide_English.md   # Final compiled guide
├── scraped_data/                 # Raw scraped content
│   ├── all_exhibits.json
│   ├── exhibit_001.json
│   ├── exhibit_001.txt
│   └── ...
└── sample/                       # Sample saved webpage (reference)
```

## Requirements

- Python 3.8+
- playwright
- beautifulsoup4
- requests

## Notes

- The museum website (`816gcjq.com`) is a Vue.js single-page application, requiring a headless browser for scraping
- Some exhibits have official English translations; others required manual translation
- Translated sections are clearly marked with † in the final guide
- The scraped content is for educational and archival purposes

## License

This project is for educational purposes. The original content belongs to the 816 Underground Nuclear Military Engineering scenic area (816工程景区).

## See Also

- [816 Nuclear Military Plant - Wikipedia](https://en.wikipedia.org/wiki/816_Nuclear_Military_Plant)
- [Official Website](http://www.816gcjq.com) (Chinese)
