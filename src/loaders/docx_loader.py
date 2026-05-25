from pathlib import Path

from docx import Document


class DocxLoader:

    @staticmethod
    def load(docx_path: Path) -> str:

        try:

            document = Document(str(docx_path))

            paragraphs = []

            for paragraph in document.paragraphs:

                text = paragraph.text.strip()

                if text:
                    paragraphs.append(text)

            return "\n\n".join(paragraphs)

        except Exception as e:

            print(f"Error leyendo {docx_path.name}: {e}")

            return ""

    @staticmethod
    def get_files(folder: Path) -> list[Path]:

        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)

        return list(folder.rglob("*.docx"))