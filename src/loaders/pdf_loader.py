from pathlib import Path

from pypdf import PdfReader


class PDFLoader:

    @staticmethod
    def load(pdf_path: Path) -> str:

        try:
            reader = PdfReader(str(pdf_path))

            pages_text = []

            for page_number, page in enumerate(reader.pages, 1):

                page_text = page.extract_text()

                if page_text and page_text.strip():

                    pages_text.append(
                        f"[Página {page_number}]\n{page_text}"
                    )

            return "\n\n".join(pages_text)

        except Exception as e:
            print(f"Error leyendo {pdf_path.name}: {e}")
            return ""

    @staticmethod
    def get_files(folder: Path) -> list[Path]:

        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)

        return list(folder.rglob("*.pdf"))