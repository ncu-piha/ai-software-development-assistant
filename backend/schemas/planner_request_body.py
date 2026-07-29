from pydantic import BaseModel, Field


class PlannerRequest(BaseModel):
    requirement: str = Field(
        min_length=1,
        description="Software requirement to transform into a project plan"
    )
