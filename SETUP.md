# Connect FactIQ

FactIQ uses the bundled `factiq` remote MCP server and FactIQ OAuth. In Claude
Code and Codex, single series of official statistics can work before the
sign-in; all other data needs a FactIQ account. The user completes sign-in in
FactIQ's browser flow. Do not ask the user to paste a
password or any other secret into the chat.

In a headless environment (CI, a server, a scripted agent run) where no
browser can open, point the user to
[factiq.com/docs/api](https://www.factiq.com/docs/api). The user sets up
headless access there themselves.

## Claude Code

1. If the plugin was installed in the current session, ask the user to run
   `/reload-plugins` so Claude Code loads the bundled MCP configuration.
2. Ask the user to run `/mcp` and select `factiq`.
3. Ask the user to choose **Authenticate** or **Connect**. Claude Code opens the
   FactIQ sign-in page in a browser.
4. Wait for the user to finish signing in with email, Google, or a passkey and
   return to Claude Code.
5. Run `/mcp` again and confirm that `factiq` is connected. If the server was
   already connected before a plugin update, reconnect it so Claude refreshes
   the current tool list.

Claude Code may use a loopback callback with a changing local port. This is
expected; the user does not need to configure or copy a callback URL.

## Claude web, desktop, and Cowork

Cowork has no terminal, so use only the Claude interface. Adding the plugin
does not connect FactIQ by itself; the user must connect it with the steps
below. Without the plugin, the user can open
[claude.ai/directory/factiq](https://claude.ai/directory/factiq) and click
**Connect**. That page adds only the FactIQ connector, not the plugin, and
starts the sign-in at once.

1. Open **Customize → Plugins** and select the installed **FactIQ** plugin.
2. Choose **Connect** for the bundled FactIQ connector.
3. Complete the FactIQ browser sign-in with email, Google, or a passkey, then
   return to Claude.
4. Confirm that FactIQ shows as connected. If Claude reports stale or missing
   tools after an update, disconnect and reconnect FactIQ to refresh its tool
   list.

## Verify the connection

Ask: **Use FactIQ to list its sources of official statistics.** A working
connection calls `search_statistics` and returns the live list of FactIQ. Do not
use another data source for this check.

If authentication is stuck, sign in to [FactIQ](https://www.factiq.com) in the
same browser and retry **Connect**. Setup instructions and current plan support
are maintained at [factiq.com/claude](https://www.factiq.com/claude) and
[factiq.com/claude-code](https://www.factiq.com/claude-code).
