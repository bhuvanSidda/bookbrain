# BookBrain

CLI bookmark manager that saves URLs with AI-generated summaries and tags. Uses Gemini to understand page content and SQLite FTS5 for fast full-text search — find bookmarks later using vague descriptions.

## Setup

```bash
# Clone and install
git clone https://github.com/yourusername/bookbrain.git
cd bookbrain
uv sync

# Add your Gemini API key
echo "GEMINI_API_KEY=your-key-here" > .env
```

Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Usage

### Save a bookmark

```bash
bb save <url> [optional note]
```

Fetches the page, sends content to Gemini, and stores the URL with an AI-generated title, summary, and tags.

```
$ bb save "https://paulgraham.com/greatwork.html" "PG essay"
Fetching https://paulgraham.com/greatwork.html...
Saved: How to Do Great Work
Tags: great work, ambition, career advice, self-improvement, curiosity, innovation
Summary: This guide outlines a "recipe" for ambitious individuals to achieve great work...
```

Re-saving the same URL updates the existing bookmark.

### Search bookmarks

```bash
bb search <query>
```

Full-text search across titles, summaries, tags, and notes. Works with vague descriptions.

```
$ bb search "essay about ambition"
[1] How to Do Great Work
    https://paulgraham.com/greatwork.html
    This guide outlines a "recipe" for ambitious individuals to achieve great work...
    tags: great work, ambition, career advice, self-improvement, curiosity, innovation
    note: PG essay
```

### List all bookmarks

```bash
bb list
```

Shows all bookmarks, newest first.

### Filter by tag

```bash
bb tag <tagname>
```

```
$ bb tag database
[2] SQLite Database
    https://en.wikipedia.org/wiki/SQLite
    ...
    tags: sqlite, embedded database, relational database, sql, open source
```

### Recent bookmarks

```bash
bb recent
```

Shows the last 10 bookmarks.

### Open in browser

```bash
bb open <id>
```

Opens the bookmark URL in your default browser.

### Delete a bookmark

```bash
bb delete <id>
```

## How it works

1. `bb save` fetches the page with `requests`, strips non-content HTML (scripts, nav, footer) with BeautifulSoup, and truncates to 8000 chars
2. The text is sent to Gemini 2.5 Flash in JSON mode, which returns a title, 2-3 sentence summary, and 3-6 tags
3. Everything is stored in a local SQLite database with FTS5 full-text indexing
4. FTS5 triggers keep the search index in sync on insert, update, and delete
5. `bb search` uses FTS5 MATCH queries ranked by relevance

## File structure

```
bookbrain/
├── pyproject.toml    # deps + `bb` entry point
├── cli.py            # argparse, 7 subcommands
├── db.py             # SQLite + FTS5 + triggers
├── fetcher.py        # page fetch + Gemini summarization
├── .env              # GEMINI_API_KEY
└── bookbrain.db      # created on first run
```

## Requirements

- Python >= 3.9
- [uv](https://docs.astral.sh/uv/) package manager
- Gemini API key
