import pandas as pd

# 1. The Hardcoded VIP List (Update these with your actual 5 codes)
VIP_PARLIMEN = ['P.063', 'P.075', 'P.085', 'P.092', 'P.194']

def build_processing_queues(csv_path):
    print("Loading Master CSV...")
    # Load the raw data
    df = pd.read_csv(csv_path)

    # ---------------------------------------------------------
    # QUEUE A: PARLIMEN
    # ---------------------------------------------------------
    # Extract only Parliament-level columns and remove duplicates
    parlimen_df = df[['kod_parlimen', 'nama_parlimen', 'nama_negeri']].drop_duplicates().copy()
    
    # Add the Routing Flags
    parlimen_df['Mode'] = 'Parlimen'
    # .isin() checks our hardcoded list and assigns True or False automatically
    parlimen_df['Is_VIP'] = parlimen_df['kod_parlimen'].isin(VIP_PARLIMEN) 
    
    # Convert to a list of dictionaries (easy to loop through later)
    queue_parlimen = parlimen_df.to_dict('records')

    # ---------------------------------------------------------
    # QUEUE B: DUN
    # ---------------------------------------------------------
    # Extract DUN-level columns. We drop rows where kod_dun is empty 
    # (crucial for Federal Territories like Putrajaya which have no DUNs)
    dun_df = df[['kod_dun', 'nama_dun', 'nama_negeri']].dropna(subset=['kod_dun']).drop_duplicates().copy()
    
    # Add the Routing Flags
    dun_df['Mode'] = 'DUN'
    dun_df['Is_VIP'] = False # DUNs never get the Ringkasan Penemuan
    
    queue_dun = dun_df.to_dict('records')

    return queue_parlimen, queue_dun

# --- Execution & Testing ---
if __name__ == "__main__":
    # Ensure 'negeri_parlimen_dun.csv' is in the same folder as this script
    parlimen_list, dun_list = build_processing_queues('negeri_parlimen_dun.csv')

    print(f"\nSuccessfully built queues!")
    print(f"Total Parliaments to process: {len(parlimen_list)}")
    print(f"Total DUNs to process: {len(dun_list)}")
    
    print("\n--- Sample Parlimen Queue Data ---")
    # Print the first 3 Parliaments to verify the structure
    for p in parlimen_list[:3]:
        print(p)
        
    print("\n--- Sample DUN Queue Data ---")
    # Print the first 3 DUNs to verify the structure
    for d in dun_list[:3]:
        print(d)