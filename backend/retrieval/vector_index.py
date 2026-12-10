"""Qdrant cosine index. Indexing is an explicit operation, not done on every request."""
import uuid
from backend.core.config import get_settings
from backend.data.embeddings import embed

class VectorIndex:
    def __init__(self):
        from qdrant_client import QdrantClient
        s=get_settings()
        self.client=QdrantClient(url=s.qdrant_url, api_key=s.QDRANT_API_KEY, timeout=15)
        self.collection=s.QDRANT_COLLECTION_NAME

    @staticmethod
    def point_id(slug: str) -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f'it-terms-ai:{slug}'))

    def upsert(self, entries: list[dict]) -> int:
        if not entries: return 0
        from qdrant_client.models import Distance, VectorParams, PointStruct
        vectors=embed([e['name']+' '+e['definition'] for e in entries])
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(self.collection, vectors_config=VectorParams(size=len(vectors[0]),distance=Distance.COSINE))
        points=[PointStruct(id=self.point_id(e['slug']),vector=vec,payload=e) for e,vec in zip(entries,vectors)]
        self.client.upsert(self.collection,points=points,wait=True)
        return len(points)

    def search(self, query: str, limit: int = 5) -> list[dict]:
        if not self.client.collection_exists(self.collection): return []
        vector=embed([query])[0]
        results=self.client.query_points(collection_name=self.collection,query=vector,limit=limit,with_payload=True)
        return [{**(point.payload or {}), 'score':point.score,'retriever':'vector'} for point in results.points]
