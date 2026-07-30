from dataclasses import dataclass, field


@dataclass
class ValidationReport:

    task_id: str

    file_path: str

    status: str

    attempts: int

    errors: list[str] = field(default_factory=list)