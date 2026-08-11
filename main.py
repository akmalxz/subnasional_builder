import time
from queue_builder import build_processing_queues
from harvester import stage_files_for_location
from merger import merge_staged_pdfs

# Import all settings from our central config file
from config import CSV_FILE, INPUT_DIR, STAGING_DIR, OUTPUT_DIR

def run_pipeline():
    print("==================================================")
    print("🚀 INITIALIZING SUBNASIONAL PUBLISHING PIPELINE")
    print("==================================================")
    
    # 1. Build the Master Queues
    parlimen_queue, dun_queue = build_processing_queues(CSV_FILE)
    
    # Run the entire country queue
    test_queue = parlimen_queue
    
    print(f"\n[INFO] Found {len(test_queue)} locations in the current batch queue.")
    time.sleep(1)

    # 2. The Master Assembly Loop
    success_count = 0
    fail_count = 0
    error_summary = [] # <-- NEW: This list holds all our failure reports

    for loc_data in test_queue:
        loc_code = loc_data.get('kod_parlimen', loc_data.get('kod_dun'))
        loc_name = loc_data.get('nama_parlimen', loc_data.get('nama_dun'))
        
        print(f"\n==================================================")
        print(f"⚙️ PROCESSING: {loc_code} - {loc_name}")
        print(f"==================================================")
        
        # Step A: Harvest and Stage (Now unpacks 3 variables)
        is_staged, staging_path, missing_files = stage_files_for_location(loc_data, INPUT_DIR, STAGING_DIR)
        
        # Step B: Merge if staging was successful
        if is_staged:
            try:
                merge_staged_pdfs(staging_path, OUTPUT_DIR, loc_data)
                success_count += 1
            except Exception as e:
                print(f"  [CRITICAL ERROR] Failed to merge {loc_code}: {e}")
                fail_count += 1
                # <-- NEW: Log a Critical Error
                error_summary.append(f"❌ {loc_code} {loc_name} - Merge Failed: {e}") 
        else:
            print(f"  [SKIPPED] Assembly halted for {loc_code} due to missing files.")
            fail_count += 1
            # <-- NEW: Log a Missing File Skip
            error_summary.append(f"⚠️  {loc_code} {loc_name} - Missing {len(missing_files)} file(s): {', '.join(missing_files)}")

    # 3. Final Report
    print("\n==================================================")
    print("✅ BATCH PROCESSING COMPLETE")
    print("==================================================")
    print(f"Successfully Generated : {success_count} books")
    print(f"Failed / Skipped       : {fail_count} books")
    print("==================================================")

    # <-- NEW: Print the beautiful summary block at the very end
    if error_summary:
        print("\n📋 ERROR & SKIP SUMMARY:")
        print("--------------------------------------------------")
        for error in error_summary:
            print(error)
        print("--------------------------------------------------")

if __name__ == "__main__":
    run_pipeline()