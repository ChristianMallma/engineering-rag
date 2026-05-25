import hashlib

from pathlib import Path


class IndexRegistry:

    def __init__(self, registry_path: Path):

        self.path = registry_path

        self.registry: dict[str, str] = {}

        self._load()

    def _calculate_file_hash(
        self,
        file_path: Path
    ) -> str:

        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:

            while chunk := file.read(8192):

                sha256.update(chunk)

        return sha256.hexdigest()

    def _load(self) -> None:

        if not self.path.exists():
            return

        with open(
            self.path,
            "r",
            encoding="utf-8"
        ) as file:

            for line in file.read().splitlines():

                if not line.strip():
                    continue

                parts = line.rsplit(":", 1)

                if len(parts) != 2:
                    continue

                file_name, file_hash = parts

                self.registry[file_name] = file_hash

    def save(self) -> None:

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.path,
            "w",
            encoding="utf-8"
        ) as file:

            for file_name, file_hash in self.registry.items():

                file.write(
                    f"{file_name}:{file_hash}\n"
                )

    def is_indexed(
        self,
        file_path: Path
    ) -> bool:

        existing_hash = self.registry.get(
            file_path.name
        )

        if not existing_hash:
            return False

        current_hash = self._calculate_file_hash(
            file_path
        )

        return existing_hash == current_hash

    def mark_indexed(
        self,
        file_path: Path
    ) -> None:

        self.registry[file_path.name] = (
            self._calculate_file_hash(file_path)
        )

    @property
    def indexed_names(self) -> list[str]:

        return sorted(
            self.registry.keys()
        )

    @property
    def count(self) -> int:

        return len(self.registry)