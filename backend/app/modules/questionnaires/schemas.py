from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class QuestionnaireLikertSection(BaseModel):
    q1: int | None = Field(default=None, ge=1, le=5)
    q2: int | None = Field(default=None, ge=1, le=5)
    q3: int | None = Field(default=None, ge=1, le=5)
    q4: int | None = Field(default=None, ge=1, le=5)


class QuestionnaireOpenObservations(BaseModel):
    notable_progress_or_regressions_this_period: str | None = Field(default=None, max_length=2000)
    recommended_accommodations_or_interventions: str | None = Field(default=None, max_length=2000)


class QuestionnaireResponses(BaseModel):
    section1_attention_focus: QuestionnaireLikertSection = Field(default_factory=QuestionnaireLikertSection)
    section2_reading_language: QuestionnaireLikertSection = Field(default_factory=QuestionnaireLikertSection)
    section3_emotional_social: QuestionnaireLikertSection = Field(default_factory=QuestionnaireLikertSection)
    section4_open_observations: QuestionnaireOpenObservations = Field(default_factory=QuestionnaireOpenObservations)


class QuestionnaireCreateRequest(BaseModel):
    questionnaire_id: UUID | None = None
    student_id: UUID
    period_start: date
    period_end: date
    responses: QuestionnaireResponses
    status: str = Field(pattern="^(draft|submitted)$")


class QuestionnaireItem(BaseModel):
    id: UUID
    teacher_id: UUID
    student_id: UUID
    psychologist_id: UUID | None
    period_start: date
    period_end: date
    responses: dict[str, Any]
    status: str
    submitted_at: datetime | None
    created_at: datetime


class TeacherStudentQuestionnaireStatus(BaseModel):
    student_id: UUID
    student_label: str
    status: str
    latest_questionnaire_id: UUID | None
    period_start: date | None = None
    period_end: date | None = None
    submitted_at: datetime | None = None


class TeacherQuestionnaireListResponse(BaseModel):
    items: list[QuestionnaireItem]
    students: list[TeacherStudentQuestionnaireStatus]


class PsychologistInboxItem(BaseModel):
    id: UUID
    student_id: UUID
    student_label: str
    teacher_id: UUID
    teacher_label: str
    period_start: date
    period_end: date
    submitted_at: datetime
    created_at: datetime
    has_concern: bool


class PsychologistInboxResponse(BaseModel):
    items: list[PsychologistInboxItem]


class QuestionnaireDetailResponse(BaseModel):
    questionnaire: QuestionnaireItem
    student_label: str
    teacher_label: str
