from agents.planner.agent import PlannerAgent
from agents.planner.schema import ProjectPlan


class PlannerService:

	def __init__(self):
		self.planner_agent = PlannerAgent()

	def create_plan(self, requirement: str) -> ProjectPlan:
		normalized_requirement = requirement.strip()

		if not normalized_requirement:
			raise ValueError("Requirement cannot be empty")

		return self.planner_agent.plan(normalized_requirement)


planner_service = PlannerService()
