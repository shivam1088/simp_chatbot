# app/vector/qdrant.py

import uuid
from typing import List
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from app.core import settings


class QdrantVectorDB:
    def __init__(self, vector_size: int):
        self.client = QdrantClient(url=settings.QDRANT_URL)
        self.vector_size = vector_size
        self._create_collection()

    def _create_collection(self):
        collections = [
            c.name for c in self.client.get_collections().collections
        ]

        if settings.QDRANT_COLLECTION in collections:
            info = self.client.get_collection(settings.QDRANT_COLLECTION)
            vectors = info.config.params.vectors
            existing_size = getattr(vectors, "size", None)
            if existing_size is not None and existing_size != self.vector_size:
                self.client.delete_collection(settings.QDRANT_COLLECTION)
                collections.remove(settings.QDRANT_COLLECTION)

        if settings.QDRANT_COLLECTION not in collections:
            self.client.create_collection(
                collection_name=settings.QDRANT_COLLECTION,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE,
                ),
            )

    def upsert_documents(self, embeddings, texts, metadata):
        points = []

        for emb, text in zip(embeddings, texts):
            points.append({
                "id": str(uuid.uuid4()),
                "vector": emb,
                "payload": {
                    "text": text,
                    "metadata": metadata,
                },
            })

        self.client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=points,
        )

    def similarity_search(self, query_embedding, top_k: int = 5):
        # Use the correct search method - it's directly on the client, not on http
        results = self.client.search(
            collection_name=settings.QDRANT_COLLECTION,
            query_vector=query_embedding,  # Changed from 'vector' to 'query_vector'
            limit=top_k,
            with_payload=True,
        )
        
        return [
            {
                "text": r.payload["text"],  # Access as attribute, not dict key
                "metadata": r.payload.get("metadata", {}),
                "score": r.score,
            }
            for r in results
        ]