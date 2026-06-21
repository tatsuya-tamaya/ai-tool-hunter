# AI Tool Hunter — Automated AI Blog System

> Built by a 43-year-old in Japan with zero coding skills.

**Full story:** [I Built a Fully Automated AI Blog in 3 Days With Zero Coding Skills](https://ai-tool-hunter.com/built-automated-ai-blog-zero-coding-skills/)

---

## What This Does

Runs daily on a Windows VPS. Picks a keyword → generates a full review article with Claude API → sends a Discord notification for approval → publishes to WordPress, dev.to, and X automatically.

The only manual step: tap Publish or Skip on Discord. Takes 30 seconds.

## Real Numbers

| Metric | Value |
|--------|-------|
| Monthly cost | ~$57 |
| Articles per day | 1 |
| Coding skills required | Zero |
| Revenue (month 1) | $0 |

## Stack

- **Claude API** (Anthropic) — content generation
- **WordPress REST API** — publishing
- **Discord bot** — human approval workflow
- **dev.to API** — cross-posting
- **X (Twitter) API** — social sharing
- **pytrends** — keyword research (Google Trends)
- **Windows VPS** (Contabo) — hosting

## Setup

### 1. Install dependencies

```
pip install anthropic discord.py requests beautifulsoup4 pillow python-dotenv tweepy pytrends
```

### 2. Configure

```
cp config.env.example config.env
```

Fill in your API keys in `config.env`.

### 3. Run

```
python hunter.py
```

## How It Works

```
Keyword list
    ↓
Claude API generates article (WP HTML format)
    ↓
Save as WordPress draft
    ↓
Discord notification (Preview + Publish/Skip buttons)
    ↓
[Human approves — 30 seconds]
    ↓
Publish to WordPress + dev.to + X simultaneously
    ↓
Save keyword to used_keywords.json (no repeats)
```

## Keyword Strategy

- 30 seed keywords targeting: solopreneurs, no-code AI automation, budget AI tools
- Auto-refills via pytrends when seed list is exhausted
- Claude checks similarity to avoid duplicate topics

## Requirements

- Python 3.11+
- Windows or Linux VPS
- API keys: Anthropic, Discord Bot, WordPress App Password, dev.to, X (Twitter)

## Honest Warnings

- Something breaks almost every day
- Google sandbox is real — expect 3-6 months before organic traffic
- This is not a "set it and forget it" system. It needs daily checking.
- Revenue is not guaranteed. Mine is $0 after month 1.

## License

MIT — use it, modify it, break it, fix it.

---

*Questions? Open an issue or find me on [Threads](https://www.threads.net/@tamaya_auto)*
