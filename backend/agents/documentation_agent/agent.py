import re
import json

from langchain_core.prompts import PromptTemplate

from .prompt import DOCUMENTATION_PROMPT
from .schema import DocumentationOutput
from services.llm_service import llm_service


class DocumentationAgent:

    @staticmethod
    def _extract_tag(content: str, tag_name: str) -> str | None:
        pattern = rf"<{tag_name}>\s*(.*?)\s*</{tag_name}>"
        match = re.search(pattern, content, flags=re.DOTALL | re.IGNORECASE)

        if match is None:
            return None

        return match.group(1).strip()

    @staticmethod
    def _parse_output(content: str) -> DocumentationOutput:
        readme = DocumentationAgent._extract_tag(content, "readme")
        project_report = DocumentationAgent._extract_tag(content, "project_report")

        if readme is not None and project_report is not None:
            return DocumentationOutput(
                readme=readme,
                project_report=project_report
            )

        # Backward compatibility: if model returns JSON, parse it as before.
        cleaned = re.sub(r"```json|```", "", content).strip()

        try:
            payload = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Model output was not parseable. "
                "Expected <readme>/<project_report> tags or valid JSON."
            ) from exc

        return DocumentationOutput.model_validate(payload)

    def generate(self, request):

        template = PromptTemplate.from_template(
            DOCUMENTATION_PROMPT
        )

        prompt = template.invoke(
            {
                "project_name": request.name,
                "project_description": request.description,
                "backend": request.tech_stack.backend,
                "frontend": request.tech_stack.frontend,
                "database": request.tech_stack.database,
                "features": "\n".join(request.features),
                "tasks": "\n".join(
                    f"{task.id}: {task.title}"
                    for task in request.tasks
                ),
            }
        )

        response = llm_service.generate(
            prompt.to_string()
        )

        return self._parse_output(response)