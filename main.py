import argparse
import asyncio
import os
import glob
import json
from core.workflow import run_pipeline
from infra.logging_config import logger
from infra.file_io import read_text_file

# Default Paths
DEFAULT_INPUT_DIR = "input"
DEFAULT_OUTPUT_DIR = "out"
DEFAULT_HCC_CSV = os.path.join("codes_template", "HCC_relevant_codes.csv")

async def process_file(file_path, hcc_csv, output_dir=None):
    """Processes a single file. If output_dir is provided, saves result to a .txt file."""
    file_name = os.path.basename(file_path)
    
    content = read_text_file(file_path)
    
    result = await run_pipeline(content, hcc_csv)
    
    if output_dir:
        output_file = os.path.join(output_dir, f"{file_name}.txt")
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write Extracted Conditions
            f.write("--- EXTRACTED CONDITIONS ---\n")
            if result["extracted_conditions"]:
                for i, cond in enumerate(result["extracted_conditions"], 1):
                    name = cond.get("condition_name", "N/A")
                    code = cond.get("icd_10_code", "N/A")
                    f.write(f"{i}. {name} - {code}\n")
            else:
                f.write("No conditions extracted.\n")
            
            f.write("\n")
            
            # Write HCC Relevant Matches
            f.write("--- HCC RELEVANT MATCHES ---\n")
            if result["hcc_matches"]:
                for i, match in enumerate(result["hcc_matches"], 1):
                    name = match.get("condition_name", "N/A")
                    code = match.get("icd_10_code", "N/A")
                    f.write(f"{i}. {name} - {code}\n")
            else:
                f.write("No HCC relevant codes found.\n")
        return f"Results saved to {output_file}"
    else:
        return result

async def run_batch(input_dir, output_dir, hcc_csv):
    """Processes all files in input_dir and saves results to output_dir."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        logger.info(f"Created output directory: {output_dir}")

    input_files = glob.glob(os.path.join(input_dir, "*"))
    input_files = [f for f in input_files if os.path.isfile(f)]
    
    if not input_files:
        logger.warning(f"No files found in {input_dir}")
        return

    logger.info(f"Found {len(input_files)} files to process in {input_dir}")
    
    # Process in batches of 4
    for i in range(0, len(input_files), 4):
        batch = input_files[i:i+4]
        tasks = [process_file(f, hcc_csv, output_dir) for f in batch]
        results = await asyncio.gather(*tasks)
        for r in results:
            logger.info(r)

async def main():
    parser = argparse.ArgumentParser(description="AI Medical Coder CLI")
    parser.add_argument("--input", help="Path to a single clinical note text file")
    parser.add_argument("--hcc-csv", default=DEFAULT_HCC_CSV, help="Path to HCC CSV mapping file")
    parser.add_argument("--batch", action="store_true", help="Run in batch mode (processes all files in input dir)")
    parser.add_argument("--input-dir", default=DEFAULT_INPUT_DIR, help="Directory containing clinical notes for batch processing")
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help="Directory to save batch processing results")
    
    args = parser.parse_args()
    
    if args.input:
        # Single file mode
        if not os.path.exists(args.input):
            logger.error(f"Error: File {args.input} not found.")
            return
        logger.info(f"Processing single file: {args.input}")
        result = await process_file(args.input, args.hcc_csv)
        logger.info("\n--- RESULTS ---")
        logger.info(json.dumps(result, indent=2))
    elif args.batch or not any(vars(args).values()):
        # Batch mode (Default if no args or --batch)
        await run_batch(args.input_dir, args.output_dir, args.hcc_csv)
    else:
        # Fallback to batch if no specific input but dirs are provided
        await run_batch(args.input_dir, args.output_dir, args.hcc_csv)

if __name__ == "__main__":
    asyncio.run(main())
