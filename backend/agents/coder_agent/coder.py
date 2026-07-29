from .parser import PlannerParser
from .prompt_builder import PromptBuilder
from services.llm_service import LLMService
from .response_parser import ResponseParser
from .file_writer import FileWriter
from .validator import CodeValidator
from .retry_prompt import RetryPromptBuilder
from .logger import AgentLogger
from .validation_report import ValidationReport

from config.settings import settings


class CoderAgent:

    def __init__(self):
        self.llm = LLMService()

    def run(self, planner_json: dict):

        planner = PlannerParser.parse(planner_json)

        generated_results = []

        for task in planner.tasks:

            task_files = [
                file
                for file in planner.files
                if file.task_id == task.id
            ]

            for file in task_files:

                AgentLogger.info(f"Generating {file.path}")

                original_prompt = PromptBuilder.build_backend_prompt(
                    planner,
                    task,
                    file
                )

                prompt = original_prompt

                success = False
                validation_errors = []

                report = ValidationReport(
                    task_id=task.id,
                    file_path=file.path,
                    status="FAILED",
                    attempts=0
                )

                for attempt in range(settings.MAX_RETRIES):

                    AgentLogger.info(
                        f"{file.path} | Attempt {attempt + 1}"
                    )

                    report.attempts = attempt + 1

                    try:

                        llm_response = self.llm.generate(prompt)

                        generated_code = ResponseParser.parse(
                            llm_response
                        )

                    except Exception as e:

                        error = f"LLM Error: {e}"

                        validation_errors.append(error)

                        AgentLogger.error(error)

                        prompt = RetryPromptBuilder.build(
                            original_prompt,
                            error
                        )

                        continue

                    # ------------------------
                    # Python Validation
                    # ------------------------

                    valid, reason = CodeValidator.validate_python(
                        generated_code
                    )

                    if not valid:

                        validation_errors.append(reason)

                        AgentLogger.error(reason)

                        prompt = RetryPromptBuilder.build(
                            original_prompt,
                            reason
                        )

                        continue

                    # ------------------------
                    # Import Validation
                    # ------------------------

                    valid, reason = CodeValidator.validate_imports(
                        generated_code,
                        planner
                    )

                    if not valid:

                        validation_errors.append(reason)

                        AgentLogger.error(reason)

                        prompt = RetryPromptBuilder.build(
                            original_prompt,
                            reason
                        )

                        continue

                    # ------------------------
                    # Passed all validations
                    # ------------------------

                    output_path = f"generated_code/{file.path}"

                    FileWriter.write(
                        output_path,
                        generated_code
                    )

                    AgentLogger.info(
                        f"Successfully generated {output_path}"
                    )

                    report.status = "SUCCESS"
                    report.errors = []

                    generated_results.append(
                        {
                            "report": report,
                            "generated_code": generated_code
                        }
                    )

                    success = True

                    break

                if not success:

                    report.status = "FAILED"
                    report.errors = validation_errors

                    AgentLogger.error(
                        f"Generation failed for {file.path}"
                    )

                    generated_results.append(
                        {
                            "report": report,
                            "generated_code": None
                        }
                    )

        return generated_results