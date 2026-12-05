import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

from duckdb import connect

load_dotenv()

client=Anthropic()
model='claude-sonnet-5'
max_steps=2


def add_user_messages(messages,message):
    messages.append({"role": "user", "content": message})
    return messages
def add_assistant_messages(messages,message):
    messages.append({"role": "assistant", "content": message})
    return messages

def chat(messages,system=None,tools=None):
    params={"model":model,
            "messages":messages,
            "max_tokens":1000}
    if system:
        params["system"] = system
    if tools:
        params["tools"] = tools
    response=client.messages.create(
        **params
    )
    return response

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "w01", "taxi.duckdb")

def run_sql(sql):
    conn = connect(DB_PATH, read_only=True)
    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    finally:
        conn.close()

tools_schema=[
    {
        "name": "run_sql",
        "description": "Execute an SQL query on the DuckDB database",
        "input_schema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "The SQL query to execute"
                }
            },
            "required": ["sql"]
        }
    }
]


def tool_run(name,input):
    if name == "run_sql":
        return run_sql(input["sql"])
    else:
        raise ValueError(f"Unknown tool: {name}")

def run_tools(message):
    tool_requests=[block for block in message.content if block.type == "tool_use"]
    tool_result_blocks=[]
    for tool_request in tool_requests:
        print(f'{tool_request.name} called -> {tool_request.input}')
        try:
            result = tool_run(tool_request.name, tool_request.input)
            tool_result_block={
                'type': 'tool_result',
                'tool_use_id': tool_request.id,
                'content': json.dumps(result,default=str)
            }
        except Exception as e:
            tool_result_block={
                'type': 'tool_result',
                'tool_use_id': tool_request.id,
                'content': json.dumps({"error": str(e)}),
                'is_error': True
            }
        tool_result_blocks.append(tool_result_block)

    return tool_result_blocks


def run_convo(messages):
    i=1
    SYSTEM = """You answer questions about NYC taxi data by querying it with run_sql.
End every reply with a JSON object on its own line: {"answer": <value>}
Numbers raw: no $, commas or %. Percentages as 0-100. Round to 2 decimals.
Names as plain strings exactly as they appear in the data."""
    while i<=max_steps:
        response = chat(messages, tools=tools_schema,system=SYSTEM)
        add_assistant_messages(messages, response.content)
        if response.stop_reason!='tool_use':
            break
        else:
            tool_results = run_tools(response)
            add_user_messages(messages, tool_results)
        i+=1
    return messages

def ask(message):
    messages=[]
    answer=run_convo(add_user_messages(messages,message))
    if messages[-1]['role']!='assistant':
        return "step limit reached"
    return "\n".join(b.text for b in messages[-1]["content"] if b.type == "text")
if __name__=='__main__':
    print(ask('What is the most common pickup-to-dropoff zone pair'))
"""if __name__ == '__main__':
    tests = [
        ("How many trips are in the dataset?", "3876044"),
        ("Which VendorID has the most trips?", "2"),
        ("How many trips started at JFK Airport?", "151619"),
    ]
    for question, expected in tests:
        print("\nQ:", question)
        print("Expected:", expected)
        print("Agent:", ask(question))"""