from pathlib import Path

from .schema import PlannerOutput


class PromptBuilder:

    TEMPLATE_PATH = (
        Path(__file__).resolve().parents[2]
        / "prompts"
        / "coder_prompt.txt"
    )

    @staticmethod
    def build(planner: PlannerOutput) -> str:

        prompt = PromptBuilder.TEMPLATE_PATH.read_text(encoding="utf-8")

        prompt = prompt.replace("{project_name}", planner.project.name)
        prompt = prompt.replace("{project_description}", planner.project.description)
        prompt = prompt.replace("{backend}", planner.tech_stack.backend)
        prompt = prompt.replace("{frontend}", planner.tech_stack.frontend)
        prompt = prompt.replace("{database}", planner.tech_stack.database)
        prompt = prompt.replace("{features}", "\n".join(planner.features))
        prompt = prompt.replace(
            "{tasks}",
            "\n".join(f"- {task.title}" for task in planner.tasks),
        )

        return prompt