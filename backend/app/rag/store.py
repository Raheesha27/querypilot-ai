import uuid

from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
client = QdrantClient(path="qdrant_data")
splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)

if not client.collection_exists("docs"):
    client.create_collection(
        "docs",
        vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
    )

def add_document(filename, pages):
    points = []
    for page in pages:
        for i, chunk in enumerate(splitter.split_text(page["text"])):
            key = f"{filename}-{page['page']}-{i}"
            points.append(models.PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, key)),
                vector=model.encode(chunk).tolist(),
                payload={"file": filename, "page": page["page"], "chunk": i, "text": chunk},
            ))
    if points:
        client.upsert("docs", points)
    return len(points)

def search(query, limit=4):
    result = client.query_points("docs", query=model.encode(query).tolist(), limit=limit)
    return [point.payload for point in result.points]
def search_with_context(query, limit=4):
    pages = set()
    for hit in search(query, limit):
        pages.add((hit["file"], hit["page"]))
        pages.add((hit["file"], hit["page"] + 1))

    chunks = []
    for file, page in sorted(pages):
        match = models.Filter(must=[
            models.FieldCondition(key="file", match=models.MatchValue(value=file)),
            models.FieldCondition(key="page", match=models.MatchValue(value=page)),
        ])
        points, _ = client.scroll("docs", scroll_filter=match, limit=50)
        chunks += sorted((p.payload for p in points), key=lambda c: c.get("chunk", 0))
    return chunks