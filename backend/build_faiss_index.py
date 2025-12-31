import faiss
import numpy as np
import os

DATA_PATH = '../data'
INDEX_OUTPUT_PATH = '../data/my_index.faiss'

def build_index():
    print("Loading embeddings...")
    if not os.path.exists(f'{DATA_PATH}/embeddings.npy'):
        print(f"Error: {DATA_PATH}/embeddings.npy not found.")
        return
    
    embeddings = np.load(f'{DATA_PATH}/embeddings.npy')
    d = embeddings.shape[1]
    
    print(f"Building Index (Dimension={d})...")
    index = faiss.IndexFlatL2(d)
    index.add(embeddings)
    
    print(f"Saving index to {INDEX_OUTPUT_PATH}...")
    faiss.write_index(index, INDEX_OUTPUT_PATH)
    
    print(f"Success! Index contains {index.ntotal} vectors.")

if __name__ == "__main__":
    build_index()
