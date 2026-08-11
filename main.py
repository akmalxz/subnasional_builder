import time
from queue_builder import build_processing_queues
from harvester import stage_files_for_location
from merger import merge_staged_pdfs

# Configuration Constants
CSV_FILE = 'negeri_parlimen_dun.csv'
INPUT_DIR = 'input_2025' # Matching the folder name from your terminal output
STAGING_DIR = 'temp_staging'
OUTPUT_DIR = 'output_2025'

def run_pipeline():
    print("==================================================")
    print("🚀 INITIALIZING SUBNASIONAL PUBLISHING PIPELINE")
    print("==================================================")
    
    # 1. Build the Master Queues
    parlimen_queue, dun_queue = build_processing_queues(CSV_FILE)
    
    # For safe testing, let's filter the queue to ONLY run Perlis Parliaments first.
    # (To run the whole country, simply remove this filter block)
    test_queue = [loc for loc in parlimen_queue if loc['nama_negeri'] == 'Perlis']
    
    print(f"\n[INFO] Found {len(test_queue)} locations in the current batch queue.")
    time.sleep(1) # Brief pause so you can read the output

    # 2. The Master Assembly Loop
    success_count = 0
    fail_count = 0

    for loc_data in test_queue:
        loc_code = loc_data.get('kod_parlimen', loc_data.get('kod_dun'))
        
        print(f"\n==================================================")
        print(f"⚙️ PROCESSING: {loc_code} - {loc_data.get('nama_parlimen', loc_data.get('nama_dun'))}")
        print(f"==================================================")
        
        # Step A: Harvest and Stage
        is_staged, staging_path = stage_files_for_location(loc_data, INPUT_DIR, STAGING_DIR)
        
        # Step B: Merge if staging was successful
        if is_staged:
            try:
                merge_staged_pdfs(staging_path, OUTPUT_DIR, loc_data)
                success_count += 1
            except Exception as e:
                print(f"  [CRITICAL ERROR] Failed to merge {loc_code}: {e}")
                fail_count += 1
        else:
            print(f"  [SKIPPED] Assembly halted for {loc_code} due to missing files.")
            fail_count += 1

    # 3. Final Report
    print("\n==================================================")
    print("✅ BATCH PROCESSING COMPLETE")
    print("==================================================")
    print(f"Successfully Generated : {success_count} books")
    print(f"Failed / Skipped       : {fail_count} books")
    print("==================================================")

if __name__ == "__main__":
    run_pipeline()