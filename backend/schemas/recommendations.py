from typing import Literal

from pydantic import BaseModel, Field


class SkillRecommendation(BaseModel):
    skill: str
    priority: Literal["High", "Medium", "Low"]
    reason: str
    beginner_action: str
    project_ideas: list[str]
    learning_resources: list[str]


class RoadmapDay(BaseModel):
    day: int = Field(ge=1, le=30)
    topic: str
    tasks: list[str]
    expected_outcome: str


class RecommendationResponse(BaseModel):
    target_role: str
    summary: str
    skill_recommendations: list[SkillRecommendation]
    roadmap: list[RoadmapDay]
