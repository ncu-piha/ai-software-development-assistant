class RetryPromptBuilder:

    @staticmethod
    def build(original_prompt: str, error: str) -> str:

        return f"""
The previously generated code failed validation.

Validation Error:
{error}

Please regenerate the code.

Requirements:
- Fix only the reported issue.
- Keep the original functionality.
- Do NOT generate markdown.
- Do NOT generate explanations.
- Return ONLY the complete source code.

Original Prompt:

{original_prompt}
"""