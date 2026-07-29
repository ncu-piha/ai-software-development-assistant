from pathlib import Path

from langchain_core.prompts import PromptTemplate

from .schema import PlannerOutput, Task, FileInfo


class PromptBuilder:

    TEMPLATE_PATH = (
        Path(__file__).resolve().parents[2]
        / "prompts"
        / "coder_prompt.txt"
    )

    @staticmethod
    def build_backend_prompt(
        planner: PlannerOutput,
        task: Task,
        file: FileInfo,
    ) -> str:

        # Read template
        template_text = PromptBuilder.TEMPLATE_PATH.read_text(
            encoding="utf-8"
        )

        prompt_template = PromptTemplate.from_template(template_text)

        # Convert features list into bullet points
        features = "\n".join(
            f"- {feature}"
            for feature in planner.features
        )

        # Convert project files into bullet points
        project_files = "\n".join(
            f"- {f.path} : {f.description}"
            for f in planner.files
        )

        # Fill template dynamically
        prompt = prompt_template.invoke(
            {
                "project_name": planner.project.name,
                "project_description": planner.project.description,
                "backend": planner.tech_stack.backend,
                "frontend": planner.tech_stack.frontend,
                "database": planner.tech_stack.database,
                "features": features,
                "task_id": task.id,
                "task_title": task.title,
                "file_path": file.path,
                "file_description": file.description,
                "language": file.language,
                "project_files": project_files,
            }
        )

        return prompt.to_string()