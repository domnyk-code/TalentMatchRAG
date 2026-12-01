"""
Project to Knowledge Graph Conversion

Extracts data from Project JSON and converts it to a knowledge graph using
LangChain's LLMGraphTransformer, and stores in Neo4j.
"""

from dotenv import load_dotenv
load_dotenv(override=True)

import os
import asyncio
from typing import List
import logging
from pathlib import Path
import toml
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_openai import AzureChatOpenAI
from langchain_neo4j import Neo4jGraph
from langchain_community.document_loaders import JSONLoader

from data_ingestion.tools.ingestion_tools import load_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataKnowledgeGraphBuilder:
    """Builds knowledge graph from PDFs and JSONs using LangChain's LLMGraphTransformer."""

    def __init__(self, config_path: str = "../configs/config.toml"):
        """Initialize the data knowledge graph builder."""
        self.graph = None
        self.llm_transformer = None
        self.config = load_config(config_path)
        self.setup_neo4j()
        self.setup_llm_transformer()

    def setup_neo4j(self):
        """Setup Neo4j connection."""
        try:
            self.graph = Neo4jGraph()
            logger.info("✓ Connected to Neo4j successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def setup_llm_transformer(self):
        """Setup LLM and graph transformer with Project-specific schema."""
        # Initialize LLM
        llm = AzureChatOpenAI(
            api_version="2024-12-01-preview",
            model="gpt-4.1",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )

        # Define Project-specific ontology
        allowed_nodes = [
            "Person", "Company", "Skill", "Project"
        ]

        # Define relationships with directional tuples
        allowed_relationships = [
            ("Person", "ASSIGNED_TO", "Project"),
            ("Project", "REQUIRES", "Skill"),
            ("Project", "FOR_COMPANY", "Company")
        ]

        # Initialize transformer with strict schema
        self.llm_transformer = LLMGraphTransformer(
            llm=llm,
            allowed_nodes=allowed_nodes,
            allowed_relationships=allowed_relationships,
            node_properties=["budget", "start_date", "end_date", "duration_months", "team_size", "status", "project_type"],
            relationship_properties=["start_date", "end_date", "is_mandatory", "proficiency"],
            strict_mode=True
        )

        logger.info("✓ LLM Graph Transformer initialized with Project schema")

    async def convert_json_to_graph(self, json_path: str) -> int:
        """Convert a single JSON to graph documents.

        Args:
            json_path: Path to the JSON file

        Returns:
            List: Graph documents extracted from the JSON file
        """
        logger.info(f"Processing: {Path(json_path).name}")

        # Extract text from JSON
        loader = JSONLoader(
            file_path="../data/projects/projects.json",
            jq_schema=".",
            text_content=False,
        )

        document = loader.load()

        # Convert to graph documents using LLM
        try:
            graph_documents = await self.llm_transformer.aconvert_to_graph_documents([document[0]])
            logger.info(f"✓ Extracted graph from {Path(json_path).name}")

            # Log extraction statistics
            if graph_documents:
                nodes_count = len(graph_documents[0].nodes)
                relationships_count = len(graph_documents[0].relationships)
                logger.info(f"  - Nodes: {nodes_count}, Relationships: {relationships_count}")

                logger.info("Storing graph documents in Neo4j...")
                self.store_graph_documents(graph_documents)

                return 1

        except Exception as e:
            logger.error(f"Failed to convert {json_path} to graph: {e}")
            return 0

        return 0

    def store_graph_documents(self, graph_documents: List):
        """Store graph documents in Neo4j.

        Args:
            graph_documents: List of GraphDocument objects
        """
        try:
            # Add graph documents to Neo4j with enhanced options
            self.graph.add_graph_documents(
                graph_documents,
                baseEntityLabel=True,  # Add base Entity label for indexing
                include_source=True    # Include source documents for RAG
            )

            # Calculate and log statistics
            total_nodes = sum(len(doc.nodes) for doc in graph_documents)
            total_relationships = sum(len(doc.relationships) for doc in graph_documents)

            logger.info(f"✓ Stored {len(graph_documents)} documents in Neo4j")
            logger.info(f"✓ Total nodes: {total_nodes}")
            logger.info(f"✓ Total relationships: {total_relationships}")

        except Exception as e:
            logger.error(f"Failed to store graph documents: {e}")
            raise

    def create_indexes(self):
        """Create indexes for better query performance."""
        indexes = [
            "CREATE INDEX project_name IF NOT EXISTS FOR (p:Project) ON (p.id)"
        ]
        for index_query in indexes:
            try:
                self.graph.query(index_query)
                logger.debug(f"Created index: {index_query}")
            except Exception as e:
                logger.debug(f"Index might already exist: {e}")

    def validate_graph(self):
        """Validate the created knowledge graph."""
        logger.info("Validating knowledge graph...")

        # Basic statistics
        queries = {
            "Total nodes": "MATCH (n) RETURN count(n) as count",
            "Total relationships": "MATCH ()-[r]->() RETURN count(r) as count",
            "Node types": "MATCH (n) RETURN labels(n)[0] as type, count(n) as count ORDER BY count DESC",
            "Relationship types": "MATCH ()-[r]->() RETURN type(r) as type, count(r) as count ORDER BY count DESC"
        }

        for description, query in queries.items():
            try:
                result = self.graph.query(query)
                if description in ["Total nodes", "Total relationships"]:
                    logger.info(f"{description}: {result[0]['count']}")
                else:
                    logger.info(f"\n{description}:")
                    for row in result[:10]:  # Show top 10
                        if 'type' in row:
                            logger.info(f"  {row['type']}: {row['count']}")
                        else:
                            logger.info(f"  {row}")

            except Exception as e:
                logger.error(f"Failed to execute validation query '{description}': {e}")



async def main():
    """Main function to convert Projects to knowledge graph."""
    print("Converting Projects to Knowledge Graph")
    print("-" * 50)

    try:
        # Initialize builder
        builder = DataKnowledgeGraphBuilder()

        # Process all files
        processed_count = await builder.convert_json_to_graph("../data/projects/projects.json")

        if processed_count > 0:
            # Validate the graph
            builder.create_indexes()
            builder.validate_graph()

            print(f"\n✓ Successfully processed {processed_count} documents")
            print("✓ Knowledge graph created in Neo4j")
        else:
            print("❌ No files were successfully processed")
            print("Please check the directories and PDF files in data/ directory")

    except Exception as e:
        logger.error(f"Failed to build knowledge graph: {e}")
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())