import logging
from typing import Any

from langchain_neo4j import GraphCypherQAChain
from langchain_core.prompts.prompt import PromptTemplate

from chat_agent.connectors.llm_connectors import talent_match_graph, gpt4

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Construct a Cypher QA chain for the supplied graph and LLM.

# Custom Cypher generation prompt with case-insensitive matching
CYPHER_GENERATION_TEMPLATE = """Task: Generate Cypher statement to query a graph database.
        Instructions:
        Use only the provided relationship types and properties in the schema.
        Do not use any other relationship types or properties that are not provided.
        For skill matching, always use case-insensitive comparison using toLower() function.
        For count queries, ensure you return meaningful column names.
        

        Schema:
        {schema}

        Note: Do not include any explanations or apologies in your responses.
        Do not respond to any questions that might ask anything else than for you to construct a Cypher statement.
        Do not include any text except the generated Cypher statement.
        
        Examples: Here are a few examples of generated Cypher statements for particular questions:

        # How many Python programmers do we have?
        MATCH (p:Person)-[:HAS_SKILL]->(s:Skill)
        WHERE toLower(s.id) = toLower("Python")
        RETURN count(p) AS pythonProgrammers

        # Who has React skills?
        MATCH (p:Person)-[:HAS_SKILL]->(s:Skill)
        WHERE toLower(s.id) = toLower("React")
        RETURN p.id AS name

        # Find people with both Python and Django skills
        MATCH (p:Person)-[:HAS_SKILL]->(s1:Skill), (p)-[:HAS_SKILL]->(s2:Skill)
        WHERE toLower(s1.id) = toLower("Python") AND toLower(s2.id) = toLower("Django")
        RETURN p.id AS name
        
        The question is:
        {question}"""

CYPHER_GENERATION_PROMPT = PromptTemplate(
        input_variables=["schema", "question"],
        template=CYPHER_GENERATION_TEMPLATE
    )

# Custom QA prompt for better handling of numeric results
CYPHER_QA_TEMPLATE = """You are an assistant that helps to form nice and human understandable answers.
        The information part contains the result(s) of a Cypher query that was executed against a knowledge graph.
        Information is provided as a list of records from the graph database.

        Guidelines:
        - If the information contains count results or numbers, state the exact count clearly.
        - For count queries that return 0, say "There are 0 [items]" - this is a valid result, not missing information.
        - If the information is empty or null, then say you don't know the answer.
        - Use the provided information to construct a helpful answer.
        - Be specific and mention actual names, numbers, or details from the information.
        - Do not include emails.

        Information:
        {context}

        Question: {question}
        Helpful Answer:"""

CYPHER_QA_PROMPT = PromptTemplate(
        input_variables=["context", "question"],
        template=CYPHER_QA_TEMPLATE
    )

# Create the GraphCypher QA chain with custom prompts
qa_chain = GraphCypherQAChain.from_llm(
        llm=gpt4,
        graph=talent_match_graph,
        verbose=True,
        validate_cypher=True,
        cypher_prompt=CYPHER_GENERATION_PROMPT,
        qa_prompt=CYPHER_QA_PROMPT,
        return_intermediate_steps=True,
        allow_dangerous_requests=True
        )

logger.info("✓ GraphCypher QA chain tool initialized")

def query_graph_with_chain(query: str) -> dict[str, Any]:
    """Execute a natural language query against the graph.

        Args:
            query: Natural language question

        Returns:
            Dict containing query results and metadata
        """
    try:
        logger.info(f"Executing query: {query}")

        # Execute the query
        result = qa_chain.invoke({"query": query})

        # Extract components
        response = {
            "question": query,
            "answer": result.get("result", "No answer generated"),
            "cypher_query": result.get("intermediate_steps", [{}])[0].get("query", ""),
            "success": True
        }

        logger.info(f"✓ Query executed successfully")
        return response

    except Exception as e:
        logger.error(f"Query failed: {e}")
        return {
            "question": query,
            "answer": f"Error: {str(e)}",
            "cypher_query": "",
            "success": False
        }