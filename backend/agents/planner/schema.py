from pydantic import BaseModel, Field


class Project(BaseModel):
    name: str = Field(
        description="Name of the software project"
    )

    description: str = Field(
        description="Short description of the project"
    )


class TechStack(BaseModel):
    frontend: str = Field(
        description="Frontend technology"
    )

    backend: str = Field(
        description="Backend technology"
    )

    database: str = Field(
        description="Database technology"
    )

    authentication: str = Field(
        description="Authentication mechanism"
    )


class DatabaseTable(BaseModel):
    name: str = Field(
        description="Database table name"
    )

    description: str = Field(
        description="Purpose of the table"
    )


class Database(BaseModel):
    tables: list[DatabaseTable]


class ApiEndpoint(BaseModel):
    method: str = Field(
        description="HTTP Method"
    )

    path: str = Field(
        description="API Endpoint"
    )

    description: str = Field(
        description="Purpose of API"
    )


class Task(BaseModel):
    id: str = Field(
        description="Unique Task ID"
    )

    title: str = Field(
        description="Task title"
    )

    description: str = Field(
        description="Detailed implementation instructions"
    )

    file_path: str = Field(
        description="Relative path where this task should be implemented"
    )


class ProjectPlan(BaseModel):

    project: Project

    tech_stack: TechStack

    features: list[str]

    database: Database

    apis: list[ApiEndpoint]

    tasks: list[Task]