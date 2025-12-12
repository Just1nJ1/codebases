from dataclasses import dataclass, asdict, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid

class Status(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

@dataclass
class Task:
    name: str
    description: str = ""
    deadline: Optional[datetime] = None
    priority: Priority = Priority.MEDIUM
    status: Status = Status.TODO
    task_id: Optional[str] = field(default_factory=lambda: str(uuid.uuid4()), init=False)
    created_at: datetime = field(default_factory=datetime.now, init=False)

    def to_dict(self) -> dict:
        data = asdict(self)
        data['priority'] = self.priority.value
        data['status'] = self.status.value
        if self.deadline:
            data['deadline'] = self.deadline.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['task_id'] = self.task_id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        priority = Priority(data['priority'])
        status = Status(data['status'])
        deadline = datetime.fromisoformat(data['deadline']) if data.get('deadline') else None
        created_at = datetime.fromisoformat(data['created_at'])
        task_id = data.get('task_id', str(uuid.uuid4()))
        task = cls(
            name=data['name'],
            description=data.get('description', ''),
            deadline=deadline,
            priority=priority,
            status=status
        )
        task.task_id = task_id
        task.created_at = created_at
        return task

