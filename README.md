# Hacker News Buying-Intent Lead Radar: MCP and Agent Skill starter

Find developers on Hacker News and Lobsters who are asking for a tool, switching vendors or complaining about a competitor, from an AI agent. This repository packages the [Hacker News Scraper: Buying-Intent & Competitor Lead Radar](https://apify.com/benthepythondev/hacker-news-buying-intent-radar) Apify Actor as a minimal MCP server config, a portable Agent Skill and a zero-dependency Python example that runs one keyword and prints `intentType`, `urgencyScore`, `painPoints` and the source URL.

The Actor reads the free official Algolia Hacker News API and public Lobsters JSON, drops dead and deleted items, filters noise, and scores candidates with Gemini Flash-Lite. Server Actor MCP calls return up to 20 qualified leads by default (maximum 50), one free `sourceStatus` row per source and a `summary`. Each returned lead costs `$0.006`; filtered noise, duplicates, status rows and errors cost `$0`.

## Quick start

1. Get an Apify API token from [Apify Console Integrations](https://console.apify.com/settings/integrations) and export it as `APIFY_TOKEN`. New to Apify? [Create an account](https://apify.com/?fpr=qolupv). I may earn a commission at no extra cost to you.
2. Add the remote MCP server from [mcp.json](mcp.json) to Claude Desktop, Claude Code, Cursor or another client that reads `mcpServers` and sends bearer headers.
3. Install the Agent Skill in Claude Code, Cursor, Codex or Gemini CLI:

```bash
npx skills add benthepythondev00/hacker-news-buying-intent-radar-skill --skill hacker-news-buying-intent-radar -y
```

Or copy `skills/hacker-news-buying-intent-radar/SKILL.md` into your skills directory. The layout follows [Apify Agent Skills](https://github.com/apify/agent-skills).

4. Run the Python example with one keyword:

```bash
# Preview the exact request and cap, no token or spend
python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py --keyword "alternative to" --dry-run

# Live scan, printing one JSON line per lead
APIFY_TOKEN=... python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py \
  --keyword "alternative to" --competitor Datadog --min-urgency 6 --max-items 40
```

Sample output from public run `DZC2HKfWklZOYz7ep` (dataset `dfGwcVzceUREe7v4x`, 2026-12-12; 173 items checked, 7 qualified leads, 3 status rows):

```json
{"intentType": "switching_vendor", "urgencyScore": 8, "painPoints": ["GitHub-hosted macOS arm64 runners failing to pick up jobs", "Capacity constraints causing 46% of macOS CI jobs to be cancelled", "Slowed down build verification process"], "url": "https://news.ycombinator.com/item?id=50851154"}
{"intentType": "buying_recommendation", "urgencyScore": 7, "painPoints": ["Complexity of Kubernetes"], "url": "https://news.ycombinator.com/item?id=50860461"}
```

The full seven lead summaries are in [skills/hacker-news-buying-intent-radar/examples/sample-output.json](skills/hacker-news-buying-intent-radar/examples/sample-output.json).

## MCP configuration

[mcp.json](mcp.json) points at the Server Actor MCP endpoint:

```json
{
  "mcpServers": {
    "hacker-news-buying-intent-radar": {
      "type": "http",
      "url": "https://benthepythondev--hacker-news-buying-intent-radar.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

Replace `YOUR_APIFY_TOKEN` or pass the token with your client's secret or environment variable. The endpoint exposes one tool, `scan_hacker_news_buying_intent`, which returns `leads`, `sourceStatus` and `summary` in one response. On 2026-12-21 the endpoint answered the MCP initialize and tools/list handshake with that single tool.

For OAuth clients such as ChatGPT connectors or Claude Desktop without a bearer header, use the Apify-hosted MCP server at `https://mcp.apify.com/?tools=benthepythondev/hacker-news-buying-intent-radar`. It exposes the Actor as `benthepythondev--hacker-news-buying-intent-radar` plus run helper tools. See the [Apify MCP documentation](https://docs.apify.com/mcp) for client setup and the [Apify agent-skills catalog](https://github.com/apify/agent-skills) for skill installation conventions.

Example tool call:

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

## What one call returns

Every lead carries the same fields as an Actor dataset row:

| Field | Meaning |
| --- | --- |
| `intentType` | `buying_recommendation`, `competitor_burn`, `switching_vendor` or `tool_evaluation`. |
| `urgencyScore` | 1 to 10; only items at or above `minUrgencyScore` are returned and billed. |
| `painPoints` | Concrete friction points stated by the author. |
| `budgetSignals` | Explicit spend or team-scale clues stated by the author. |
| `mentionedCompetitors` | Software, cloud or SaaS vendors named in the item. |
| `buyerProfile` | One-line role or stack summary stated by the author, or null. |
| `authorBioUrl`, `publicBusinessDomain` | Present only when the author disclosed that URL or domain in their public HN about bio. |
| `url`, `title`, `author`, `text`, `source`, `createdAt` | Public post metadata and permalink. |

The response also includes `sourceStatus` (one free row per source with `checked`, `qualified`, `filteredNoise`, `llmErrors` and `status`) and `summary` (`leadsReturned`, `leadsRequested`, `checked`, `stopReason`, `chargedUsd` and `llmCalls`). A zero-lead answer should be checked against `sourceStatus` before reporting no matches.

## Inputs

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `keywords` | array of strings | built-in B2B phrases | Keywords or buying-intent phrases searched on HN comments and used to pre-filter stories, up to 100. |
| `competitorNames` | array of strings | none | Competitor or tool names to watch, up to 50. |
| `productDescription` | string | none | Short description of your product and buyer to sharpen scoring. |
| `sources` | array of strings | `comment`, `ask_hn`, `show_hn` | Hacker News item types to scan. |
| `includeLobsters` | boolean | `false` | Also scan public Lobsters stories with a 2 second delay. |
| `maxAgeHours` | integer | `24` | Only items newer than this many hours, 1 to 168. |
| `minUrgencyScore` | integer | `6` | Minimum 1 to 10 urgency score kept as a qualified lead. |
| `maxLeads` | integer | `20` | Qualified leads returned in one MCP or Server Actor call, 1 to 50. |
| `maxItemsPerSource` | integer | `80` | Candidate items scanned per source, 1 to 500. |

Server Actor and MCP calls are stateless snapshots. For a deduplicated daily monitor, use the [Actor input interface](https://apify.com/benthepythondev/hacker-news-buying-intent-radar) with `onlyNew: true` and a stable `monitorName`; each monitor stores up to 5,000 seen IDs. The Python example calls the REST input interface with `onlyNew: false` for a one-shot keyword scan and defaults to 40 candidate items per source.

## Pricing and limits

Pricing was checked on 2026-12-21 against the live Store record. The active pricing entry (started 2026-08-02) charged `$0.00005` per run start plus `$0.0025` per result on the Free plan, with plan discounts. A zero-noise pricing entry starts 2026-12-22T04:40:24Z at `$0.01` per run start plus `$0.006` per qualified lead, flat across plans. Server Actor MCP and HTTP requests skip the run start and charge `$0.006` per qualified lead returned. Filtered noise, duplicates, `[dead]` or `[deleted]` items, per-source status rows, classifier errors and Lobsters fallback rows cost `$0`. Check the [Actor pricing page](https://apify.com/benthepythondev/hacker-news-buying-intent-radar/pricing) before a larger run.

The Python example defaults to `--max-charge-usd 0.03`, enough for the `$0.01` start plus three qualified leads at the new rate, and passes that value as both `maxChargeUsd` in the input and `maxTotalChargeUsd` in the request URL.

Limits to state plainly: one MCP call returns at most 50 leads and scans at most 500 items per source. No Hacker News login, proxy or source API key is needed. The Radar is read-only and never posts, comments or replies. `authorBioUrl` and `publicBusinessDomain` are returned only when the author disclosed them in their public HN about bio. Public rows can include personal names or handles; you are the controller of what you collect and need a lawful basis under GDPR and similar laws, and you should avoid unsolicited outreach. This is an independent product and is not affiliated with or endorsed by Hacker News, Y Combinator or Lobsters.

## Files

| Path | Contents |
| --- | --- |
| [mcp.json](mcp.json) | Minimal remote MCP config for the Server Actor endpoint. |
| [skills/hacker-news-buying-intent-radar/SKILL.md](skills/hacker-news-buying-intent-radar/SKILL.md) | Agent Skill instructions with YAML frontmatter, when to call the Actor, inputs, outputs, limits and traps. |
| [skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py](skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py) | Zero-dependency Python CLI with `--dry-run`, input validation, a charge cap and four-field lead output. |
| [skills/hacker-news-buying-intent-radar/examples/sample-output.json](skills/hacker-news-buying-intent-radar/examples/sample-output.json) | Seven real lead summaries from public run `DZC2HKfWklZOYz7ep` (dataset `dfGwcVzceUREe7v4x`). |
| [llms.txt](llms.txt) | Compact machine-readable index of this repository. |
| [tests/test_bundle.py](tests/test_bundle.py) | Offline checks for config, frontmatter, prose hygiene, script behavior and sample rows. |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | GitHub Actions job that runs the test suite on push and pull request. |

## Verify locally

```bash
python3 -m unittest discover -s tests -v
python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py --keyword "alternative to" --dry-run
```

The test suite is offline and needs no Apify token. The dry run prints the exact request URL, input body and cap without calling Apify.

## License

MIT. See [LICENSE](LICENSE).

## Attribution

Built and maintained by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Setup guide and interactive filter: [Listingrail Hacker News buying-intent tool](https://listingrail.com/tools/hacker-news-buying-intent-radar/).

- Actor page: https://apify.com/benthepythondev/hacker-news-buying-intent-radar
- Server Actor MCP endpoint: https://benthepythondev--hacker-news-buying-intent-radar.apify.actor/mcp
- Apify-hosted MCP endpoint: https://mcp.apify.com/?tools=benthepythondev/hacker-news-buying-intent-radar
- Apify MCP documentation: https://docs.apify.com/mcp
- Apify Agent Skills: https://github.com/apify/agent-skills
