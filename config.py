# config.py

# ==========================================
# 1. FILE PATHS & DIRECTORIES
# ==========================================
CSV_FILE = r'C:\Users\rubiah\Desktop\Subnasional 2026\parlimen_dun_python_compiler\negeri_parlimen_dun.csv'
INPUT_DIR = r'C:\Users\rubiah\Desktop\Subnasional 2026\parlimen_dun_python_compiler\input_2025'
STAGING_DIR = r"C:\Users\rubiah\Desktop\Subnasional 2026\parlimen_dun_python_compiler\temp_staging"
OUTPUT_DIR = r'C:\Users\rubiah\Desktop\Subnasional 2026\parlimen_dun_python_compiler\output_2025'

# ==========================================
# 2. VIP LOCATIONS (Ringkasan Penemuan)
# ==========================================
VIP_PARLIMEN = ['P.063', 'P.075', 'P.085', 'P.092', 'P.194']

# ==========================================
# 3. THE ROUTING CONFIGURATION
# ==========================================
ELEMENT_ROUTING = {
    '1.0 Cover': {'type': 'location_specific_flat'},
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
    '7.1 Ringkasan Penemuan': {'type': 'vip_conditional_flat'},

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