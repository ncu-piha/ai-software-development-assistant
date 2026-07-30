from pydantic import BaseModel, Field
from typing import List


class TechStack(BaseModel):
    frontend: str
    backend: str
    database: str


class Task(BaseModel):
    id: str
    title: str


class DocumentationRequest(BaseModel):

    name: str = Field(
        ...,
        description="Project name"
    )

    description: str = Field(
        ...,
        description="Project description"
    )

    tech_stack: TechStack

    features: List[str]

    tasks: List[Task]