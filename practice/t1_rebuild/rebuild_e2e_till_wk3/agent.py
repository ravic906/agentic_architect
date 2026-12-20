from anthropic import Anthropic
from dotenv import load_dotenv
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client  
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "server.py"

server_params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])

load_dotenv()

client = Anthropic()
model='claude-sonnet-5-5'

# helper functions

def add_user_message(messages, message):
    messages.append({"role": "user", "content": message})

def add_assistant_message(messages, message):
    messages.append({"role": "assistant", "content": message.content if message.content else message})

def chat(messages,system=None,tools=None):
    params={'model':model,
            'messages':messages,
            'max_tokens':3000
         }
    
    if system:
        params['system']=system
    if tools:
        params['tools']=tools

    response=client.messages.create(
            **params
            )    
    return response

async def run_conversation(messages):
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()

            tools=await session.list_tools()
  
            tools_schema=[{"name": tool.name, "description": tool.description, "input_schema": tool.inputSchema} for tool in tools.tools]
            system= await session.read_resource("taxi://schema")
            SYSTEM=system.contents[0].text
            while True:
                response=chat(messages,system=SYSTEM,tools=tools_schema)
                print(response.stop_reason)
                add_assistant_message(messages,response)
                if response.stop_reason!='tool_use':
                    break
                blocks=[block for block in response.content if block.type=='tool_use']
                tool_result_block=[]   
                for block in blocks:
                    result=await session.call_tool(block.name,block.input)
                    result_structured={'type':'tool_result','tool_use_id':block.id,'content':result.content}
                    tool_result_block.append(result_structured)
                add_user_message(messages,tool_result_block)
               
            return next(block.text for block in messages[-1]['content'] if block.type == 'text')



if __name__ == "__main__":
    messages=[]
    add_user_message(messages,"How many taxi rides were completed in New York City?")
    answer = asyncio.run(run_conversation(messages))
    print(answer)

    


