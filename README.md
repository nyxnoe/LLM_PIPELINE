# Robust LLM Data Processing Pipeline

## Overview
This repository contains a production-style, modular Python data pipeline designed to ingest unstructured text from multiple sources (URLs, PDFs, TXT files), preprocess it, and use a Large Language Model (LLM) to extract structured insights. 

The pipeline is built from scratch without high-level orchestration frameworks like LangChain to demonstrate a fundamental understanding of API integration, data flow mechanics, and robust error handling.

## LLM Selection & Rationale
**Chosen LLM:** Google Gemini 1.5 Flash (via `google-generativeai` SDK)

**Rationale:**
1. **Speed and Cost-Efficiency:** Gemini 1.5 Flash is optimized for high-frequency, low-latency tasks, making it ideal for processing large batches of text quickly.
2. **Massive Context Window:** While this pipeline implements text chunking to fulfill assignment requirements, Gemini's native 1-million+ token context window provides a massive safety net, preventing token-limit crashes on exceptionally large documents.
3. **Structured Output Capabilities:** The model excels at strictly adhering to system prompts, allowing for reliable extraction of complex JSON schemas without requiring heavy post-processing.

## Architecture Design
The codebase is heavily modularized to separate concerns and ensure maintainability:
* **`config.py`**: Manages environment variables and global pipeline settings (e.g., maximum chunk sizes).
* **`ingestion.py`**: Handles raw data extraction. Routes inputs to specific parsers (`pypdf` for PDFs, `BeautifulSoup` for URLs, standard I/O for text).
* **`preprocessing.py`**: Cleans boilerplate, fixes encoding issues, and implements a naive chunking algorithm to respect LLM context limits.
* **`llm_client.py`**: Houses the Gemini SDK integration, strict JSON system prompts, and the retry logic.
* **`output_handler.py`**: Formats and exports the extracted JSON into `.json`, `.csv`, and `.txt` reports.
* **`main.py`**: The central orchestrator that iterates through inputs and manages the pipeline state.

## Resilience & Failure Handling
Building a pipeline that survives bad data and network hiccups is critical. This project implements resilience on two levels:
1. **API-Level Backoff:** The `llm_client.py` utilizes the `tenacity` library. If the Gemini API returns a timeout, rate limit (ResourceExhausted), or server error, the pipeline automatically implements an exponential backoff-and-retry strategy (up to 4 attempts) before giving up on that specific chunk.
2. **Application-Level Fault Tolerance:** In `main.py`, the ingestion and processing loop is wrapped in a `try/except` block. If a file is corrupted, a URL is dead, or the LLM utterly fails to parse a document, the pipeline catches the exception, explicitly logs the error, and **continues processing the next source** rather than crashing the entire script.

## Setup & Installation

**1. Clone the repository**
```bash
git clone [https://github.com/YourUsername/YourRepoName.git](https://github.com/YourUsername/YourRepoName.git)
cd YourRepoName