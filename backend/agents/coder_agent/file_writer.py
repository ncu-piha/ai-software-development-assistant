from pathlib import Path


class FileWriter:

    @staticmethod
    def write(file_path: str, code: str):
        """
        Creates directories (if needed) and writes code to a file.
        """

        path = Path(file_path)

        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write code
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        print(f"created file: {path}")