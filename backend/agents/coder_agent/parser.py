from .schema import PlannerOutput


class PlannerParser:

    @staticmethod
    def parse(data: dict) -> PlannerOutput:
        return PlannerOutput.model_validate(data)