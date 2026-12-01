"""
RFP to Knowledge Graph Conversion
==================================

Extracts data from RFP PDFs converts them to a knowledge graph using
LangChain's LLMGraphTransformer, and stores in Neo4j.

This creates the static knowledge base for programmer staffing GraphRAG system.
"""

from dotenv import load_dotenv
load_dotenv(override=True)

import os
import asyncio
from glob import glob
from typing import List
import logging
from pathlib import Path
import toml

from unstructured.partition.pdf import partition_pdf
from langchain_core.documents import Document
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_openai import AzureChatOpenAI
from langchain_neo4j import Neo4jGraph

from data_ingestion.tools.ingestion_tools import load_config, extract_text_from_pdf

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataKnowledgeGraphBuilder:
    """Builds knowledge graph from PDFs using LangChain's LLMGraphTransformer."""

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
        """Setup LLM and graph transformer with CV-specific schema."""
        # Initialize LLM
        llm = AzureChatOpenAI(
            api_version="2024-12-01-preview",
            model="gpt-4.1",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )

        # Define RFP-specific ontology
        allowed_nodes = [
            "Company","Skill", "Location", "Industry", "Rfp"
        ]

        # Define relationships with directional tuples
        allowed_relationships = [
            ("Rfp", "FOR_COMPANY", "Company"),
            ("Rfp", "NEEDS", "Skill"),
            ("Rfp", "IN_LOCATION", "Location")
        ]

        # Initialize transformer with strict schema
        self.llm_transformer = LLMGraphTransformer(
            llm=llm,
            allowed_nodes=allowed_nodes,
            allowed_relationships=allowed_relationships,
            node_properties=["project_type", "budget_range", "start_date", "end_date", "duration_months", "team_size", "project_type"],
            relationship_properties=["proficiency", "preferred_certifications", "is_mandatory"],
            strict_mode=True
        )

        logger.info("✓ LLM Graph Transformer initialized with TalentMatch schema")

    async def convert_rfp_to_graph(self, pdf_path: str) -> List:
        """Convert a single RFP PDF to graph documents.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List: Graph documents extracted from the CV
        """
        logger.info(f"Processing: {Path(pdf_path).name}")

        # Extract text from PDF
        text_content = extract_text_from_pdf(pdf_path)

        if not text_content.strip():
            logger.warning(f"No text extracted from {pdf_path}")
            return []

        # Create Document object
        document = Document(
            page_content=text_content,
            metadata={"source": pdf_path, "type": "rfp"}
        )

        # Convert to graph documents using LLM
        try:
            graph_documents = await self.llm_transformer.aconvert_to_graph_documents([document])
            logger.info(f"✓ Extracted graph from {Path(pdf_path).name}")

            # Log extraction statistics
            if graph_documents:
                nodes_count = len(graph_documents[0].nodes)
                relationships_count = len(graph_documents[0].relationships)
                logger.info(f"  - Nodes: {nodes_count}, Relationships: {relationships_count}")

            return graph_documents

        except Exception as e:
            logger.error(f"Failed to convert {pdf_path} to graph: {e}")
            return []

    async def process_all_rfps(self, rfp_directory: str = None) -> int:
        """Process all PDF CVs in the directory.

        Args:
            rfp_directory: Directory containing PDF RFPs (defaults to config value)

        Returns:
            int: Number of successfully processed RFPs
        """
        # Use config directory if not specified
        if rfp_directory is None:
            rfp_directory = self.config['output']['rfps_dir']

        # Find all PDF files
        pdf_pattern = os.path.join(rfp_directory, "*.pdf")
        pdf_files = glob(pdf_pattern)

        if not pdf_files:
            logger.error(f"No PDF files found in {rfp_directory}")
            return 0

        logger.info(f"Found {len(pdf_files)} PDF files to process")

        processed_count = 0
        all_graph_documents = []

        # Process each RFP
        for pdf_path in pdf_files:
            graph_documents = await self.convert_rfp_to_graph(pdf_path)

            if graph_documents:
                all_graph_documents.extend(graph_documents)
                processed_count += 1
            else:
                logger.warning(f"Failed to process {pdf_path}")

        # Store all graph documents in Neo4j
        if all_graph_documents:
            logger.info("Storing graph documents in Neo4j...")
            self.store_graph_documents(all_graph_documents)

        return processed_count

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
            "CREATE INDEX rfp_name IF NOT EXISTS FOR (r:Rfp) ON (r.id)"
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
    """Main function to convert RFPs to knowledge graph."""
    print("Converting PDF and jsons to Knowledge Graph")
    print("=" * 50)

    try:
        # Initialize builder
        builder = DataKnowledgeGraphBuilder()

        # Process all files
        processed_count = await builder.process_all_rfps()

        if processed_count > 0:
            # Validate the graph
            builder.create_indexes()
            builder.validate_graph()

            print(f"\n✓ Successfully processed {processed_count} RFP documents")
            print("✓ Knowledge graph created in Neo4j")
        else:
            print("❌ No files were successfully processed")
            print("Please check the directories and PDF files in data/ directory")

    except Exception as e:
        logger.error(f"Failed to build knowledge graph: {e}")
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())