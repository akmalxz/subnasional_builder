import os
import shutil
from pathlib import Path

# Import the routing logic from our central config file
from config import ELEMENT_ROUTING

# ==========================================
# 2. THE SEARCH HELPER
# ==========================================
def find_matching_file(directory: Path, search_string: str) -> Path:
    if not directory.exists():
        return None
        
    for file in directory.glob('*.pdf'):
        # --- KOD BARU: Abaikan fail tersembunyi Mac (mula dengan . atau ._) ---
        if file.name.startswith('.'):
            continue
            
        if search_string.lower() in file.name.lower():
            return file
            
    return None

# ==========================================
# 3. THE SMART HARVESTER
# ==========================================
def stage_files_for_location(loc_data, input_base_dir, staging_base_dir):
    mode = loc_data['Mode']
    state = loc_data['nama_negeri']
    is_vip = loc_data['Is_VIP']
    
    if mode == 'Parlimen':
        loc_code = loc_data['kod_parlimen']
        loc_name = loc_data['nama_parlimen']
    else:
        loc_code = loc_data['kod_dun']
        loc_name = loc_data['nama_dun']

    folder_name = f"{loc_code}_{loc_name.replace(' ', '_')}"
    staging_dir = Path(staging_base_dir) / folder_name
    staging_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n--- Staging {mode}: {loc_code} {loc_name} ({state}) ---")
    
    staged_count = 0
    missing_files = []

    for route_key, config in ELEMENT_ROUTING.items():
        route_type = config['type']
        target_folder = config.get('folder', route_key) 
        src_file = None
        
        if route_type == 'location_specific':
            search_dir = Path(input_base_dir) / target_folder / state
            src_file = find_matching_file(search_dir, loc_code)
            
        elif route_type == 'location_specific_flat':
            search_dir = Path(input_base_dir) / target_folder
            src_file = find_matching_file(search_dir, loc_code)
            
        elif route_type == 'state_shared':
            search_dir = Path(input_base_dir) / target_folder
            src_file = find_matching_file(search_dir, state)
            
        elif route_type == 'universal_shared':
            search_dir = Path(input_base_dir) / target_folder
            src_file = next((f for f in search_dir.glob('*.pdf') if not f.name.startswith('.')), None)
            
        elif route_type == 'static_file':
            exact_filename = config['filename']
            src_file = Path(input_base_dir) / exact_filename 
            
        elif route_type == 'vip_conditional':
            if is_vip:
                search_dir = Path(input_base_dir) / target_folder / state
                src_file = find_matching_file(search_dir, loc_code)
            else:
                print(f"  [SKIP] {route_key} (Not a VIP location)")
                continue

        elif route_type == 'vip_conditional_flat':
            if is_vip:
                # Notice we do NOT append ' / state' at the end of the path
                search_dir = Path(input_base_dir) / target_folder
                src_file = find_matching_file(search_dir, loc_code)
            else:
                print(f"  [SKIP] {route_key} (Not a VIP location)")
                continue
                
        elif route_type == 'vip_conditional_static':
            if is_vip:
                exact_filename = config['filename']
                src_file = Path(input_base_dir) / exact_filename
            else:
                print(f"  [SKIP] {route_key} (Not a VIP location)")
                continue
                
        elif route_type == 'non_vip_conditional_static':
            if not is_vip:
                exact_filename = config['filename']
                src_file = Path(input_base_dir) / exact_filename
            else:
                print(f"  [SKIP] {route_key} (VIP Location - skipping non-VIP separator)")
                continue

        # --- PROCESS THE FILE IF FOUND ---
        if src_file and src_file.exists():
            prefix = route_key.split(' ')[0] 
            
            if src_file.name.startswith(prefix):
                dest_name = src_file.name
            else:
                dest_name = f"{prefix}_{src_file.name}"
                
            dest_file = staging_dir / dest_name
            shutil.copy(src_file, dest_file)
            print(f"  [COPIED] {route_key} -> {dest_name}")
            staged_count += 1
            
            if "Separator" in route_key:
                blank_src = Path(input_base_dir) / "00_BLANK PAGE.pdf"
                if blank_src.exists():
                    blank_dest = staging_dir / f"{prefix}1_BLANK_PAGE.pdf"
                    shutil.copy(blank_src, blank_dest)
                    print(f"    ↳ [INSERTED] Blank Page -> {blank_dest.name}")
                else:
                    print(f"    ↳ [WARNING] '00_BLANK PAGE.pdf' not found in {input_base_dir}. Cannot insert blank page.")

        else:
            print(f"  [ERROR] Missing: Could not find required PDF in {target_folder if 'static' not in route_type else config.get('filename')}")
            # Clean up the key name so the final report looks nice
            clean_name = route_key.split(' ', 1)[1] if ' ' in route_key else route_key
            missing_files.append(clean_name)

    # ==========================================
    # 4. DYNAMIC GATEKEEPER VALIDATION
    # ==========================================
    expected_count = 0
    for key, config in ELEMENT_ROUTING.items():
        if config['type'] in ['vip_conditional', 'vip_conditional_static', 'vip_conditional_flat'] and not is_vip:
            continue
        if config['type'] == 'non_vip_conditional_static' and is_vip:
            continue
        expected_count += 1
    
    if staged_count == expected_count:
        print(f"  [SUCCESS] All {staged_count}/{expected_count} core files staged for {loc_code}.")
        # <-- CHANGED: Now returns the missing_files list
        return True, staging_dir, missing_files
    else:
        print(f"  [FAILED] Found {staged_count}/{expected_count} files. Halting merge for {loc_code}.")
        # <-- CHANGED: Now returns the missing_files list
        return False, staging_dir, missing_files

if __name__ == "__main__":
    from config import INPUT_DIR, STAGING_DIR
    sample_parlimen = {
        'kod_parlimen': 'P.001', 
        'nama_parlimen': 'Padang Besar', 
        'nama_negeri': 'Perlis', 
        'Mode': 'Parlimen', 
        'Is_VIP': False
    }
    # <-- CHANGED: Captures 3 variables
    success, path, missing = stage_files_for_location(sample_parlimen, INPUT_DIR, STAGING_DIR)