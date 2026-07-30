import re
from pathlib import Path


class FileWriter:

    BASE_DIR = Path(__file__).resolve().parents[2]

    IMPORT_RE = re.compile(r"^\s*(?:from\s+\S+\s+import\s+.+|import\s+.+)\s*$")
    INCLUDE_ROUTER_RE = re.compile(r"^\s*app\.include_router\(.+\)\s*$")

    # generated_code files import each other as "app.xxx", so its parent must be on sys.path
    BOOTSTRAP = (
        'import sys\n'
        'from pathlib import Path\n\n'
        '# generated_code files import each other as "app.xxx", so its parent must be on sys.path\n'
        'sys.path.append(str(Path(__file__).resolve().parent / "generated_code"))\n'
    )

    @staticmethod
    def write_project(project):

        for file in project["files"]:

            file_path = file["path"]

            # main.py is merged so existing code/routers are never lost
            if file_path == "main.py":
                path = FileWriter.BASE_DIR / "main.py"
                code = FileWriter._merge_main_py(path, file["code"])

            # Everything else goes into generated_code/
            else:
                path = (
                    FileWriter.BASE_DIR
                    / "generated_code"
                    / file_path
                )
                code = file["code"]

            path.parent.mkdir(parents=True, exist_ok=True)

            path.write_text(
                code,
                encoding="utf-8"
            )

            print(f"Created: {path}")

    @staticmethod
    def _merge_main_py(path: Path, new_code: str) -> str:
        """Append only new imports/include_router lines from the generated
        main.py into the existing one, instead of overwriting it wholesale."""

        # internal generated files always import via "app.xxx", never "generated_code.app.xxx"
        new_code = new_code.replace("generated_code.app", "app")

        if not path.exists():
            return "\n".join(FileWriter._ensure_bootstrap(new_code.splitlines())) + "\n"

        old_lines = FileWriter._ensure_bootstrap(
            path.read_text(encoding="utf-8").splitlines()
        )
        new_lines = new_code.splitlines()

        old_imports = {ln.strip() for ln in old_lines if FileWriter.IMPORT_RE.match(ln)}
        old_includes = {ln.strip() for ln in old_lines if FileWriter.INCLUDE_ROUTER_RE.match(ln)}

        added_imports = [
            ln for ln in new_lines
            if FileWriter.IMPORT_RE.match(ln) and ln.strip() not in old_imports
        ]
        added_includes = [
            ln for ln in new_lines
            if FileWriter.INCLUDE_ROUTER_RE.match(ln) and ln.strip() not in old_includes
        ]

        if not added_imports and not added_includes:
            return "\n".join(old_lines) + "\n"

        merged = list(old_lines)

        if added_imports:
            last_import_idx = max(
                (i for i, ln in enumerate(merged) if FileWriter.IMPORT_RE.match(ln)),
                default=-1
            )
            for offset, ln in enumerate(added_imports):
                merged.insert(last_import_idx + 1 + offset, ln)

        if added_includes:
            last_include_idx = max(
                (i for i, ln in enumerate(merged) if FileWriter.INCLUDE_ROUTER_RE.match(ln)),
                default=None
            )
            if last_include_idx is not None:
                for offset, ln in enumerate(added_includes):
                    merged.insert(last_include_idx + 1 + offset, ln)
            else:
                merged.extend(added_includes)

        return "\n".join(merged) + "\n"

    @staticmethod
    def _ensure_bootstrap(lines: list) -> list:
        """Prepend the sys.path bootstrap if main.py is missing it."""

        content = "\n".join(lines)
        if "sys.path.append" in content and "generated_code" in content:
            return lines

        return FileWriter.BOOTSTRAP.splitlines() + [""] + lines