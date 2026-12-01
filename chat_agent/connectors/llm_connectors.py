"""
LLM and Graph connectors

Python file repository of LLM and Graph connectors for agents and QA cypher chain
"""
from dotenv import load_dotenv

import os
from langchain_openai import AzureChatOpenAI
from langchain_neo4j import Neo4jGraph

# Load .env file
load_dotenv(override=True)

# ChatGPT ver 5 mini - for main agent
gpt5mini = AzureChatOpenAI(
    api_version="2024-12-01-preview",
    model="gpt-5-mini",
    api_key=os.getenv("OPENAI_API_KEY")
)

# ChatGPT ver 4.1 - for query generation
gpt4 = AzureChatOpenAI(
api_version="2024-12-01-preview",
    model="gpt-4.1",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

# Neo4J Graph connector
talent_match_graph = Neo4jGraph(
        url=os.getenv("NEO4J_URL"),
        username=os.getenv("NEO4J_USER"),
        password=os.getenv("NEO4J_PASSWORD"))



