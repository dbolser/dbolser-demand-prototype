import pandas as pd
import numpy as np
import time

INPUT_CSV = "./records/demand.csv"
OUTPUT_PARQUET = "./records/demand.parquet"
BATCH_SIZE = 10  

def get_embeddings_batch(texts):

    return [np.random.rand(1536).tolist() for _ in texts]


def csv_to_vector_parquet(csv_path, parquet_path):
    df = pd.read_csv(csv_path)

    if 'id' not in df.columns:
        print("⚠️ No 'id' column found. Generating generic IDs...")
        df['id'] = [f"doc_{i}" for i in range(len(df))]
    
    text_col = 'description'
    if text_col not in df.columns:
        raise ValueError(f"Column '{text_col}' not found in CSV.")

    print(f"🧠 Generating embeddings in batches of {BATCH_SIZE}...")
    
    all_vectors = []
    total_rows = len(df)
    
    for i in range(0, total_rows, BATCH_SIZE):
        # Create the batch
        batch_texts = df[text_col].iloc[i : i + BATCH_SIZE].astype(str).tolist()
        
        try:
            # Call the embedding function
            batch_vectors = get_embeddings_batch(batch_texts)
            all_vectors.extend(batch_vectors)
            print(f"   ✓ Processed {min(i + BATCH_SIZE, total_rows)}/{total_rows}")
            
            # Optional: Sleep to avoid hitting rate limits if using a strict API
            # time.sleep(0.1) 
            
        except Exception as e:
            print(f"   ❌ Error in batch starting at index {i}: {e}")
           
            raise e

    # Assign the complete list of vectors back to the DataFrame
    df['values'] = all_vectors

    # B. Package Metadata (Same as before)
    print("📦 Packing metadata...")
    cols_to_exclude = ['id', 'values']
    metadata_cols = [c for c in df.columns if c not in cols_to_exclude]

    def create_metadata(row):
        return {col: row[col] for col in metadata_cols if pd.notnull(row[col])}

    df['metadata'] = df.apply(create_metadata, axis=1)

    # C. Save to Parquet
    final_df = df[['id', 'values', 'metadata']]
    
    print(f"💾 Saving to {parquet_path}...")
    final_df.to_parquet(parquet_path, engine='pyarrow', compression='snappy')
    print("✅ Done!")

if __name__ == "__main__":



    csv_to_vector_parquet(INPUT_CSV, OUTPUT_PARQUET)