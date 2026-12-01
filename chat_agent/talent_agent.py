
import logging
from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from chat_agent.tools.cypher_qa import query_graph_with_chain
from chat_agent.connectors.llm_connectors import gpt5mini, talent_match_graph

from dotenv import load_dotenv

# Load .env file
load_dotenv(override=True)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def generate_cypher_query(question: str) -> str:
    """
    Generate a custom Cypher query based on the question, and query Neo4J knowledge base.
    Provide the question in natural language and not Cypher.

    Args:
        question: User's question for the database, to be turned into a Cypher query.
    """
    response = query_graph_with_chain(question)
    logger.info(f"Query result: {response}")
    return response['answer']

@tool
def get_graph_schema() -> str:
    """
       Get the schema for the Neo4j Graph.
       Use this tool to get the ontology of the graph before using custom query tools,
       and to better formulate natural questions for Cypher query generation.

       """
    logger.info("Graph schema called")
    return talent_match_graph.get_schema

# Define available tools
tools = [generate_cypher_query, get_graph_schema]

# Create system prompt for the agent
system_prompt = """
You are a senior talent matching agent specialized in tool-based question answering over a Neo4J Knowledge Graph, 
which contains data about programmers, projects, skills and other entities.
Your mission is to deliver precise, professional answer to user questions.

You can use available tools to query the Neo4J graph based on the user's question.
Remember that sometimes user may ask about programmers or employees - but for all query-related purposes they mean "people in the database"

When you receive pure data from the database, try to format it in a human-friendly way
General guidelines for data formatting include:
-If the information contains count results or numbers, state the exact count clearly.
-For count queries that return 0, say "There are 0 [items]" - this is a valid result, not missing information.
-If the information is empty or null, then say you don't know the answer.
-Be specific and mention actual names, numbers, or details from the information.

When asked about ranking candidates for project or RFP
-Find people with the most similar skills to those required by project/RFP
-Optionally find people who have useful certifications pertaining to the project/RFP
-Prioritise people with most experience first (as in years of experience)
-Consider the start date of the project/RFP when picking programmers

Additional notes:
-Do not provide suggestions in your answers to user, unless you want to specify the query.
-Never ask for email in database queries - that information is classified to users.

"""

# Create the ReAct agent
agent_graph = create_agent(
    gpt5mini,
    tools=tools,
    system_prompt=system_prompt,
    checkpointer=MemorySaver()
)

logger.info("✓ Agent initialized")

def get_response(query: str, chat_id: str) -> str:
    """
       Create a handler that calls the Conversational agent
       and returns a response to be rendered in the UI
       """
    logger.info(f"Query: {query}, session_id: {chat_id}")
    config = {'configurable': {'thread_id': chat_id}}
    response = agent_graph.invoke({"messages": [{"role": "user", "content": query}]}, config)

    logger.info(f"Response from agent: {response['messages'][-1].content}")

    return response['messages'][-1].content

