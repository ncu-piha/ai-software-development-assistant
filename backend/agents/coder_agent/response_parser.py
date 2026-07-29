import re


class ResponseParser:

    @staticmethod
    def parse(response: str) -> str:
        """
        Removes Markdown code fences from any language.
        """

        # Remove opening code fence like ```python, ```json, ```ts
        response = re.sub(r"```[a-zA-Z0-9]*", "", response)

        # Remove closing code fence
        response = response.replace("```", "")

        return response.strip()