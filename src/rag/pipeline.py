import os
import uuid

import chromadb

from dotenv import load_dotenv
from openai import OpenAI

from chromadb.utils import (
    embedding_functions
)

from src.rag.chunker import TextChunker

from src.core.config import (
    CHROMADB_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    CHAT_MODEL,
)

load_dotenv()


class RAGPipeline:

    def __init__(self):

        self.openai_client = OpenAI()

        self.chroma_client = (
            chromadb.PersistentClient(
                path=str(CHROMADB_DIR)
            )
        )

        self.embedding_function = (
            embedding_functions.OpenAIEmbeddingFunction(
                api_key=os.getenv(
                    "OPENAI_API_KEY"
                ),
                model_name=EMBEDDING_MODEL
            )
        )

        self.collection = (
            self.chroma_client
            .get_or_create_collection(
                name=COLLECTION_NAME,
                embedding_function=(
                    self.embedding_function
                )
            )
        )

        self.chunker = TextChunker()

        print(
            f"Collection: {COLLECTION_NAME} | "
            f"Documents: {self.collection.count()}"
        )

    def index_document(
        self,
        text: str,
        metadata: dict,
    ) -> int:

        self.collection.delete(
            where={
                "source": metadata["source"]
            }
        )

        chunks = self.chunker.split(
            text
        )

        ids = [
            f"doc_{uuid.uuid4().hex[:8]}"
            for _ in chunks
        ]

        metadatas = []

        for index, _ in enumerate(chunks):

            chunk_metadata = metadata.copy()

            chunk_metadata["chunk_index"] = index

            chunk_metadata["chunk_total"] = (
                len(chunks)
            )

            metadatas.append(
                chunk_metadata
            )

        self.collection.add(
            ids=ids,
            documents=chunks,
            metadatas=metadatas
        )

        return len(chunks)

    def retrieve_context(
        self,
        question: str,
        n_fragments: int = 3,
    ) -> list[dict]:

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_texts=[question],
            n_results=min(
                n_fragments,
                self.collection.count()
            ),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        fragments = []

        for index in range(
            len(results["documents"][0])
        ):

            fragments.append({
                "text": (
                    results["documents"][0][index]
                ),
                "metadata": (
                    results["metadatas"][0][index]
                ),
                "distance": round(
                    results["distances"][0][index],
                    3
                ),
            })

        return fragments

    def answer(
        self,
        question: str,
        n_fragments: int = 3,
    ) -> dict:

        fragments = self.retrieve_context(
            question=question,
            n_fragments=n_fragments,
        )

        if not fragments:

            return {
                "answer": (
                    "I could not find relevant "
                    "information in the "
                    "knowledge base."
                ),
                "used_fragments": [],
            }

        context_text = "\n\n---\n\n".join([

            (
                f"[Source: "
                f"{fragment['metadata'].get('source', 'unknown')}]\n"
                f"{fragment['text']}"
            )

            for fragment in fragments
        ])

        system_prompt = """
You are an expert technical assistant.

You must answer ONLY using the provided context.

Rules:
- If the answer is not in the context, say so clearly.
- Do not invent information.
- Keep shell commands, SQL, and code exactly as provided.
- Be concise and technical.
- Respond in the same language as the question.
"""

        user_prompt = f"""
Context:

{context_text}

Question:
{question}
"""

        response = (
            self.openai_client
            .chat
            .completions
            .create(
                model=CHAT_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ],
                temperature=0.1,
            )
        )

        return {
            "answer": (
                response
                .choices[0]
                .message.content
            ),
            "used_fragments": fragments,
            "tokens_used": (
                response
                .usage
                .total_tokens
            ),
        }