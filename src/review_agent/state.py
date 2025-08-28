from dataclasses import dataclass, field
from pydantic import BaseModel, Field as PydanticField
from typing import Dict, Any


@dataclass
class ReviewerState:
    # These fields will be populated all at once by the single node.
    mission_log: Dict[str, Any] = None
    kpi_analysis: Dict[str, Any] = field(default_factory=dict)
    review_summary: Dict[str, Any] = None


class ReviewerStateInput(BaseModel):
    trigger: bool = PydanticField(
        default=True, description="Trigger the review process."
    )


class ReviewerStateOutput(BaseModel):
    # We can show all the final data in the output for a comprehensive view
    mission_log: Dict[str, Any] = PydanticField(default=None)
    kpi_analysis: Dict[str, Any] = PydanticField(default=None)
    review_summary: Dict[str, Any] = PydanticField(
        default=None, description="The final JSON analysis and next-step plan."
    )
