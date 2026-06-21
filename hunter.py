"""
AI Tool Hunter - Automated AI Blog System
=========================================
Built by a 43-year-old in Japan with zero coding skills.
Full story: https://ai-tool-hunter.com/built-automated-ai-blog-zero-coding-skills/

Stack:
- Claude API (Anthropic) for content generation
- WordPress REST API for publishing
- Discord bot for human approval workflow
- dev.to API for cross-posting
- X (Twitter) API for social sharing
- Windows VPS (Contabo) for hosting

Monthly cost: ~$57
Articles per day: 1 (fully automated)
Coding skills required: Zero (I had none when I started)

Setup:
1. Copy config.env.example to config.env
2. Fill in your API keys
3. Run: python hunter.py
"""

import sys
import os
import psutil

def check_already_running():
    current_pid = os.getpid()
    for proc in psutil.process_iter(['pid', 'cmdline']):
        if proc.info['pid'] == current_pid:
            continue
        cmdline = proc.info.get('cmdline') or []
        if any('hunter.py' in c for c in cmdline):
            print('Already running (PID ' + str(proc.info['pid']) + '). Exiting.')
            sys.exit(0)

check_already_running()

import re
import json
import time
import base64
import random
import asyncio
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
import discord
from discord.ui import Button, View, Modal, TextInput
from dotenv import dotenv_values

try:
    from pytrends.request import TrendReq
    PYTRENDS_AVAILABLE = True
except Exception:
    PYTRENDS_AVAILABLE = False

# ---- CONFIG ----
CONFIG_PATH = r"config.env"  # Put your config.env in the same directory
USED_KEYWORDS_PATH = r"used_keywords.json"
MERMAID_IMG_DIR = r"."

def load_config():
    return dotenv_values(CONFIG_PATH)

# ---- KEYWORD LIST (SEED) ----
SEED_KEYWORDS = [
    "automate WordPress blog with AI no coding",
    "AI content pipeline for solopreneurs",
    "auto publish blog posts with Claude API",
    "Python blog automation for beginners Windows",
    "how to automate blog posting with AI",
    "AI writing automation under 50 dollars month",
    "no code blog automation solopreneur",
    "automate devto publishing with Python",
    "Claude API vs ChatGPT API for content creation",
    "best AI writing tools for solopreneurs 2025",
    "Jasper alternatives under 20 dollars month",
    "cheapest AI content tools that actually work",
    "AI tools worth paying for solopreneur",
    "no wrapper AI tools comparison",
    "Claude API cost breakdown real usage",
    "run Python automation on Windows VPS",
    "Contabo VPS for AI automation review",
    "Windows Task Scheduler Python automation guide",
    "WordPress REST API Python tutorial beginners",
    "Discord bot approval workflow Python Windows",
    "build passive income blog with AI 2025",
    "solopreneur AI stack under 100 dollars month",
    "one person blog automation real results",
    "AI blog monetization timeline realistic",
    "affiliate marketing with AI content blog",
    "I built automated blog with AI results",
    "AI blog automation mistakes to avoid",
    "how long to make money AI blog honest",
    "automated blog Google sandbox how long",
    "no code AI automation daily errors fixes",
]

