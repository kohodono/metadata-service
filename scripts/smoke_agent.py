"""Smoke test: Agent SDK + Applyra stdio MCP + subscription auth.

Proves the standalone service can launch the same Applyra MCP server the user
runs in Claude Code, on subscription auth (no ANTHROPIC_API_KEY), and get a real
tool result back.
"""

import anyio

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    TextBlock,
    ThinkingBlock,
    ToolUseBlock,
    query,
)

from aso.config import load_app


async def main() -> None:
    app = load_app("waverate")
    key = app.secrets.applyra_key()
    assert key, "APPLYRA_ASO key not found"

    options = ClaudeAgentOptions(
        mcp_servers={
            "applyra": {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "@applyra/mcp-server"],
                "env": {"APPLYRA_API_KEY": key},
            }
        },
        allowed_tools=["mcp__applyra__inspect_keyword"],
        permission_mode="bypassPermissions",
        max_turns=4,
    )

    prompt = (
        "Use the applyra inspect_keyword tool for keyword 'currency calculator', "
        "store ITUNES, country US, lang en-US. Then report ONLY its difficulty_score, "
        "traffic_score, and KEI level in one line."
    )

    saw_tool = False
    async for msg in query(prompt=prompt, options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, ThinkingBlock):
                    print("[thinking]", block.thinking[:160].replace("\n", " "))
                elif isinstance(block, ToolUseBlock):
                    saw_tool = True
                    print("[tool]", block.name, "->", block.input)
                elif isinstance(block, TextBlock):
                    print("[text]", block.text.strip())
    print("\nTOOL CALLED:", saw_tool)


if __name__ == "__main__":
    anyio.run(main)
