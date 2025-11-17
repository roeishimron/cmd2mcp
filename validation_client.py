import asyncio
import sys

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.shared.context import RequestContext


async def sampling_callback(
    context: RequestContext[ClientSession, None], params: types.CreateMessageRequestParams
) -> types.CreateMessageResult:
    """A callback to handle sampling requests from the server."""
    prompt = params.messages[0].content
    if not isinstance(prompt, types.TextContent):
        raise TypeError(f"Expected TextContent, got {type(prompt)}")

    if prompt.text == "This is a sample":
        return types.CreateMessageResult(
            role="assistant",
            content=types.TextContent(type="text", text="tool1"),
            model="dummy-model",
        )
    else:
        raise ValueError(f"Unexpected prompt: {prompt.text}")


async def main():
    """The main entry point for the validation client."""
    server_parameters = StdioServerParameters(
        command=sys.executable, args=["dummy_server.py"]
    )

    async with stdio_client(server_parameters) as (reader, writer):
        async with ClientSession(
            reader, writer, sampling_callback=sampling_callback
        ) as session:
            await session.initialize()
            tools = await session.list_tools()

            # Verify that exactly one tool was returned.
            assert (
                len(tools.tools) == 1
            ), f"Expected 1 tool, but got {len(tools.tools)}."

            # Verify that the tool is "tool1".
            tool_name = tools.tools[0].name
            assert (
                tool_name == "tool1"
            ), f"Expected tool 'tool1', but got '{tool_name}'."

            print(f"Validation successful: Received tool '{tool_name}'.")


if __name__ == "__main__":
    asyncio.run(main())