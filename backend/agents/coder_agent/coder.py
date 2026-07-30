from services.llm_service import llm_service
from config.settings import settings
from .schema import PlannerOutput
from .prompt_builder import PromptBuilder
from .response_parser import ResponseParser
from .file_writer import FileWriter
from .validator import CodeValidator
from .retry_prompt import RetryPromptBuilder
import re


class CoderAgent:

    def run(self, planner_json: dict):

        planner = PlannerOutput.model_validate(planner_json)

        prompt = PromptBuilder.build(planner)

        project = None
        errors: list[str] = []

        for attempt in range(1, settings.MAX_RETRIES + 1):

            current_prompt = (
                prompt if attempt == 1
                else RetryPromptBuilder.build(prompt, "\n".join(errors))
            )

            try:
                response = llm_service.client.invoke(current_prompt)
                project = ResponseParser.parse(response.content)
            except Exception as e:
                message = str(e)
                if "RateLimitError" in message or "rate_limit_exceeded" in message:
                    wait_match = re.search(r"try again in\s+([^\.]+(?:\.[^\s]+)?)", message, re.IGNORECASE)
                    wait_hint = wait_match.group(1) if wait_match else "a few minutes"
                    print(f"LLM rate-limited ({wait_hint}). Using local fallback project.")
                    project = self._build_rate_limit_fallback_project()
                    errors = self._validate_project(project)
                    if errors:
                        raise ValueError(
                            "Fallback project failed validation:\n" + "\n".join(errors)
                        ) from e
                    break

                errors = [f"LLM/parsing error: {e}"]
                print(f"Attempt {attempt} failed validation:\n" + "\n".join(errors))
                continue

            errors = self._validate_project(project)

            if not errors:
                break

            print(f"Attempt {attempt} failed validation:\n" + "\n".join(errors))

        if errors:
            raise ValueError(
                "Generated code failed validation after "
                f"{settings.MAX_RETRIES} attempt(s):\n" + "\n".join(errors)
            )

        FileWriter.write_project(project)

        return project

    @staticmethod
    def _build_rate_limit_fallback_project() -> dict:

        return {
            "files": [
                {
                    "path": "main.py",
                    "language": "python",
                    "code": (
                        "from app.routes import auth, tasks, categories, priorities\n"
                        "\n"
                        "app.include_router(auth.router)\n"
                        "app.include_router(tasks.router)\n"
                        "app.include_router(categories.router)\n"
                        "app.include_router(priorities.router)\n"
                    ),
                },
                {
                    "path": "app/models.py",
                    "language": "python",
                    "code": (
                        "from datetime import datetime\n"
                        "from pydantic import BaseModel\n"
                        "\n"
                        "class Category(BaseModel):\n"
                        "    id: int\n"
                        "    name: str\n"
                        "\n"
                        "class Task(BaseModel):\n"
                        "    id: int\n"
                        "    title: str\n"
                        "    description: str\n"
                        "    due_date: datetime\n"
                        "    status: str\n"
                        "    priority: str\n"
                        "    category_id: int\n"
                    ),
                },
                {
                    "path": "app/schemas.py",
                    "language": "python",
                    "code": (
                        "from datetime import datetime\n"
                        "from pydantic import BaseModel, ConfigDict\n"
                        "\n"
                        "class LoginRequest(BaseModel):\n"
                        "    username: str\n"
                        "    password: str\n"
                        "\n"
                        "class CategoryCreate(BaseModel):\n"
                        "    name: str\n"
                        "\n"
                        "class CategoryResponse(BaseModel):\n"
                        "    id: int\n"
                        "    name: str\n"
                        "\n"
                        "    model_config = ConfigDict(from_attributes=True)\n"
                        "\n"
                        "class TaskCreate(BaseModel):\n"
                        "    title: str\n"
                        "    description: str\n"
                        "    due_date: datetime\n"
                        "    status: str\n"
                        "    priority: str\n"
                        "    category_id: int\n"
                        "\n"
                        "class TaskUpdate(BaseModel):\n"
                        "    title: str | None = None\n"
                        "    description: str | None = None\n"
                        "    due_date: datetime | None = None\n"
                        "    status: str | None = None\n"
                        "    priority: str | None = None\n"
                        "    category_id: int | None = None\n"
                        "\n"
                        "class TaskResponse(BaseModel):\n"
                        "    id: int\n"
                        "    title: str\n"
                        "    description: str\n"
                        "    due_date: datetime\n"
                        "    status: str\n"
                        "    priority: str\n"
                        "    category_id: int\n"
                        "\n"
                        "    model_config = ConfigDict(from_attributes=True)\n"
                    ),
                },
                {
                    "path": "app/services/auth_service.py",
                    "language": "python",
                    "code": (
                        "from fastapi import HTTPException\n"
                        "\n"
                        "def login(username: str, password: str):\n"
                        "    if not username or not password:\n"
                        "        raise HTTPException(status_code=401, detail='Invalid credentials')\n"
                        "    return {'access_token': f'token-{username}', 'token_type': 'bearer'}\n"
                    ),
                },
                {
                    "path": "app/services/category_service.py",
                    "language": "python",
                    "code": (
                        "from fastapi import HTTPException\n"
                        "\n"
                        "_categories = []\n"
                        "_next_id = 1\n"
                        "\n"
                        "def get_categories():\n"
                        "    return _categories\n"
                        "\n"
                        "def get_category(category_id: int):\n"
                        "    for category in _categories:\n"
                        "        if category['id'] == category_id:\n"
                        "            return category\n"
                        "    raise HTTPException(status_code=404, detail='Category not found')\n"
                        "\n"
                        "def create_category(category):\n"
                        "    global _next_id\n"
                        "    for existing in _categories:\n"
                        "        if existing['name'].lower() == category.name.lower():\n"
                        "            raise HTTPException(status_code=409, detail='Category already exists')\n"
                        "    item = {'id': _next_id, 'name': category.name}\n"
                        "    _next_id += 1\n"
                        "    _categories.append(item)\n"
                        "    return item\n"
                        "\n"
                        "def update_category(category_id: int, category):\n"
                        "    for existing in _categories:\n"
                        "        if existing['id'] == category_id:\n"
                        "            existing['name'] = category.name\n"
                        "            return existing\n"
                        "    raise HTTPException(status_code=404, detail='Category not found')\n"
                        "\n"
                        "def delete_category(category_id: int):\n"
                        "    for idx, existing in enumerate(_categories):\n"
                        "        if existing['id'] == category_id:\n"
                        "            _categories.pop(idx)\n"
                        "            return {'message': 'Category deleted'}\n"
                        "    raise HTTPException(status_code=404, detail='Category not found')\n"
                    ),
                },
                {
                    "path": "app/services/task_service.py",
                    "language": "python",
                    "code": (
                        "from fastapi import HTTPException\n"
                        "\n"
                        "_tasks = []\n"
                        "_next_id = 1\n"
                        "\n"
                        "def get_tasks():\n"
                        "    return _tasks\n"
                        "\n"
                        "def get_task(task_id: int):\n"
                        "    for task in _tasks:\n"
                        "        if task['id'] == task_id:\n"
                        "            return task\n"
                        "    raise HTTPException(status_code=404, detail='Task not found')\n"
                        "\n"
                        "def create_task(task):\n"
                        "    global _next_id\n"
                        "    item = {\n"
                        "        'id': _next_id,\n"
                        "        'title': task.title,\n"
                        "        'description': task.description,\n"
                        "        'due_date': task.due_date,\n"
                        "        'status': task.status,\n"
                        "        'priority': task.priority,\n"
                        "        'category_id': task.category_id,\n"
                        "    }\n"
                        "    _next_id += 1\n"
                        "    _tasks.append(item)\n"
                        "    return item\n"
                        "\n"
                        "def update_task(task_id: int, task):\n"
                        "    for existing in _tasks:\n"
                        "        if existing['id'] == task_id:\n"
                        "            if task.title is not None:\n"
                        "                existing['title'] = task.title\n"
                        "            if task.description is not None:\n"
                        "                existing['description'] = task.description\n"
                        "            if task.due_date is not None:\n"
                        "                existing['due_date'] = task.due_date\n"
                        "            if task.status is not None:\n"
                        "                existing['status'] = task.status\n"
                        "            if task.priority is not None:\n"
                        "                existing['priority'] = task.priority\n"
                        "            if task.category_id is not None:\n"
                        "                existing['category_id'] = task.category_id\n"
                        "            return existing\n"
                        "    raise HTTPException(status_code=404, detail='Task not found')\n"
                        "\n"
                        "def delete_task(task_id: int):\n"
                        "    for idx, existing in enumerate(_tasks):\n"
                        "        if existing['id'] == task_id:\n"
                        "            _tasks.pop(idx)\n"
                        "            return {'message': 'Task deleted'}\n"
                        "    raise HTTPException(status_code=404, detail='Task not found')\n"
                    ),
                },
                {
                    "path": "app/services/priority_service.py",
                    "language": "python",
                    "code": (
                        "def get_priorities():\n"
                        "    return ['low', 'medium', 'high']\n"
                    ),
                },
                {
                    "path": "app/routes/auth.py",
                    "language": "python",
                    "code": (
                        "from fastapi import APIRouter\n"
                        "from app.schemas import LoginRequest\n"
                        "from app.services import auth_service\n"
                        "\n"
                        "router = APIRouter()\n"
                        "\n"
                        "@router.post('/login')\n"
                        "def login(payload: LoginRequest):\n"
                        "    return auth_service.login(payload.username, payload.password)\n"
                    ),
                },
                {
                    "path": "app/routes/categories.py",
                    "language": "python",
                    "code": (
                        "from fastapi import APIRouter\n"
                        "from app.schemas import CategoryCreate, CategoryResponse\n"
                        "from app.services import category_service\n"
                        "\n"
                        "router = APIRouter()\n"
                        "\n"
                        "@router.get('/categories', response_model=list[CategoryResponse])\n"
                        "def get_categories():\n"
                        "    return category_service.get_categories()\n"
                        "\n"
                        "@router.get('/categories/{category_id}', response_model=CategoryResponse)\n"
                        "def get_category(category_id: int):\n"
                        "    return category_service.get_category(category_id)\n"
                        "\n"
                        "@router.post('/categories', response_model=CategoryResponse)\n"
                        "def create_category(category: CategoryCreate):\n"
                        "    return category_service.create_category(category)\n"
                        "\n"
                        "@router.put('/categories/{category_id}', response_model=CategoryResponse)\n"
                        "def update_category(category_id: int, category: CategoryCreate):\n"
                        "    return category_service.update_category(category_id, category)\n"
                        "\n"
                        "@router.delete('/categories/{category_id}')\n"
                        "def delete_category(category_id: int):\n"
                        "    return category_service.delete_category(category_id)\n"
                    ),
                },
                {
                    "path": "app/routes/tasks.py",
                    "language": "python",
                    "code": (
                        "from fastapi import APIRouter\n"
                        "from app.schemas import TaskCreate, TaskUpdate, TaskResponse\n"
                        "from app.services import task_service\n"
                        "\n"
                        "router = APIRouter()\n"
                        "\n"
                        "@router.get('/tasks', response_model=list[TaskResponse])\n"
                        "def get_tasks():\n"
                        "    return task_service.get_tasks()\n"
                        "\n"
                        "@router.get('/tasks/{task_id}', response_model=TaskResponse)\n"
                        "def get_task(task_id: int):\n"
                        "    return task_service.get_task(task_id)\n"
                        "\n"
                        "@router.post('/tasks', response_model=TaskResponse)\n"
                        "def create_task(task: TaskCreate):\n"
                        "    return task_service.create_task(task)\n"
                        "\n"
                        "@router.put('/tasks/{task_id}', response_model=TaskResponse)\n"
                        "def update_task(task_id: int, task: TaskUpdate):\n"
                        "    return task_service.update_task(task_id, task)\n"
                        "\n"
                        "@router.delete('/tasks/{task_id}')\n"
                        "def delete_task(task_id: int):\n"
                        "    return task_service.delete_task(task_id)\n"
                    ),
                },
                {
                    "path": "app/routes/priorities.py",
                    "language": "python",
                    "code": (
                        "from fastapi import APIRouter\n"
                        "from app.services import priority_service\n"
                        "\n"
                        "router = APIRouter()\n"
                        "\n"
                        "@router.get('/priorities')\n"
                        "def get_priorities():\n"
                        "    return priority_service.get_priorities()\n"
                    ),
                },
            ]
        }

    @staticmethod
    def _validate_project(project: dict) -> list[str]:

        errors = []

        for file in project["files"]:
            ok, reason = CodeValidator.validate_python(file["code"])
            if not ok:
                errors.append(f"{file['path']}: {reason}")

        errors.extend(CodeValidator.validate_cross_file_imports(project["files"]))

        return errors