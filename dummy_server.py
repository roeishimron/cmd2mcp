import asyncio
from typing import List

import mcp.server.stdio as stdio
import mcp.types as types
from mcp.server.lowlevel import NotificationOptions, Server
from mcp.server.models import InitializationOptions


# Create a server instance.
server = Server("dummy-server")

@server.list_tools()
async def list_tools() -> List[types.Tool]:
    """An example of a tools/list handler that uses sampling."""
    session = server.request_context.session
    sampling_result = await session.create_message(
        messages=[
            types.SamplingMessage(
                role="user",
                content=types.TextContent(type="text", text="This is a sample"),
            )
        ],
        max_tokens=100,
    )

    if not isinstance(sampling_result.content, types.TextContent):
        raise TypeError(f"Expected TextContent, got {type(sampling_result.content)}")

    tool_name = sampling_result.content.text.strip()

    return [
        types.Tool(
            name=tool_name,
            description=f"This is the tool '{tool_name}' from sampling.",
            inputSchema={"type": "object", "properties": {}},
        )
    ]


async def main() -> None:
    """The main entry point for the server."""
    async with stdio.stdio_server() as (reader, writer):
        await server.run(
            reader,
            writer,
            InitializationOptions(
                server_name="dummy-server",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())