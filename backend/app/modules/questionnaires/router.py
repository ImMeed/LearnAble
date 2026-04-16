from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.i18n import get_request_locale
from app.core.roles import UserRole, require_roles
from app.core.security import CurrentUser
from app.db.session import get_db_session
from app.modules.questionnaires.schemas import (
    PsychologistInboxResponse,
    QuestionnaireCreateRequest,
    QuestionnaireDetailResponse,
    QuestionnaireItem,
    TeacherQuestionnaireListResponse,
)
from app.modules.questionnaires.service import (
    create_or_submit_questionnaire,
    get_questionnaire_detail,
    list_psychologist_inbox,
    list_teacher_questionnaires,
)

router = APIRouter(prefix="/api/questionnaires", tags=["questionnaires"])


@router.post("/", response_model=QuestionnaireItem)
def create_or_submit(
    payload: QuestionnaireCreateRequest,
    request: Request,
    current_user: CurrentUser = Depends(require_roles(UserRole.ROLE_TUTOR)),
    session: Session = Depends(get_db_session),
) -> QuestionnaireItem:
    return create_or_submit_questionnaire(session, payload, current_user, get_request_locale(request))


@router.get("/", response_model=TeacherQuestionnaireListResponse)
def list_teacher(
    current_user: CurrentUser = Depends(require_roles(UserRole.ROLE_TUTOR)),
    session: Session = Depends(get_db_session),
) -> TeacherQuestionnaireListResponse:
    return list_teacher_questionnaires(session, current_user)


@router.get("/inbox", response_model=PsychologistInboxResponse)
def inbox(
    current_user: CurrentUser = Depends(require_roles(UserRole.ROLE_PSYCHOLOGIST)),
    session: Session = Depends(get_db_session),
) -> PsychologistInboxResponse:
    return list_psychologist_inbox(session, current_user)


@router.get("/{questionnaire_id}", response_model=QuestionnaireDetailResponse)
def detail(
    questionnaire_id: UUID,
    request: Request,
    current_user: CurrentUser = Depends(require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_PSYCHOLOGIST)),
    session: Session = Depends(get_db_session),
) -> QuestionnaireDetailResponse:
    return get_questionnaire_detail(session, questionnaire_id, current_user, get_request_locale(request))
