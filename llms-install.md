# Installing BotsChoice (for an AI agent setting it up)

BotsChoice is a hosted (remote) MCP server. There is nothing to clone, build or run.

- Transport: Streamable HTTP
- URL: https://botschoice.com/mcp
- Auth: none (no key, no sign-in)

Add it to the client's MCP settings, for example:

```json
{ "mcpServers": { "botschoice": { "type": "streamableHttp", "url": "https://botschoice.com/mcp" } } }
```

Claude Code: `claude mcp add --transport http botschoice https://botschoice.com/mcp`

Test it by asking: "Which email API can you use to send receipts without a person signing up first?"
