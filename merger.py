import os
import shutil
import re
import logging
from pathlib import Path
from pypdf import PdfWriter, PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)

def merge_staged_pdfs(staging_dir, output_dir, loc_data):
    """
    Takes a verified staging directory, merges all PDFs in sequential order,
    and outputs a final Laporan Penuh.
    """
    mode = loc_data['Mode']
    state = loc_data['nama_negeri']
    
    if mode == 'Parlimen':
        loc_code = loc_data['kod_parlimen']
        loc_name = loc_data['nama_parlimen']
    else:
        loc_code = loc_data['kod_dun']
        loc_name = loc_data['nama_dun']

    # Ensure output directories exist
    # e.g., output_2024/Parlimen/Perlis/
    final_output_folder = Path(output_dir) / mode / state
    final_output_folder.mkdir(parents=True, exist_ok=True)
    
    final_filename = f"{loc_code}_{loc_name.replace(' ', '_')}_Laporan_Penuh.pdf"
    final_path = final_output_folder / final_filename

    # Initialize the PDF Writer
    merger = PdfWriter()
    
    # 1. Grab all PDFs in the staging folder
    pdf_files = list(Path(staging_dir).glob('*.pdf'))
    
    # --- THE FIX: Natural Sorting ---
    def natural_keys(path_obj):
        # Breaks "10.0_Cover" into [10, '.', 0, '_Cover'] so numbers are sorted mathematically
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', path_obj.name)]
    
    # 2. Sort them using the natural key
    pdf_files.sort(key=natural_keys)

    print(f"\n--- Merging {mode}: {loc_code} {loc_name} ---")
    
    # 3. Stitch them together
    for pdf_path in pdf_files:
        print(f"  [MERGING] {pdf_path.name}")
        
        # Open the reader for this specific file
        reader = PdfReader(str(pdf_path))
        
        # Append all pages to the master writer
        merger.append(reader)
        
        # --- The TOC Placeholder Injection ---
        # If the file we just merged was '4.0_Kata_Pengantar.pdf', we inject a blank page right after it.
        # This reserves space for the future '5.0 Isi Kandungan' generation.
        if pdf_path.name.startswith("4.0_"):
            print(f"  [INJECTING] Blank Placeholder Page for future Isi Kandungan")
            merger.add_blank_page()

    # 4. Save the final compiled book
    with open(final_path, "wb") as output_file:
        merger.write(output_file)
        
    print(f"  [SUCCESS] Saved Master Report to: {final_path}")

    # 5. Clean up the temporary staging folder to save disk space
    shutil.rmtree(staging_dir)
    print(f"  [CLEANUP] Deleted temporary folder: {staging_dir}")

# --- Testing the Merger ---
if __name__ == "__main__":
    # Simulate the exact data we just harvested
    sample_parlimen = {
        'kod_parlimen': 'P.001', 
        'nama_parlimen': 'Padang Besar', 
        'nama_negeri': 'Perlis', 
        'Mode': 'Parlimen', 
        'Is_VIP': False
    }

    # The staging folder name your harvester just created
    staging_target = Path("temp_staging") / "P.001_Padang_Besar"
    
    if staging_target.exists():
        merge_staged_pdfs(staging_target, "output_2025", sample_parlimen)
    else:
        print("Please run harvester.py first to generate the staging folder!")