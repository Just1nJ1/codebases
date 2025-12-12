from dataclasses import dataclass, asdict, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid

class Frequency(Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

@dataclass
class Habit:
    name: str
    frequency: Frequency = Frequency.DAILY
    streak: int = 0
    last_completed: Optional[datetime] = None
    habit_id: Optional[str] = field(default_factory=lambda: str(uuid.uuid4()), init=False)
    created_at: datetime = field(default_factory=datetime.now, init=False)

    def to_dict(self) -> dict:
        data = asdict(self)
        data['frequency'] = self.frequency.value
        if self.last_completed:
            data['last_completed'] = self.last_completed.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['habit_id'] = self.habit_id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Habit':
        frequency = Frequency(data['frequency'])
        last_completed = datetime.fromisoformat(data['last_completed']) if data.get('last_completed') else None
        created_at = datetime.fromisoformat(data['created_at'])
        habit_id = data.get('habit_id', str(uuid.uuid4()))
        habit = cls(
            name=data['name'],
            frequency=frequency,
            streak=data.get('streak', 0),
            last_completed=last_completed
        )
        habit.habit_id = habit_id
        habit.created_at = created_at
        return habit

