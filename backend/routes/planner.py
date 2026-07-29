from fastapi import APIRouter, HTTPException
from schemas.planner_request_body import PlannerRequest
from agents.planner.schema import ProjectPlan
from services.planner_service import planner_service


router = APIRouter(prefix="/planner", tags=["planner"])

@router.post("/plan", response_model=ProjectPlan)
def create_plan(request: PlannerRequest):
	try:
		return planner_service.create_plan(request.requirement)
	except ValueError as error:
		raise HTTPException(status_code=400, detail=str(error))
	except Exception as error:
		raise HTTPException(status_code=500, detail=f"Failed to generate plan: {error}")
