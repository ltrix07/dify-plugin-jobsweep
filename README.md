# JobSweep for Dify

Search open jobs from 100,000+ company career sites inside Dify workflows and agents. [JobSweep](https://jobsweep.works) reads jobs straight from employers' applicant tracking systems (Greenhouse, Lever, Ashby, Workday and others) and merges duplicates, so each job appears once and links to the employer's own apply page.

## Tools

| Tool | What it does |
| --- | --- |
| **Search jobs** | Search by keywords (`"quoted phrases"`, `OR`, `-exclude`), location or country, work mode (remote, hybrid, on-site), company, employment type, platform, salary, and maximum age. Paged with a cursor. |
| **Get job** | One job by id: full description and the source postings it was merged from. |
| **Check job link** | Paste a job link to see how long it has been open, whether it is still open and whether the same job was posted before ("ghost job" check). |
| **Get coverage** | Platforms JobSweep indexes, with employer and open job counts. |

Every tool returns structured JSON and a short text summary. Results carry a `url` field that opens the job on jobsweep.works; link users to it.

## Setup

1. Install the plugin in Dify.
2. Authorize it. The API key field is **optional**: leave it empty to use the anonymous limits.

### API key (optional)

Without a key the limits are 50 requests a day and 10 a minute per IP address, and a search page has at most 25 results. A free key raises the daily limit and the page size (up to 100 results); get one at https://jobsweep.works/api/key. Paid plans are listed at https://jobsweep.works/pricing. If the limit is reached, the tool reports it with these instructions.

## Usage

In a workflow, add a JobSweep tool node. In an agent, enable the tools and ask, for example: "Find remote Python jobs in Germany posted in the last 30 days with a salary".

- Country filter: put the country name into **Location** (for example `Germany`); parts are comma-separated and all must match, such as `Berlin, Germany`.
- Next page: pass the `next_cursor` value of the previous result as **Cursor**.

## Also as MCP

The same service is available as a remote MCP server for Claude, Cursor and other MCP clients: `https://jobsweep.works/mcp`.

## Connection requirements

The Dify server needs outbound HTTPS access to `jobsweep.works`. No other service is called.

## Privacy

See [PRIVACY.md](PRIVACY.md).

## Source and support

Source: https://github.com/ltrix07/dify-plugin-jobsweep. API documentation: https://jobsweep.works/api. Contact: support@jobsweep.works.
