from pathlib import Path

from agents.documentation_agent.agent import DocumentationAgent


class DocumentationService:

    def __init__(self):
        self.agent = DocumentationAgent()

    def generate(self, request):

        docs = self.agent.generate(request)

        output_dir = Path("generated_code")
        output_dir.mkdir(exist_ok=True)

        (output_dir / "README.md").write_text(
            docs.readme,
            encoding="utf-8"
        )

        (output_dir / "PROJECT_REPORT.md").write_text(
            docs.project_report,
            encoding="utf-8"
        )

        return {
            "message": "Documentation generated successfully.",
            "files": [
                "generated_code/README.md",
                "generated_code/PROJECT_REPORT.md"
            ],
            
        }


documentation_service = DocumentationService()