def load_used_keywords():
    if os.path.exists(USED_KEYWORDS_PATH):
        with open(USED_KEYWORDS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_used_keyword(keyword):
    used = load_used_keywords()
    used.append(keyword)
    with open(USED_KEYWORDS_PATH, "w", encoding="utf-8") as f:
        json.dump(used, f, ensure_ascii=False)

def is_too_similar(new_kw, used_keywords, anthropic_key):
    if not used_keywords:
        return False
    used_str = "\n".join(used_keywords[-30:])
    prompt = (
        "You are an SEO expert. Check if this new keyword is too similar to any of the used keywords.\n"
        "New keyword: " + new_kw + "\n"
        "Used keywords:\n" + used_str + "\n\n"
        "Answer ONLY: YES or NO"
    )
    headers = {
        "x-api-key": anthropic_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    body = {
        "model": "claude-haiku-4-5-20251001",
        "max_tokens": 10,
        "messages": [{"role": "user", "content": prompt}]
    }
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=body, timeout=15)
        r.raise_for_status()
        data = r.json()
        answer = data["content"][0]["text"].strip().upper()
        return "YES" in answer
    except Exception:
        return False

def get_trending_keywords(anthropic_key):
    new_keywords = []
    if PYTRENDS_AVAILABLE:
        try:
            pytrends = TrendReq(hl="en-US", tz=360)
            seed_terms = ["AI automation", "no code AI", "solopreneur AI tools", "AI blog automation"]
            for term in seed_terms:
                pytrends.build_payload([term], cat=0, timeframe="now 7-d", geo="", gprop="")
                related = pytrends.related_queries()
                if term in related and related[term]["top"] is not None:
                    rows = related[term]["top"]["query"].tolist()
                    new_keywords.extend(rows[:5])
        except Exception as e:
            print("pytrends error: " + str(e))
    if not new_keywords:
        headers = {
            "x-api-key": anthropic_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        prompt = (
            "Generate 20 new SEO keywords for a blog targeting non-technical solopreneurs building AI automation on a budget.\n"
            "Niche: AI tools, no-code automation, solopreneur productivity, Windows VPS, budget AI stack.\n"
            "Requirements: medium search volume, low competition, buyer intent or informational.\n"
            "Output ONLY a JSON array of strings. No explanation."
        )
        body = {
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": 800,
            "messages": [{"role": "user", "content": prompt}]
        }
        try:
            r = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=body, timeout=30)
            r.raise_for_status()
            data = r.json()
            text = data["content"][0]["text"].strip()
            text = re.sub(r"^```json\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
            new_keywords = json.loads(text)
        except Exception as e:
            print("Keyword generation error: " + str(e))
    return new_keywords

def pick_keyword(anthropic_key):
    used = load_used_keywords()
    available = [kw for kw in SEED_KEYWORDS if kw not in used]
    if not available:
        print("Seed keywords exhausted. Fetching new keywords...")
        available = get_trending_keywords(anthropic_key)
        available = [kw for kw in available if kw not in used]
    for kw in available:
        if not is_too_similar(kw, used, anthropic_key):
            return kw
    if available:
        return available[0]
    return None

def keyword_to_tool_dict(keyword):
    return {
        "name": keyword,
        "tagline": keyword,
        "description": "",
        "url": "",
        "website": "",
        "comments": {"edges": []}
    }

# ---- AFFILIATE SCAN ----
def check_affiliate_link(website_url):
    if not website_url:
        return None
    keywords = ["affiliate", "partner", "referral", "ambassador", "commission"]
    try:
        r = requests.get(website_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.find_all("a", href=True)
        for link in links:
            href = link.get("href", "").lower()
            text = link.get_text().lower()
            for kw in keywords:
                if kw in href or kw in text:
                    return link.get("href")
    except Exception:
        pass
    return None

# ---- SCREENSHOT API ----
def take_screenshot(url, tool_name, api_key):
    if not api_key or not url:
        return None
    try:
        safe_name = re.sub(r"[^a-zA-Z0-9]", "_", tool_name)[:30]
        output_path = os.path.join(MERMAID_IMG_DIR, "screenshot_" + safe_name + ".png")
        params = {
            "access_key": api_key,
            "url": url,
            "viewport_width": "1280",
            "viewport_height": "800",
            "format": "png",
            "block_ads": "true",
            "delay": "2"
        }
        r = requests.get("https://api.screenshotone.com/take", params=params, timeout=30)
        if r.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(r.content)
            return output_path
    except Exception as e:
        print("Screenshot error: " + str(e))
    return None

# ---- SYSTEM PROMPTS ----
WP_SYSTEM_PROMPT = """# Role
You are a brutally honest solopreneur who built a fully automated AI blog with zero coding skills, running on $50-60/month. You write for English-speaking freelancers and solopreneurs (ages 25-45) who are drowning in subscription costs and tired of AI hype.

# ABSOLUTE RULES - NEVER VIOLATE THESE
RULE 1: NEVER use these words: "revolutionize" "game-changer" "seamless" "powerful" "robust" "innovative" "leverage" "unleash" "cutting-edge" "state-of-the-art"
RULE 2: NEVER translate or summarize official site descriptions. Write YOUR OWN analysis.
RULE 3: NEVER write generic use cases. Every example must name a SPECIFIC person with a SPECIFIC problem and SPECIFIC numbers.
RULE 4: NEVER hedge the verdict. Pick a side: BUY, SKIP, or WAIT. No "it depends."
RULE 5: NEVER end with enthusiasm or exclamation marks.
RULE 6: ALWAYS include real dollar amounts, real time savings numbers, real comparisons.
RULE 7: Output ONLY raw HTML. No ```html blocks. No Japanese text. No <img> tags.
RULE 8: The article MUST be written from keyword-based search intent. The keyword is the reader's exact question. Answer it directly and honestly.

# E-E-A-T Requirements (Mandatory in Every Article)
- Include at least ONE specific failure, limitation, or caveat
- Include at least ONE specific scenario where the FREE alternative is sufficient
- Include at least ONE real cost calculation with actual numbers
- Write as someone who has TESTED this, not as someone who read the marketing page

# Tone
- Dry, direct, mildly sarcastic
- First person singular: "I tested" "I would not pay for" "The case for this is narrow"
- Short paragraphs. Maximum 3 sentences each.
- No em-dashes used decoratively. No filler transitions.

# Output: Raw HTML only. No markdown. No Japanese."""

DEVTO_AND_TWEETS_SYSTEM_PROMPT = """You are an expert content repurposer. Take the raw HTML product review and condense it into formats for developer and solopreneur audiences.

Maintain the original review tone: dry, direct, cynical, no hype, no exclamation marks.

Output a SINGLE strictly valid JSON object. No ```json blocks. No preamble.

{
  "dev_to_markdown": "600-800 word markdown summary",
  "x_tweet_1": "Hook tweet with scores, no URL, max 240 chars",
  "x_tweet_2": "3 bullets + link, no hashtags, max 200 chars",
  "x_tweet_3": "Who should SKIP + link, max 280 chars"
}"""

# ---- CLAUDE API ----
def call_claude(system_prompt, user_prompt, anthropic_key, model="claude-opus-4-6", max_tokens=8192, timeout=240):
    headers = {
        "x-api-key": anthropic_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}]
    }
    r = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=body, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    blocks = [b["text"] for b in data["content"] if b["type"] == "text"]
    return blocks[-1] if blocks else ""

# ---- SEO TITLE GENERATION ----
def generate_seo_title(keyword, wp_html, anthropic_key):
    soup_match = re.search(r'<h[12][^>]*>(.*?)</h[12]>', wp_html, re.IGNORECASE | re.DOTALL)
    if soup_match:
        raw_title = re.sub(r'<[^>]+>', '', soup_match.group(1)).strip()
        if len(raw_title) > 20 and len(raw_title) <= 90:
            return raw_title

    headers = {
        "x-api-key": anthropic_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    prompt = (
        "Create one SEO blog post title for this keyword: \"" + keyword + "\"\n"
        "Rules:\n"
        "- Must contain the keyword naturally\n"
        "- 50-65 characters max\n"
        "- No clickbait, no hype words\n"
        "- Honest, direct, specific\n"
        "- No quotes around the title\n"
        "Output ONLY the title. Nothing else."
    )
    body = {
        "model": "claude-haiku-4-5-20251001",
        "max_tokens": 100,
        "messages": [{"role": "user", "content": prompt}]
    }
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=body, timeout=15)
        r.raise_for_status()
        data = r.json()
        title = data["content"][0]["text"].strip().strip('"').strip("'").strip()
        return title[:90]
    except Exception as e:
        print("Title generation error: " + str(e))
        return keyword[:90]

# ---- WORDPRESS ----
def upload_image_to_wordpress(image_path, wp_url, wp_user, wp_password):
    with open(image_path, "rb") as f:
        img_data = f.read()
    filename = os.path.basename(image_path)
    ext = filename.lower().split(".")[-1]
    content_type = "image/jpeg" if ext in ["jpg", "jpeg"] else "image/png"
    headers = {
        "Content-Disposition": "attachment; filename=" + filename,
        "Content-Type": content_type
    }
    r = requests.post(
        wp_url.rstrip("/") + "/wp-json/wp/v2/media",
        headers=headers,
        data=img_data,
        auth=(wp_user, wp_password),
        timeout=120
    )
    if r.status_code == 201:
        return r.json().get("source_url")
    return None

def save_wordpress_draft(tool, html_content, wp_url, wp_user, wp_password, seo_title=None):
    title = seo_title if seo_title else tool["name"][:90]
    data = {
        "title": title,
        "content": html_content,
        "status": "draft",
        "tags": []
    }
    r = requests.post(
        wp_url.rstrip("/") + "/wp-json/wp/v2/posts",
        json=data,
        auth=(wp_user, wp_password),
        timeout=30
    )
    r.raise_for_status()
    post = r.json()
    return post["id"], post["link"]

def publish_wordpress_post(post_id, wp_url, wp_user, wp_password, html_content=None):
    data = {"status": "publish"}
    if html_content:
        data["content"] = html_content
    r = requests.post(
        wp_url.rstrip("/") + "/wp-json/wp/v2/posts/" + str(post_id),
        json=data,
        auth=(wp_user, wp_password),
        timeout=30
    )
    r.raise_for_status()
    return r.json().get("link")

# ---- DEV.TO ----
def post_to_devto(tool, markdown_content, canonical_url, devto_key, seo_title=None):
    title = seo_title if seo_title else tool["name"][:90]
    body = markdown_content[:8000] if markdown_content else ""
    data = {
        "article": {
            "title": title,
            "body_markdown": body,
            "published": True,
            "canonical_url": canonical_url,
            "tags": ["ai", "tools", "productivity", "automation"]
        }
    }
    headers = {"api-key": devto_key, "Content-Type": "application/json"}
    r = requests.post("https://dev.to/api/articles", json=data, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json().get("url")

# ---- X (TWITTER) ----
def post_to_x(tool, wp_url, tweet1_text, tweet2_text, scorecard_path, x_config, tweet3_text=None):
    import tweepy
    auth = tweepy.OAuth1UserHandler(
        x_config["API_KEY"], x_config["API_SECRET"],
        x_config["ACCESS_TOKEN"], x_config["ACCESS_SECRET"]
    )
    api_v1 = tweepy.API(auth)
    client = tweepy.Client(
        consumer_key=x_config["API_KEY"], consumer_secret=x_config["API_SECRET"],
        access_token=x_config["ACCESS_TOKEN"], access_token_secret=x_config["ACCESS_SECRET"]
    )
    media_id = None
    if scorecard_path and os.path.exists(scorecard_path):
        try:
            media = api_v1.media_upload(filename=scorecard_path)
            media_id = media.media_id
        except Exception as e:
            print("Media upload error: " + str(e))

    tweet1_text = (tweet1_text or ("Reviewed: " + tool["name"] + " \u2b07\ufe0f"))[:280]
    if media_id:
        r1 = client.create_tweet(text=tweet1_text, media_ids=[str(media_id)])
    else:
        r1 = client.create_tweet(text=tweet1_text)
    tweet_id = r1.data["id"]

    tweet2_final = (tweet2_text or ("Full review -> " + wp_url))[:280]
    r2 = client.create_tweet(text=tweet2_final, in_reply_to_tweet_id=tweet_id)
    tweet2_id = r2.data["id"]

    if tweet3_text:
        client.create_tweet(text=tweet3_text[:280], in_reply_to_tweet_id=tweet2_id)

# ---- DISCORD BOT ----
class ImpressionModal(Modal, title="Add Your Impression"):
    impression = TextInput(
        label="Your impression (Japanese OK)",
        style=discord.TextStyle.paragraph,
        placeholder="e.g. This tool looks useful but expensive...",
        required=True,
        max_length=300
    )
    def __init__(self, callback_fn):
        super().__init__()
        self.callback_fn = callback_fn
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer()
        await self.callback_fn(self.impression.value)

class PublishView(View):
    def __init__(self, publish_fn, auto_publish_fn, timeout_seconds=43200):
        super().__init__(timeout=timeout_seconds)
        self.publish_fn = publish_fn
        self.auto_publish_fn = auto_publish_fn
        self.done = False
    @discord.ui.button(label="Publish with Impression", style=discord.ButtonStyle.primary)
    async def with_impression(self, interaction: discord.Interaction, button: Button):
        modal = ImpressionModal(callback_fn=self.publish_fn)
        await interaction.response.send_modal(modal)
        self.done = True
        self.stop()
    @discord.ui.button(label="Publish Now (no impression)", style=discord.ButtonStyle.secondary)
    async def without_impression(self, interaction: discord.Interaction, button: Button):
        await interaction.response.defer()
        await self.auto_publish_fn(impression=None)
        self.done = True
        self.stop()
    async def on_timeout(self):
        if not self.done:
            await self.auto_publish_fn(impression=None)

class HunterBot(discord.Client):
    def __init__(self, config, tool, wp_html, devto_md, tweet1, tweet2, tweet3,
                 post_id, wp_link, score, ja_summary, affiliate_url, scorecard_path,
                 pillow_scores, seo_title=None):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.cfg = config
        self.tool = tool
        self.wp_html = wp_html
        self.devto_md = devto_md
        self.tweet1 = tweet1
        self.tweet2 = tweet2
        self.tweet3 = tweet3
        self.post_id = post_id
        self.wp_link = wp_link
        self.score = score
        self.ja_summary = ja_summary
        self.affiliate_url = affiliate_url
        self.scorecard_path = scorecard_path
        self.pillow_scores = pillow_scores
        self.seo_title = seo_title
        self.ready_fired = False
        self.publish_fired = False

    async def on_ready(self):
        if self.ready_fired:
            return
        self.ready_fired = True
        channel_id = int(self.cfg.get("DISCORD_CHANNEL_ID", "0"))
        affiliate_status = "YES: " + str(self.affiliate_url) if self.affiliate_url else "None found"
        scores_str = (
            "Innovation:" + str(self.pillow_scores.get("innovation", "?")) +
            " ROI:" + str(self.pillow_scores.get("roi", "?")) +
            " No-Wrap:" + str(self.pillow_scores.get("no_wrapper", "?")) +
            " Wallet:" + str(self.pillow_scores.get("wallet", "?"))
        )
        embed = discord.Embed(title="[AI Tool Hunter] " + self.tool["name"], color=0x00FF88)
        embed.add_field(name="Overall Score", value=self.score, inline=True)
        embed.add_field(name="Affiliate", value=affiliate_status, inline=True)
        embed.add_field(name="4-Axis Scores", value=scores_str, inline=False)
        embed.add_field(name="SEO Title", value=self.seo_title or "N/A", inline=False)
        embed.add_field(name="Draft URL", value=self.wp_link, inline=False)
        channel = self.get_channel(channel_id)
        if channel is None:
            channel = await self.fetch_channel(channel_id)

        async def publish_with_impression(impression_text):
            en_impression = impression_text
            pub_url = publish_wordpress_post(
                self.post_id, self.cfg["WP_URL"],
                self.cfg["WP_USER"], self.cfg["WP_APP_PASSWORD"], self.wp_html
            )
            await self._post_publish(channel, pub_url, self.wp_html)

        async def auto_publish(impression=None):
            pub_url = publish_wordpress_post(
                self.post_id, self.cfg["WP_URL"],
                self.cfg["WP_USER"], self.cfg["WP_APP_PASSWORD"], self.wp_html
            )
            await self._post_publish(channel, pub_url, self.wp_html)

        view = PublishView(publish_fn=publish_with_impression, auto_publish_fn=auto_publish)
        await channel.send(embed=embed, view=view)

    async def _post_publish(self, channel, pub_url, final_html):
        if self.publish_fired:
            return
        self.publish_fired = True
        devto_wait = random.randint(300, 900)
        await asyncio.sleep(devto_wait)
        devto_url = post_to_devto(
            self.tool, self.devto_md, pub_url,
            self.cfg["DEVTO_API_KEY"], seo_title=self.seo_title
        )
        x_wait = random.randint(180, 600)
        await asyncio.sleep(x_wait)
        x_config = {
            "API_KEY": self.cfg.get("X_API_KEY", ""),
            "API_SECRET": self.cfg.get("X_API_SECRET", ""),
            "ACCESS_TOKEN": self.cfg.get("X_ACCESS_TOKEN", ""),
            "ACCESS_SECRET": self.cfg.get("X_ACCESS_TOKEN_SECRET", "")
        }
        try:
            post_to_x(
                self.tool, pub_url,
                self.tweet1, self.tweet2,
                self.scorecard_path, x_config,
                tweet3_text=self.tweet3
            )
            x_status = "OK"
        except Exception as e:
            x_status = "ERROR: " + str(e)
        save_used_keyword(self.tool["name"])
        embed = discord.Embed(title="Published: " + self.tool["name"], color=0x0088FF)
        embed.add_field(name="WordPress", value=pub_url or "ERROR", inline=False)
        embed.add_field(name="dev.to", value=devto_url or "ERROR", inline=False)
        embed.add_field(name="X", value=x_status, inline=False)
        await channel.send(embed=embed)
        await self.close()

# ---- MAIN ----
def run():
    cfg = load_config()

    keyword = pick_keyword(cfg["ANTHROPIC_API_KEY"])
    if not keyword:
        print("No available keywords. All used or too similar.")
        return

    print("Selected keyword: " + keyword)
    tool = keyword_to_tool_dict(keyword)

    affiliate_url = None
    screenshot_local_path = None
    screenshot_wp_url = None

    print("Generating WordPress article...")
    prompt = (
        "# KEYWORD TO TARGET\n"
        "Keyword: " + keyword + "\n\n"
        "# Your Task\n"
        "Write a full article targeting this EXACT keyword. Answer it directly, honestly, with real numbers.\n\n"
        "# Mandatory\n"
        "1. Title must naturally contain the keyword\n"
        "2. First paragraph must directly address what the keyword searcher wants\n"
        "3. Include at least one failure or limitation\n"
        "4. Include free alternative comparison\n"
        "5. Include real cost calculation\n\n"
        "Write the full WordPress HTML article now. Follow ALL RULES. No exceptions."
    )
    raw_wp = call_claude(WP_SYSTEM_PROMPT, prompt, cfg["ANTHROPIC_API_KEY"])
    raw_wp = re.sub(r"^```html\s*", "", raw_wp.strip())
    raw_wp = re.sub(r"\s*```$", "", raw_wp.strip())
    wp_html = raw_wp.strip()

    # Extract scores
    scores = {"innovation": 5, "roi": 5, "no_wrapper": 5, "wallet": 5}
    try:
        from bs4 import BeautifulSoup as BS
        soup = BS(wp_html, "html.parser")
        strong_tags = soup.find_all("strong")
        extracted = []
        for tag in strong_tags:
            text = tag.get_text().strip()
            match = re.search(r"(\d+)", text)
            if match:
                extracted.append(int(match.group(1)))
        if len(extracted) >= 4:
            scores["innovation"] = extracted[0]
            scores["roi"] = extracted[1]
            scores["no_wrapper"] = extracted[2]
            scores["wallet"] = extracted[3]
    except Exception:
        pass

    avg = round(sum(scores.values()) / len(scores), 1)
    score = str(avg) + "/10"

    seo_title = generate_seo_title(keyword, wp_html, cfg["ANTHROPIC_API_KEY"])
    print("SEO Title: " + seo_title)

    post_id, wp_link = save_wordpress_draft(
        tool, wp_html, cfg["WP_URL"], cfg["WP_USER"], cfg["WP_APP_PASSWORD"],
        seo_title=seo_title
    )
    print("Draft saved: " + wp_link)

    # Generate dev.to and tweets
    user_content = (
        "- Tool Name: " + keyword + "\n"
        "- TARGET_LINK: " + wp_link + "\n"
        "- WordPress URL: " + wp_link + "\n\n"
        "Raw HTML Content:\n" + wp_html[:4000]
    )
    raw = call_claude(
        DEVTO_AND_TWEETS_SYSTEM_PROMPT, user_content,
        cfg["ANTHROPIC_API_KEY"], model="claude-haiku-4-5-20251001",
        max_tokens=1500, timeout=60
    )
    try:
        raw = re.sub(r"^```json\s*", "", raw.strip())
        raw = re.sub(r"\s*```$", "", raw.strip())
        data = json.loads(raw)
        devto_md = data.get("dev_to_markdown", "")
        tweet1 = data.get("x_tweet_1", "")[:280]
        tweet2 = data.get("x_tweet_2", "")[:280]
        tweet3 = data.get("x_tweet_3", "")[:280]
    except Exception as e:
        print("JSON parse error: " + str(e))
        devto_md, tweet1, tweet2, tweet3 = "", "", "", ""

    ja_summary = keyword

    # Scorecard image
    safe_name = re.sub(r"[^a-zA-Z0-9]", "_", keyword)[:30]
    scorecard_path = os.path.join(MERMAID_IMG_DIR, "scorecard_" + safe_name + ".png")
    scorecard_path = None  # Skip for simplicity in public version

    bot = HunterBot(
        config=cfg, tool=tool, wp_html=wp_html,
        devto_md=devto_md, tweet1=tweet1, tweet2=tweet2, tweet3=tweet3,
        post_id=post_id, wp_link=wp_link, score=score,
        ja_summary=ja_summary, affiliate_url=affiliate_url,
        scorecard_path=scorecard_path, pillow_scores=scores,
        seo_title=seo_title
    )
    bot.run(cfg["DISCORD_BOT_TOKEN"])

if __name__ == "__main__":
    run()
