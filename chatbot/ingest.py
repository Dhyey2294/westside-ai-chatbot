import os
import json
import time
import torch
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_qdrant import QdrantVectorStore

def main():
    start_time = time.time()
    load_dotenv()
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    print("Loading HuggingFace Embedding Model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": device},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 128
        }
    )
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    all_docs = []
    product_docs_count = 0
    policy_docs_count = 0
    
    print("Loading product data...")
    with open(os.path.join(data_dir, "products.json"), "r", encoding="utf-8") as f:
        products = json.load(f)
        
    with open(os.path.join(data_dir, "products_for_rag.json"), "r", encoding="utf-8") as f:
        rag_texts = json.load(f)
        
    for i, prod in enumerate(products):
        text = rag_texts[i]
        
        # Robust handling for prices mapped identically to spec constraints
        pr = prod.get("price", 0)
        opr = prod.get("original_price", 0)
        try:
            pr = int(pr)
        except Exception:
            pr = 0
            
        try:
            opr = int(opr)
        except Exception:
            opr = 0
            
        metadata = {
            "source": "product",
            "product_id": str(prod.get("id", "")),
            "title": prod.get("title", ""),
            "brand": prod.get("brand", ""),
            "category": prod.get("category", ""),
            "gender": prod.get("gender", ""),
            "price": pr,
            "original_price": opr,
            "discount": prod.get("discount", ""),
            "availability": bool(prod.get("availability", False)),
            "url": prod.get("url", ""),
            # BUG 3: Robust Image Mapping (Multiple Fields)
            "image": (
                (
                    "https:" + prod.get("images")[0] if isinstance(prod.get("images"), list) and len(prod.get("images")) > 0 and prod.get("images")[0].startswith("//") else 
                    ("https://" + prod.get("images")[0] if isinstance(prod.get("images"), list) and len(prod.get("images")) > 0 and not prod.get("images")[0].startswith("http") else 
                    (prod.get("images")[0] if isinstance(prod.get("images"), list) and len(prod.get("images")) > 0 else ""))
                ) or 
                (
                    ("https:" + prod.get("image") if prod.get("image").startswith("//") else 
                    ("https://" + prod.get("image") if not prod.get("image").startswith("http") else prod.get("image")))
                    if prod.get("image") and isinstance(prod.get("image"), str) else ""
                ) or 
                (
                    ("https:" + prod.get("image_url") if prod.get("image_url").startswith("//") else 
                    ("https://" + prod.get("image_url") if not prod.get("image_url").startswith("http") else prod.get("image_url")))
                    if prod.get("image_url") and isinstance(prod.get("image_url"), str) else ""
                )
            ),
            "images": prod.get("images", []),
        }
        all_docs.append(Document(page_content=text, metadata=metadata))
        product_docs_count += 1
        
    print(f"Loaded {product_docs_count} product documents.")
    
    print("Loading policy documents...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    
    policy_files = [
        "about_us.txt",
        "contact_us.txt",
        "refund_policy.txt",
        "shipping_policy.txt",
        "privacy_policy.txt",
        "terms_of_service.txt"
    ]
    
    for filename in policy_files:
        filepath = os.path.join(data_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            
            chunks = text_splitter.split_text(text)
            for chunk in chunks:
                metadata = {
                    "source": "policy",
                    "filename": filename.replace(".txt", "")
                }
                all_docs.append(Document(page_content=chunk, metadata=metadata))
                policy_docs_count += 1
        else:
            print(f"Warning: {filename} not found.")
            
    print(f"Loaded {policy_docs_count} policy chunks.")
    
    total = len(all_docs)
    print(f"Total documents to embed: {total}")
    
    # ---------------------------------------------------------
    # QDRANT SETUP
    # ---------------------------------------------------------
    print("Setting up Qdrant locally...")
    client = QdrantClient(host="localhost", port=6333)
    
    collections = [c.name for c in client.get_collections().collections]
    if "westside_chatbot" in collections:
        client.delete_collection("westside_chatbot")
        print("Deleted existing collection")

    client.create_collection(
        collection_name="westside_chatbot",
        vectors_config=VectorParams(
            size=384,
            distance=Distance.COSINE
        )
    )
    print("Created collection: westside_chatbot")

    vector_store = QdrantVectorStore(
        client=client,
        collection_name="westside_chatbot",
        embedding=embeddings
    )

    print("Uploading to Qdrant...")
    batch_size = 500
    for i in range(0, total, batch_size):
        batch = all_docs[i:i+batch_size]
        vector_store.add_documents(batch)
        print(f"Uploaded {min(i+batch_size, total)}/{total} documents")
        
    end_time = time.time()
    
    print("\n--- Summary ---")
    print(f"Total documents uploaded: {total}")
    print(f"Product documents count: {product_docs_count}")
    print(f"Policy documents count: {policy_docs_count}")
    print("Collection name: westside_chatbot")
    print(f"Time taken: {round(end_time - start_time, 2)} seconds")
    print("Qdrant dashboard URL: http://localhost:6333/dashboard")

if __name__ == "__main__":
    main()
