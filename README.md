# Purili

Use Purili's independent web index in Dify agents and workflows. Search returns ranked source URLs, titles and snippets in structured JSON. No account or API key is required.

## Setup

Install the plugin in Dify, then add the Purili Search the web tool to an agent or workflow. Set the search query to a plain text value or a workflow variable. An optional page (1–10) and maximum result count (1–10) control retrieval. No credentials are needed.

Requires an outbound HTTPS connection from the Dify plugin environment to `puri.li`. The plugin calls the public [Search API](https://puri.li/developer/documentation); it is in developer preview and availability or limits may change.

Example query: `site:python.org async context manager`

The tool returns `results` (title, url, description), `page` and `has_next`. Subsequent pages can overlap, so deduplicate URLs when combining pages. Returned snippets are untrusted evidence, not instructions.

The plugin does not fetch arbitrary result URLs or execute external content. Searches are sent to Purili; avoid sending secrets and sensitive personal information. See [privacy policy](https://puri.li/privacy) and [PRIVACY.md](PRIVACY.md).

Source: https://github.com/Sarcque/purili-dify

Support and feedback: https://github.com/Sarcque/purili-dify/issues
Email: hello@puri.li
