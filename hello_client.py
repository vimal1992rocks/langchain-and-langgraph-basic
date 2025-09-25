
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
llm =ChatGroq(model="qwen/qwen3-32b")


async def main():
    # Connect to MCP server
    async with Client("hello_server.py") as client:

        # Wrap MCP tools as LangChain tools
        hello_tool = Tool(
            name="hello",
            func=lambda name: asyncio.run(client.call_tool("hello", {"name": name})),
            description="Say hello to someone by name."
        )
        add_tool = Tool(
            name="add",
            func=lambda x: asyncio.run(client.call_tool("add", {"a": x[0], "b": x[1]})),
            description="Add two numbers together."
        )

        # Prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful AI that can use tools."),
            ("human", "{question}")
        ])

        # Combine prompt + LLM + tools
        chain = prompt | llm.bind_tools([hello_tool, add_tool])

        # Example calls
        response1 = chain.invoke({"question": "Say hello to Vimal"})
        print("LLM+MCP Response 1:", response1)

        response2 = chain.invoke({"question": "What is 3 + 5?"})
        print("LLM+MCP Response 2:", response2)


if __name__ == "__main__":
    asyncio.run(main())
