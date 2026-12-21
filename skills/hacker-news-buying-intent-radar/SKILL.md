---
name: hacker-news-buying-intent-radar
description: Find developers on Hacker News and Lobsters who are asking for a tool, switching vendors or complaining about a competitor through the Hacker News Buying-Intent Lead Radar Apify Actor. Use when a user wants buying-intent leads, competitor complaints, Ask HN or Show HN threads or developer pain points from the last 1 to 168 hours as JSON with intentType, urgencyScore, painPoints and source URLs.
license: MIT
compatibility: Network access to https://api.apify.com or https://benthepythondev--hacker-news-buying-intent-radar.apify.actor. Python 3.9+ for the bundled script. A live run needs an Apify API token in APIFY_TOKEN or an Authorization Bearer header.
metadata:
  author: benthepythondev
  homepage: https://listingrail.com/tools/hacker-news-buying-intent-radar/
  version: "1.0.0"
---

# Hacker News Buying-Intent Lead Radar

## What this skill does

The [Hacker News Buying-Intent Lead Radar](https://apify.com/benthepythondev/hacker-news-buying-intent-radar) scans Hacker News comments, Ask HN threads, Show HN posts and optional Lobsters stories for software buying intent, then scores candidates with Gemini Flash-Lite. It returns one row per qualified lead with `intentType`, `urgencyScore`, `painPoints`, `budgetSignals`, `mentionedCompetitors`, `buyerProfile`, `url` and other fields.

The Actor reads the free official Algolia Hacker News API and public Lobsters JSON. It needs no Hacker News login, no proxy and no source API key. It is read-only and never posts, comments or replies.

## When to use it

Use this skill when a user asks for any of these:

- Hacker News or Lobsters leads from the last 1 to 168 hours, filtered by a keyword, phrase or competitor name.
- People asking for a tool, switching vendors, burning a competitor or evaluating an alternative on Ask HN, Show HN or HN comments.
- Buying-intent or competitor-pain research with a source URL per lead.
- A quick keyword scan where `intentType`, `urgencyScore`, `painPoints` and the source URL are the answer.

Do not use it for general Hacker News search across all time, private contact discovery, or outbound messaging. It returns public posts only, and `authorBioUrl` and `publicBusinessDomain` appear only when the author wrote that URL or domain in their public HN about bio.

## Workflow

1. **Check access.** Live calls need an Apify API token in `APIFY_TOKEN` (or an `Authorization: Bearer` header for the remote MCP endpoint). Never print the token or put it in a URL.
2. **Choose a path.**
   - MCP tool `scan_hacker_news_buying_intent` at `https://benthepythondev--hacker-news-buying-intent-radar.apify.actor/mcp` using the config in `mcp.json`. One call returns `leads`, `sourceStatus` and `summary` directly.
   - Apify-hosted MCP server at `https://mcp.apify.com/?tools=benthepythondev/hacker-news-buying-intent-radar` for clients that sign in with Apify OAuth. See the [Apify MCP documentation](https://docs.apify.com/mcp).
   - Bundled script `scripts/scan_keyword.py` for a local one-keyword run through the Actor REST API with a hard charge cap.
3. **Shape the call.** Pass one keyword or buying-intent phrase in `keywords` and an optional competitor in `competitorNames`. Keep `maxAgeHours` between 1 and 168, `minUrgencyScore` between 1 and 10, `maxLeads` between 1 and 50, and `maxItemsPerSource` between 1 and 500.
4. **State the cost before a paid run.** Server Actor MCP and HTTP requests charge `$0.006` per qualified lead returned and nothing for filtered noise, duplicates, status rows or errors. From 2026-12-22T04:40:24Z the Actor input interface charges `$0.01` per run start plus `$0.006` per qualified lead; the record active on 2026-12-21 was `$0.00005` per start plus `$0.0025` per result on the Free plan. Check the Actor page before a larger run. The bundled script defaults to `--max-charge-usd 0.03`.
5. **Read the result honestly.** Report each returned lead with `intentType`, `urgencyScore`, `painPoints` and `url`. If `leads` is empty, read `sourceStatus` to separate no matches from a fetch or classification error; never invent leads.

## Example MCP call

```json
{
  "name": "scan_hacker_news_buying_intent",
  "arguments": {
    "keywords": ["alternative to"],
    "competitorNames": ["Datadog"],
    "maxAgeHours": 24,
    "minUrgencyScore": 6,
    "maxLeads": 5
  }
}
```

## Bundled script

```bash
# Preview the request and cap without a token or spend
python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py --keyword "alternative to" --dry-run

# Live one-keyword run, printing one JSON line per lead
APIFY_TOKEN=... python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py \
  --keyword "alternative to" --competitor Datadog --min-urgency 6 --max-items 40
```

The script prints one JSON object per lead with exactly `intentType`, `urgencyScore`, `painPoints` and `url`. It passes `onlyNew: false` so a one-shot scan does not skip items saved by an earlier run.

## Inputs

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `keywords` | array of strings | built-in B2B phrases | One or more buying-intent phrases, up to 100. |
| `competitorNames` | array of strings | none | Competitor or tool names to watch, up to 50. |
| `productDescription` | string | none | Short description of the user's product and buyer to sharpen scoring. |
| `sources` | array of strings | `comment`, `ask_hn`, `show_hn` | Hacker News item types to scan. |
| `includeLobsters` | boolean | `false` | Also scan public Lobsters stories with a 2 second delay. |
| `maxAgeHours` | integer | `24` | Only items newer than this many hours, 1 to 168. |
| `minUrgencyScore` | integer | `6` | Minimum urgency score kept as a qualified lead, 1 to 10. |
| `maxLeads` | integer | `20` | Qualified leads returned in one MCP or Server Actor call, 1 to 50. |
| `maxItemsPerSource` | integer | `80` | Candidate items scanned per source, 1 to 500. |

## Output fields on each lead

| Field | Meaning |
| --- | --- |
| `intentType` | `buying_recommendation`, `competitor_burn`, `switching_vendor` or `tool_evaluation`. |
| `urgencyScore` | 1 to 10; only items at or above `minUrgencyScore` are returned and billed. |
| `painPoints` | Concrete friction points stated by the author. |
| `budgetSignals` | Explicit spend or team-scale clues stated by the author. |
| `mentionedCompetitors` | Software, cloud or SaaS vendors named in the item. |
| `buyerProfile` | One-line role or stack summary stated by the author, or null. |
| `authorBioUrl`, `publicBusinessDomain` | Present only when the author disclosed the URL or domain in their public HN about bio. |
| `url`, `title`, `author`, `text`, `source`, `createdAt` | Public post metadata and permalink. |
| `sourceStatus` | One free status row per source with `checked`, `qualified`, `filteredNoise`, `llmErrors` and `status`. |
| `summary` | `leadsReturned`, `leadsRequested`, `checked`, `stopReason`, `chargedUsd` and `llmCalls`. |

## Limits and traps

- Server Actor and MCP calls are stateless snapshots: `onlyNew` and `monitorName` apply only to the Actor input interface, where scheduled runs keep a per-monitor dedupe store of up to 5,000 seen IDs.
- One MCP call returns at most 50 leads and scans at most 500 items per source. Keep `maxLeads` small while testing.
- A zero-lead response is not proof that nothing matched. Read `sourceStatus` for `errorReason` or `llmErrors` first.
- The classifier sends candidate post text to Google Gemini Flash-Lite for scoring only.
- Public posts can include personal names or handles. You are the controller of what you collect and need a lawful basis under GDPR and similar laws. Avoid unsolicited outreach.
- This is an independent product and is not affiliated with or endorsed by Hacker News, Y Combinator or Lobsters.

## Files

| Path | Use |
| --- | --- |
| `../../README.md` | Setup, pricing, sample output and verification steps. |
| `../../mcp.json` | Minimal remote MCP config for the Server Actor endpoint. |
| `scripts/scan_keyword.py` | Zero-dependency Python example with `--dry-run` and a charge cap. |
| `examples/sample-output.json` | Seven real lead summaries from public run `DZC2HKfWklZOYz7ep`. |

## Attribution

Built by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Live Actor, pricing and input schema: [Hacker News Scraper: Buying-Intent & Competitor Lead Radar](https://apify.com/benthepythondev/hacker-news-buying-intent-radar).
