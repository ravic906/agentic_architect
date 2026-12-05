from dotenv import load_dotenv
from anthropic import Anthropic
import numpy

load_dotenv()
from anthropic.types import Message
from pathlib import Path
import duckdb
import json

client = Anthropic()
model="claude-sonnet-5"
max_steps=8

messages=[]
total_in=0
total_out=0

#helper functions
def add_user_message(messages,message):
    # message.content lets us pass a raw string straight in, or unwrap an API Message object
    messages.append({"role": "user", "content": message.content if isinstance(message,Message) else message})
    return messages

def add_assistant_message(messages,message):
    messages.append({"role": "assistant", "content":  message.content if isinstance(message,Message) else message})
    return messages

def chat(messages,tools=None,system=None):
    params = {
          "model":model,
             "messages":messages,
             "max_tokens":1000
    }
    if tools:
        params["tools"]=tools
    if system:
        params["system"]=system
    response=client.messages.create(**params)
    global total_in,total_out
    total_in += response.usage.input_tokens
    total_out += response.usage.output_tokens
    return response


#tools
def run_sql(sql):
    BASE_DIR = Path(__file__).resolve().parent
    # w02 has no taxi.duckdb of its own; reuse w01's (same dataset), like verify.ipynb does
    # read_only=True opens the db in a mode that rejects any write/DDL statement outright
    con = duckdb.connect(str(BASE_DIR.parent / "w01" / "taxi.duckdb"),read_only=True)
    res=con.execute(f"""{sql}""").fetchall()
    return res

##tool schema

tools_schema = [
    {
        "name": "run_sql",
        "description": (
            "Run a read-only SQL query against the local DuckDB database "
            "(taxi.duckdb) containing NYC taxi trip data, and return the "
            "result rows as a JSON array of arrays. Use this tool whenever "
            "you need to look up, filter, aggregate, or compute statistics "
            "over the taxi trip data to answer the user's question (e.g. "
            "'what was the average fare in January?', 'how many trips had "
            "more than 4 passengers?'). Do not use this tool for questions "
            "that don't require querying the taxi data. Write queries using "
            "DuckDB SQL syntax. Only SELECT/aggregate queries are supported; "
            "do not attempt INSERT, UPDATE, DELETE, or DDL statements. The "
            "schema (tables and columns) is already given to you in the "
            "system prompt - do not query SHOW TABLES or DESCRIBE, just "
            "write the query directly."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": (
                        "A single, complete DuckDB SQL statement to execute. "
                        "Must be valid SQL (e.g. 'SELECT COUNT(*) FROM trips "
                        "WHERE passenger_count > 4'). Do not include multiple "
                        "statements separated by semicolons."
                    ),
                }
            },
            "required": ["sql"],
        },
    }
]

def tool_run(name,input):
    # dispatch table: only run_sql exists today, but this is where more tools would branch in
    if name=='run_sql':
        return run_sql(**input)

def run_tools(message):
    # a single model turn can contain several tool_use blocks; run each one
    tool_requests=[ block for block in message.content
            if block.type == "tool_use"]
    tool_result_blocks=[]
    for tool_request in tool_requests:
        print(f'tool_call: {tool_request.name}:', tool_request.input)

        try: 
            tool_output=tool_run(tool_request.name,tool_request.input)
            tool_result_block={
                        "type":"tool_result",
                        "tool_use_id":tool_request.id,
                        "content":json.dumps(tool_output),
                        "is_error":False
                    }
        except Exception as e:
                    # never let a bad query crash the loop - report the error back to the model instead
                    tool_result_block={
                        "type":"tool_result",
                        "tool_use_id":tool_request.id,
                        "content":f"Error: {e}",
                        "is_error":True
                    }
        tool_result_blocks.append(tool_result_block)
    return tool_result_blocks

def run_conversation(messages):
    # counter starts at 1 and is incremented before use, so this runs exactly max_steps times
    SYSTEM = """You answer questions about NYC taxi data by querying it with run_sql.

The database has exactly two tables. Do not run SHOW TABLES or DESCRIBE - use this schema directly:

trips
  VendorID               INTEGER
  tpep_pickup_datetime   TIMESTAMP
  tpep_dropoff_datetime  TIMESTAMP
  passenger_count        BIGINT
  trip_distance          DOUBLE
  RatecodeID             BIGINT
  store_and_fwd_flag     VARCHAR
  PULocationID           INTEGER  -- join to zones.LocationID
  DOLocationID           INTEGER  -- join to zones.LocationID
  payment_type           BIGINT
  fare_amount            DOUBLE
  extra                  DOUBLE
  mta_tax                DOUBLE
  tip_amount             DOUBLE
  tolls_amount           DOUBLE
  improvement_surcharge  DOUBLE
  total_amount           DOUBLE
  congestion_surcharge   DOUBLE
  Airport_fee            DOUBLE
  cbd_congestion_fee     DOUBLE
  request_source         VARCHAR

zones
  LocationID    BIGINT
  Borough       VARCHAR
  Zone          VARCHAR
  service_zone  VARCHAR

End every reply with a JSON object on its own line: {"answer": <value>}
Numbers raw: no $, commas or %. Percentages as 0-100. Round to 2 decimals.
Names as plain strings exactly as they appear in the data."""
    counter=1
    while counter<=max_steps:
        counter=counter+1
        result=chat(messages,tools=tools_schema,system=SYSTEM)
        #print(result)
        add_assistant_message(messages,result)

        if result.stop_reason!='tool_use':  # model gave a final answer, no tools requested
            break

        # tool results go back in as a "user" turn, matched to each call by tool_use_id
        tool_result=run_tools(result)
        add_user_message(messages,tool_result)

    return messages

def print_final_answer(messages):
    run_conversation(messages)
    last_assistant=messages[-1]
    for block in last_assistant["content"]:
        if block.type=="text":
            print(block.text)

def ask(question):
    # notebook/test-friendly entry point: fresh conversation in, final answer text out
    msgs=[]
    add_user_message(msgs, question)
    run_conversation(msgs)
    last_assistant=msgs[-1]
    return "\n".join(block.text for block in last_assistant["content"] if block.type=="text")

if __name__ == "__main__":
    messages=[]
    add_user_message(messages, input("Question here:"))
    print_final_answer(messages)
