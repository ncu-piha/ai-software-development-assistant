import ast
import code
import re


class CodeValidator:

    @staticmethod
    def validate_python(code: str):
        """
        Returns:
            (True, "")
            (False, reason)
        """

        # Empty response
        if not code.strip():
            return False, "LLM returned empty response."

        # Markdown
        if "```" in code:
            return False, "LLM returned markdown."

        # Syntax check
        try:
            ast.parse(code)
        except SyntaxError as e:
            return False, f"Syntax Error: {e}"

        return True, ""


    @staticmethod
    def validate_imports(code: str, planner):
        """
        Validate imports against planner file list.
        """

        tree = ast.parse(code)

        # Files available in planner
        available_modules = {
            f.path.replace("/", ".").replace(".py", "")
            for f in planner.files
        }

        errors = []

        for node in ast.walk(tree):

            if isinstance(node, ast.ImportFrom):

                module = node.module

                if module and module.startswith("app."):

                    if module not in available_modules:
                        errors.append(module)

        if errors:

            return (
                False,
                f"Unknown project imports: {', '.join(errors)}"
            )

        return True, ""

    @staticmethod
    def validate_response(code):

        if "```" in code:
            return False, "Markdown detected."

        if "Here is the code" in code:
            return False, "Explanation detected."

        return True, ""

    @staticmethod
    def validate_target_file(expected_path, generated_code):

    # Placeholder for future enhancement
        return True, ""

    @staticmethod
    def validate_cross_file_imports(files):
        """
        Optional cross-file validation hook used by coder.
        This baseline implementation is permissive.
        """

        return []