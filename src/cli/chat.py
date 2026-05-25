from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.rag.pipeline import RAGPipeline

from src.loaders.pdf_loader import PDFLoader
from src.loaders.docx_loader import DocxLoader
from src.loaders.markdown_loader import (
    MarkdownLoader
)

from src.core.registry import IndexRegistry

from src.core.config import (
    DOCUMENTS_DIR,
    REGISTRY_FILE,
)

console = Console()


class ChatCLI:

    def __init__(self):

        self.pdf_loader = PDFLoader()

        self.docx_loader = DocxLoader()

        self.markdown_loader = (
            MarkdownLoader()
        )

        self.registry = IndexRegistry(
            REGISTRY_FILE
        )

        self.rag = RAGPipeline()

    def index_documents(self) -> int:

        pdf_files = (
            self.pdf_loader.get_files(
                DOCUMENTS_DIR
            )
        )

        docx_files = (
            self.docx_loader.get_files(
                DOCUMENTS_DIR
            )
        )

        markdown_files = (
            self.markdown_loader.get_files(
                DOCUMENTS_DIR
            )
        )

        all_documents = (
            pdf_files +
            docx_files +
            markdown_files
        )

        if not all_documents:

            console.print(
                "\n[yellow]No documents found "
                "inside documents directory[/yellow]"
            )

            return 0

        new_documents = [

            document

            for document in all_documents

            if not self.registry.is_indexed(
                document
            )
        ]

        if not new_documents:

            console.print(
                "[green]All documents are "
                "already indexed[/green]"
            )

            return 0

        console.print(
            f"\n[bold cyan]Indexing "
            f"{len(new_documents)} documents..."
            f"[/bold cyan]"
        )

        indexed_count = 0

        for document_path in new_documents:

            console.print(
                f"Processing: "
                f"[bold]{document_path.name}"
                f"[/bold]"
            )

            if document_path.suffix == ".pdf":

                text = self.pdf_loader.load(
                    document_path
                )

                document_type = "pdf"

            elif document_path.suffix == ".docx":

                text = self.docx_loader.load(
                    document_path
                )

                document_type = "docx"

            elif document_path.suffix == ".md":

                text = (
                    self.markdown_loader.load(
                        document_path
                    )
                )

                document_type = "markdown"

            else:
                continue

            if not text.strip():

                console.print(
                    "[red]Could not extract "
                    "text from document[/red]"
                )

                continue

            chunks = self.rag.index_document(
                text=text,
                metadata={
                    "source": (
                        document_path.name
                    ),
                    "document_type": (
                        document_type
                    ),
                }
            )

            console.print(
                f"[green]{chunks} chunks "
                f"indexed ({document_type})"
                f"[/green]"
            )

            self.registry.mark_indexed(
                document_path
            )

            indexed_count += 1

        self.registry.save()

        console.print(
            f"\n[bold green]"
            f"{indexed_count} documents "
            f"indexed successfully"
            f"[/bold green]"
        )

        return indexed_count

    def show_status(self) -> None:

        table = Table(
            title="RAG System Status",
            show_header=True
        )

        table.add_column(
            "Metric",
            style="cyan"
        )

        table.add_column(
            "Value",
            style="green"
        )

        table.add_row(
            "Indexed documents",
            str(self.registry.count)
        )

        table.add_row(
            "Chunks in ChromaDB",
            str(
                self.rag.collection.count()
            )
        )

        table.add_row(
            "Documents directory",
            str(DOCUMENTS_DIR)
        )

        console.print(table)

        if self.registry.indexed_names:

            console.print(
                "\n[bold]"
                "Indexed documents:"
                "[/bold]"
            )

            for name in (
                self.registry.indexed_names
            ):

                console.print(
                    f"  📄 {name}"
                )

    def start(self) -> None:

        console.print(
            Panel.fit(
                "[bold cyan]"
                "Engineering RAG"
                "[/bold cyan]\n"
                "[dim]"
                "status | reindex | exit"
                "[/dim]",
                border_style="cyan"
            )
        )

        self.index_documents()

        while True:

            try:

                console.print()

                question = console.input(
                    "[bold green]"
                    "You:"
                    "[/bold green] "
                ).strip()

                if not question:
                    continue

                normalized_question = (
                    question.lower()
                )

                if normalized_question in [
                    "exit",
                    "quit",
                ]:

                    console.print(
                        "[dim]Goodbye[/dim]"
                    )

                    break

                if normalized_question == "status":

                    self.show_status()

                    continue

                if normalized_question == "reindex":

                    self.index_documents()

                    continue

                if (
                    self.rag.collection.count()
                    == 0
                ):

                    console.print(
                        "[red]No indexed "
                        "documents found[/red]"
                    )

                    continue

                with console.status(
                    "[dim]"
                    "Searching documents..."
                    "[/dim]"
                ):

                    result = self.rag.answer(
                        question
                    )

                console.print()

                console.print(
                    Panel(
                        result["answer"],
                        title="Assistant",
                        border_style="blue"
                    )
                )

                fragments = result.get(
                    "used_fragments",
                    []
                )

                if fragments:

                    console.print(
                        "\n[dim]"
                        "Sources used:"
                        "[/dim]"
                    )

                    seen = set()

                    for fragment in fragments:

                        source = (
                            fragment["metadata"]
                            .get(
                                "source",
                                "unknown"
                            )
                        )

                        if source not in seen:

                            console.print(
                                f"[dim]"
                                f"- {source}"
                                f"[/dim]"
                            )

                            seen.add(source)

            except KeyboardInterrupt:

                console.print(
                    "\n[dim]Goodbye[/dim]"
                )

                break

            except Exception as error:

                console.print(
                    f"[red]Error: "
                    f"{error}[/red]"
                )