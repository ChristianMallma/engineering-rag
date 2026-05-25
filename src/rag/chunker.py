from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from src.core.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


class TextChunker:

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ):

        self.chunk_size = chunk_size

        self.chunk_overlap = chunk_overlap

        self.splitter = (
            RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                separators=[
                    "\n\n",
                    "\n",
                    ". ",
                    " ",
                    ""
                ]
            )
        )

    def split(
        self,
        text: str
    ) -> list[str]:

        return self.splitter.split_text(text)