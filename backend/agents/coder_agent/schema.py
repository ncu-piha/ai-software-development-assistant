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

class FileInfo(BaseModel):
    task_id: str
    path: str
    description: str
    language: str

class PlannerOutput(BaseModel):
    project: Project
    tech_stack: TechStack
    features: List[str]
    tasks: List[Task]
    files: List[FileInfo]

