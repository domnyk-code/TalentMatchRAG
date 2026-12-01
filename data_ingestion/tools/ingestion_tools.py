"""
Helper functions for data ingestion
"""

from dotenv import load_dotenv
load_dotenv(override=True)

import os
import toml

from unstructured.partition.pdf import partition_pdf
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_config(config_path: str) -> dict:
    """Load configuration from TOML file."""
    if not os.path.exists(config_path):
        raise ValueError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = toml.load(f)

    return config


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text content from PDF using unstructured.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        str: Extracted text content
    """
    try:
        # Use unstructured to parse PDF
        elements = partition_pdf(filename=pdf_path)

        # Combine all text elements into single document
        full_text = "\n\n".join([str(element) for element in elements])
        logger.debug(f"Extracted {len(full_text)} characters from {pdf_path}")
        return full_text

    except Exception as e:
        logger.error(f"Failed to extract text from {pdf_path}: {e}")
    return ""
