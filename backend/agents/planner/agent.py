from agents.planner.prompt import SYSTEM_PROMPT
from agents.planner.schema import ProjectPlan
from services.llm_service import llm_service
from langchain_core.messages import HumanMessage, SystemMessage


class PlannerAgent:

    def __init__(self):
        self.client = llm_service.get_client()

    def plan(self, requirement: str) -> ProjectPlan:

        planner_llm = self.client.with_structured_output(ProjectPlan)
        response = planner_llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=requirement),
        ])

        return response