from dotenv import load_dotenv
from anthropic import Anthropic
from anthropic.types import Message
from pathlib import Path
import json
import asyncio                                            # W3: needed to run async code
from mcp import ClientSession, StdioServerParameters      # W3: MCP client classes
from mcp.client.stdio import stdio_client                 # W3: starts server.py and connects to it

load_dotenv()

client = Anthropic()
model = "claude-sonnet-5"
max_steps = 8

# W3: how to start the MCP server (same as typing: python <full path>/mcp_server.py)
SERVER = Path(__file__).resolve().parent / "mcp_server.py"
server = StdioServerParameters(command="python", args=[str(SERVER)])

# W3: the agent-side rules. The schema is NOT here any more - it comes from the server.
RULES = """You answer questions about NYC taxi data by querying it with run_query.

End every reply with a JSON object on its own line: {"answer": <value>}
Numbers raw: no $, commas or %. Percentages as 0-100. Round to 2 decimals.
Names as plain strings exactly as they appear in the data."""

messages = []
total_in = 0
total_out = 0


# helper functions - UNCHANGED from week 2
def add_user_message(messages, message):
    messages.append({"role": "user", "content": message.content if isinstance(message, Message) else message})
    return messages

def add_assistant_message(messages, message):
    messages.append({"role": "assistant", "content": message.content if isinstance(message, Message) else message})
    return messages

def chat(messages, tools=None, system=None):
    params = {
        "model": model,
        "messages": messages,
        "max_tokens": 1000
    }
    if tools:
        params["tools"] = tools
    if system:
        params["system"] = system
    response = client.messages.create(**params)
    global total_in, total_out
    total_in += response.usage.input_tokens
    total_out += response.usage.output_tokens
    return response


# W3: run_sql() and tools_schema are DELETED. Both live in server.py now.


# W3: tool_run now sends the call to the server instead of running a local function.
# No more "if name == 'run_sql'" - the server routes the call by name.
async def tool_run(session, name, input):
    result = await session.call_tool(name, input)
    if result.isError:
        raise Exception(result.content[0].text)
    return result.content[0].text


# Same as week 2, except: async, takes session, and awaits tool_run
async def run_tools(session, message):
    tool_requests = [block for block in message.content if block.type == "tool_use"]
    tool_result_blocks = []
    for tool_request in tool_requests:
        print(f'tool_call: {tool_request.name}:', tool_request.input)
        try:
            tool_output = await tool_run(session, tool_request.name, tool_request.input)   # W3
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": tool_output,          # W3: server already returns text, no json.dumps needed
                "is_error": False
            }
        except Exception as e:
            tool_result_block = {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": f"Error: {e}",
                "is_error": True
            }
        tool_result_blocks.append(tool_result_block)
    return tool_result_blocks


# Same loop as week 2. New: the first block gets tools + schema from the server.
async def run_conversation(session, messages):
    # W3: get the tool list from the server (replaces the hard-coded tools_schema)
    tools = await session.list_tools()
    tools_schema = [
        {"name": t.name, "description": t.description, "input_schema": t.inputSchema}
        for t in tools.tools
    ]

    # W3: get the schema + metric definitions from the resource, add them to the rules
    schema = await session.read_resource("taxi://schema")
    SYSTEM = RULES + "\n\n" + schema.contents[0].text

    # the loop - UNCHANGED from week 2 except "await run_tools(session, ...)"
    counter = 1
    while counter <= max_steps:
        counter = counter + 1
        result = chat(messages, tools=tools_schema, system=SYSTEM)
        add_assistant_message(messages, result)

        if result.stop_reason != 'tool_use':
            break

        tool_result = await run_tools(session, result)   # W3
        add_user_message(messages, tool_result)

    return messages


# W3: opens the connection to the server, then runs the conversation through it
async def ask_async(question):
    async with stdio_client(server) as (read, write):          # starts server.py
        async with ClientSession(read, write) as session:      # session is created here
            await session.initialize()                         # handshake
            msgs = []
            add_user_message(msgs, question)
            await run_conversation(session, msgs)
    # leaving the "async with" blocks closes the connection and stops server.py
    last_assistant = msgs[-1]
    return "\n".join(block.text for block in last_assistant["content"] if block.type == "text")


# Same name and behaviour as week 2, so run_evals.py can call ask() exactly as before
def ask(question):
    return asyncio.run(ask_async(question))


if __name__ == "__main__":
    print(ask(input("Question here:")))