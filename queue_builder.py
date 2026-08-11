import pandas as pd
from config import VIP_PARLIMEN # <-- Added import

def build_processing_queues(csv_path):
    print("Loading Master CSV...")
    df = pd.read_csv(csv_path)

    # QUEUE A: PARLIMEN
    parlimen_df = df[['kod_parlimen', 'nama_parlimen', 'nama_negeri']].drop_duplicates().copy()
    parlimen_df['Mode'] = 'Parlimen'
    parlimen_df['Is_VIP'] = parlimen_df['kod_parlimen'].isin(VIP_PARLIMEN) 
    queue_parlimen = parlimen_df.to_dict('records')

    # QUEUE B: DUN
    dun_df = df[['kod_dun', 'nama_dun', 'nama_negeri']].dropna(subset=['kod_dun']).drop_duplicates().copy()
    dun_df['Mode'] = 'DUN'
    dun_df['Is_VIP'] = False 
    queue_dun = dun_df.to_dict('records')

    return queue_parlimen, queue_dun

if __name__ == "__main__":
    from config import CSV_FILE
    parlimen_list, dun_list = build_processing_queues(CSV_FILE)
    print(f"\nSuccessfully built queues!")
    print(f"Total Parliaments to process: {len(parlimen_list)}")
    print(f"Total DUNs to process: {len(dun_list)}")