from pydantic import BaseModel, Field


class SkillAnalysisRequest(BaseModel):
    resume_text: str = Field(min_length=1, max_length=200_000)
    job_description: str = Field(min_length=1, max_length=100_000)


class FullAnalysisRequest(BaseModel):
    resume_text: str = Field(min_length=20, max_length=200_000)
    job_description: str = Field(default="", max_length=100_000)
    target_role: str = Field(min_length=1, max_length=120)
    filename: str = Field(default="", max_length=255)


class SkillExtractionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=200_000)


class RecommendationRequest(BaseModel):
    target_role: str = Field(min_length=1, max_length=120)
    existing_skills: list[str] = Field(default_factory=list, max_length=100)
    missing_skills: list[str] = Field(min_length=1, max_length=100)
