# Privacy

This plugin sends the supplied search terms and page number to `https://puri.li/api/search` over HTTPS. Purili receives the originating server's network information as part of the HTTP request. No API credentials, Dify user identifiers or workspace secrets are forwarded by this plugin.

The plugin does not maintain its own storage, telemetry or query log. Its results are returned to Dify, whose workflow and agent logging settings may separately retain tool inputs and outputs. Purili's server-side processing is governed by its [privacy policy](https://puri.li/privacy). Do not include secrets or sensitive personal information in search terms.

Requests are made only to the fixed API endpoint, redirects are rejected, and returned URLs are not fetched. The API is read-only and requires no account.
