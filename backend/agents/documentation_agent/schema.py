from pydantic import BaseModel


class DocumentationOutput(BaseModel):
    readme: str
    project_report: str