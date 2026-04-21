import logging
import time # Add this import at the top
from ingestion import ingest_source
from preprocessing import clean_text, chunk_text
from llm_client import call_llm
from output_handler import save_to_json, save_to_csv, save_to_text_report

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def process_pipeline(sources: list):
    final_results = []

    for source in sources:
        logger.info(f"Processing source: {source}")
        try:
            # 1. Ingestion
            raw_text = ingest_source(source)
            
            # 2. Preprocessing
            cleaned_text = clean_text(raw_text)
            chunks = chunk_text(cleaned_text)
            
            logger.info(f"Chunked into {len(chunks)} segments.")

            # 3. LLM Processing (Aggregating chunks if necessary)
            source_results = []
            for i, chunk in enumerate(chunks):
                logger.info(f"Sending chunk {i+1}/{len(chunks)} to LLM...")
                llm_output = call_llm(chunk)
                llm_output["source"] = source # Tag the output with its origin
                source_results.append(llm_output)
                # The sleep timer is properly placed here, inside the processing loop!
                logger.info("Sleeping for 12 seconds to respect API rate limits...")
                time.sleep(12)
            # For simplicity, if multiple chunks exist, we store them all. 
            # A more complex pipeline might run a "reduce" step to combine summaries.
            final_results.extend(source_results)
            logger.info(f"Successfully processed: {source}")

        except Exception as e:
            # Resilience: Log explicitly and continue to the next source
            logger.error(f"PIPELINE FAILURE on {source} | Error: {str(e)}")
            continue

    # 4. Output Generation
    if final_results:
        logger.info("Saving results to disk...")
        save_to_json(final_results, "data_output m.json")
        save_to_csv(final_results, "data_output o.csv")
        save_to_text_report(final_results, "msummary_report.txt")
        logger.info("Pipeline execution complete.")
    else:
        logger.warning("Pipeline finished, but no data was processed successfully.")

if __name__ == "__main__":
    # Test Data: Ensure you have sample.txt and sample.pdf in your directory, 
    # and a valid URL.
    input_sources = [
        "https://en.wikipedia.org/wiki/Python_(programming_language)",
        "sample.txt", # Create a dummy text file
        "sample.pdf", # Add a dummy PDF file
        "https://this-url-will-fail-and-test-resilience.com" 
    ]
    
    process_pipeline(input_sources)