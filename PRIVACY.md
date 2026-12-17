# Privacy Policy

## Data collection

The JobSweep plugin does not collect, store or log any data itself. It has no database and writes no files.

## Data sent to a third party

Each tool call makes one HTTPS request to the JobSweep API at `https://jobsweep.works/api`, operated by the plugin author. The request contains only:

- the parameters you or the agent pass to the tool: search keywords and filters (location, work mode, company, salary, age), a job id, or a job link you ask to check;
- the optional API key, sent in an `Authorization: Bearer` header, if you set one in the plugin credentials;
- a fixed `User-Agent` that names the plugin.

As with any web service, JobSweep sees the IP address of the Dify server that makes the request and uses it to apply rate limits. No user content other than the parameters above, and no personal data, is sent. The plugin does not fetch the job link you pass to Check job link: the link is only looked up in the JobSweep index.

## Credentials

The API key is optional. When set, Dify stores it as a secret credential, and the plugin uses it only to authenticate requests to `jobsweep.works`. It is never written to logs or returned in tool output.

## Retention and sharing

How JobSweep handles request data on its side is described in its privacy policy: https://jobsweep.works/privacy

## Contact

support@jobsweep.works
