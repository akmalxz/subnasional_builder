import os
import shutil
from pathlib import Path

# ==========================================
# 1. THE ROUTING CONFIGURATION
# ==========================================
ELEMENT_ROUTING = {
    '1.0 Cover': {'type': 'location_specific'},
    '2.0 Pemakluman': {'type': 'location_specific'},
    '3.0 Hakcipta': {'type': 'location_specific'},
    '4.0 Kata Pengantar': {'type': 'location_specific'},
    '5.0 Isi Kandungan': {'type': 'location_specific'},

    '5.5 Latar Belakang Separator': {
        'type': 'static_file', 
        'filename': '5.5_LATAR BELAKANG.pdf' 
    }, 
    '6.0 Latar Belakang': {'type': 'location_specific'},

    '6.5 Sosioekonomi Separator': {
        'type': 'static_file',
        'filename': '6.5_SEPINTAS LALU SOSIOEKONOMI.pdf'
    },
    '7.0 Infografik': {'type': 'location_specific'},

    '7.05 Ringkasan Penemuan Separator': {
        'type': 'vip_conditional_static',
        'filename': '7.0.5 RINGKASAN PENEMUAN.pdf' 
    }, 
    '7.1 Ringkasan Penemuan': {'type': 'vip_conditional'},

    # Corrected back to non_vip_conditional_static!
    '7.5 Indikator Sosial Separator': {
        'type': 'non_vip_conditional_static',
        'filename': '7.5_INDIKATOR SOSIAL.pdf' 
    }, 
    
    '8.0 Jadual1-13': {'type': 'location_specific'},
    
    '9.0a Jadual Malaysia': {
        'type': 'universal_shared', 
        'folder': '9.0 Jadual Malaysia & Negeri/MALAYSIA'
    },
    '9.0b Jadual Negeri': {
        'type': 'state_shared', 
        'folder': '9.0 Jadual Malaysia & Negeri/NEGERI'
    },
    
    '9.5 Maklumat Umum Separator': {
        'type': 'static_file',
        'filename': '9.5_MAKLUMAT UMUM.pdf'
    },
    '10.0 Maklumat Umum': {'type': 'state_shared'},
    '11.0 Cover Belakang': {'type': 'state_shared'}
}

# ==========================================
# 2. THE SEARCH HELPER
# ==========================================
def find_matching_file(directory: Path, search_string: str) -> Path:
    if not directory.exists():
        return None
        
    for file in directory.glob('*.pdf'):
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
            
        elif route_type == 'state_shared':
            search_dir = Path(input_base_dir) / target_folder
            src_file = find_matching_file(search_dir, state)
            
        elif route_type == 'universal_shared':
            search_dir = Path(input_base_dir) / target_folder
            src_file = next(search_dir.glob('*.pdf'), None)
            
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
            
            # FIX 1: Prevent duplicate prefixes like "9.5_9.5_MAKLUMAT.pdf"
            if src_file.name.startswith(prefix):
                dest_name = src_file.name
            else:
                dest_name = f"{prefix}_{src_file.name}"
                
            dest_file = staging_dir / dest_name
            shutil.copy(src_file, dest_file)
            print(f"  [COPIED] {route_key} -> {dest_name}")
            staged_count += 1
            
            # FIX 2: Auto-inject "00_BLANK PAGE.pdf" immediately after any Separator
            if "Separator" in route_key:
                blank_src = Path(input_base_dir) / "00_BLANK PAGE.pdf"
                if blank_src.exists():
                    # We add a '1' to the prefix (e.g., 5.5 becomes 5.51) so the Merger sorts it right after the separator
                    blank_dest = staging_dir / f"{prefix}1_BLANK_PAGE.pdf"
                    shutil.copy(blank_src, blank_dest)
                    print(f"    ↳ [INSERTED] Blank Page -> {blank_dest.name}")
                else:
                    print(f"    ↳ [WARNING] '00_BLANK PAGE.pdf' not found in {input_base_dir}. Cannot insert blank page.")

        else:
            print(f"  [ERROR] Missing: Could not find required PDF in {target_folder if 'static' not in route_type else config.get('filename')}")
            missing_files.append(route_key)

    # ==========================================
    # 4. DYNAMIC GATEKEEPER VALIDATION
    # ==========================================
    expected_count = 0
    for key, config in ELEMENT_ROUTING.items():
        if config['type'] in ['vip_conditional', 'vip_conditional_static'] and not is_vip:
            continue
        if config['type'] == 'non_vip_conditional_static' and is_vip:
            continue
        expected_count += 1
    
    if staged_count == expected_count:
        print(f"  [SUCCESS] All {staged_count}/{expected_count} core files staged for {loc_code}.")
        return True, staging_dir
    else:
        print(f"  [FAILED] Found {staged_count}/{expected_count} files. Halting merge for {loc_code}.")
        return False, staging_dir

if __name__ == "__main__":
    sample_parlimen = {
        'kod_parlimen': 'P.001', 
        'nama_parlimen': 'Padang Besar', 
        'nama_negeri': 'Perlis', 
        'Mode': 'Parlimen', 
        'Is_VIP': False
    }
    success, path = stage_files_for_location(sample_parlimen, "input_2025", "temp_staging")