from pydantic import BaseModel
from typing import List

class Project(BaseModel):
    name: str
    description: str

class TechStack(BaseModel):
    frontend: str
    backend: str
    database: str

class Task(BaseModel):
    id: str
    title: str

class Feature(BaseModel):
    title: str

class PlannerOutput(BaseModel):
    project: Project
    tech_stack: TechStack
    features: List[str]
    tasks: List[Task]
