from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchText

client = QdrantClient(host="localhost", port=6333)

print("Connecting to Qdrant...")

# Search and delete test products
results = client.scroll(
    collection_name="westside_chatbot",
    scroll_filter=Filter(
        must=[
            FieldCondition(
                key="metadata.title",
                match=MatchText(text="Test for review")
            )
        ]
    ),
    limit=100
)

ids_to_delete = [point.id for point in results[0]]
if ids_to_delete:
    print(f"Found {len(ids_to_delete)} test products. Deleting...")
    client.delete(
        collection_name="westside_chatbot",
        points_selector=ids_to_delete
    )
    print(f"Deleted {len(ids_to_delete)} test products successfully.")
else:
    print("No test products found with title 'Test for review'.")
