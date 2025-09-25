
import json
import asyncio
from fastmcp import Client
from langchain_core.tools import Tool
from langchain.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
load_dotenv()

os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

# Init Groq LLM
llm =ChatGroq(model="llama-3.1-8b-instant")
import os
import asyncio
import json
from fastmcp import Client
from langchain_core.tools import Tool
from langchain.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
llm = ChatGroq(model="llama-3.1-8b-instant", api_key=GROQ_API_KEY)

async def main():
    async with Client("hello_server.py") as client:
        # Wrap MCP tools
        hello_tool = Tool(
            name="hello",
            func=lambda name: asyncio.run(client.call_tool("hello", {"name": name})),
            description="Say hello"
        )
        add_tool = Tool(
            name="add",
            func=lambda a, b: asyncio.run(client.call_tool("add", {"a": a, "b": b})),
            description="Add two numbers"
        )

        # Simple prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI that can call tools."),
            ("human", "{question}")
        ])
        chain = prompt | llm.bind_tools([hello_tool, add_tool])

        # Example 1
        response = chain.invoke({"question": "Say hello to Vimal"})
        for call in response.additional_kwargs.get("tool_calls", []):
            tool_name = call["function"]["name"]
            args = json.loads(call["function"]["arguments"])
            # Map __arg1 to the correct key
            if tool_name == "hello":
                args = {"name": args.get("__arg1")}
            result = await client.call_tool(tool_name, args)
            print(result)

        # Example 2
        response = chain.invoke({"question": "What is 3 + 5?"})
        for call in response.additional_kwargs.get("tool_calls", []):
            tool_name = call["function"]["name"]
            args = json.loads(call["function"]["arguments"])
            if tool_name == "add":
                # LangChain may send single __arg1 like "3+5", split manually
                val = args.get("__arg1")
                a, b = map(int, val.split("+"))
                args = {"a": a, "b": b}
            result = await client.call_tool(tool_name, args)
            print(result)

if __name__ == "__main__":
    asyncio.run(main())