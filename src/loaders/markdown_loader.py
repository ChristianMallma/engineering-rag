from pathlib import Path


class MarkdownLoader:

    @staticmethod
    def load(
        file_path: Path
    ) -> str:

        try:

            return file_path.read_text(
                encoding="utf-8"
            )

        except Exception as error:

            print(
                f"Error reading "
                f"{file_path.name}: {error}"
            )

            return ""

    @staticmethod
    def get_files(
        directory: Path
    ) -> list[Path]:

        if not directory.exists():

            directory.mkdir(
                parents=True,
                exist_ok=True
            )

        return list(
            directory.rglob("*.md")
        )