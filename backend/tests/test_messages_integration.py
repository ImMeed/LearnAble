from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.roles import UserRole
from app.core.security import create_access_token
from app.db.base import Base
from app.db.models.classroom import Classroom, ClassroomEnrollment
from app.db.models.links import StudentParentLink
from app.db.models.users import User
from app.db.session import get_db_session
from app.main import app

TEST_DATABASE_URL = "postgresql+psycopg://learnable:learnable@localhost:5433/learnable"

engine = create_engine(TEST_DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)


def _make_client(session: Session) -> TestClient:
    def override_get_db_session():
        yield session

    app.dependency_overrides[get_db_session] = override_get_db_session
    return TestClient(app)


def _seed_users_and_classroom(session: Session):
    student = User(
        email=f"msg-student-{uuid4()}@learnable.test",
        password_hash="integration-test-hash",
        role=UserRole.ROLE_STUDENT,
    )
    tutor = User(
        email=f"msg-tutor-{uuid4()}@learnable.test",
        password_hash="integration-test-hash",
        role=UserRole.ROLE_TUTOR,
    )
    parent = User(
        email=f"msg-parent-{uuid4()}@learnable.test",
        password_hash="integration-test-hash",
        role=UserRole.ROLE_PARENT,
    )
    session.add_all([student, tutor, parent])
    session.flush()

    classroom = Classroom(
        teacher_id=tutor.id,
        name="Messages Class",
        description="Integration classroom",
        grade_tag="G5",
        invite_code=f"MSG{uuid4().hex[:6].upper()}",
        is_active=True,
    )
    session.add(classroom)
    session.flush()

    session.add(
        ClassroomEnrollment(
            classroom_id=classroom.id,
            student_id=student.id,
            is_active=True,
        )
    )
    session.add(StudentParentLink(student_user_id=student.id, parent_user_id=parent.id))
    session.commit()

    student_headers = {"Authorization": f"Bearer {create_access_token(student.id, str(student.role), student.email)}", "x-lang": "en"}
    tutor_headers = {"Authorization": f"Bearer {create_access_token(tutor.id, str(tutor.role), tutor.email)}", "x-lang": "en"}
    parent_headers = {"Authorization": f"Bearer {create_access_token(parent.id, str(parent.role), parent.email)}", "x-lang": "en"}

    return student, tutor, parent, student_headers, tutor_headers, parent_headers


def test_messages_help_followup_and_direct_flows() -> None:
    session = SessionLocal()
    client = _make_client(session)
    try:
        student, tutor, parent, student_headers, tutor_headers, parent_headers = _seed_users_and_classroom(session)

        help_request = client.post(
            "/teacher/assistance/requests",
            headers=student_headers,
            json={
                "topic": "Need support",
                "message": "Please help me with the reading task.",
            },
        )
        assert help_request.status_code == 200
        assistance_id = help_request.json()["id"]

        # Teacher opens the help request as a follow-up thread.
        help_thread = client.post(
            "/messages/threads",
            headers=tutor_headers,
            json={
                "thread_type": "help_request",
                "assistance_request_id": assistance_id,
            },
        )
        assert help_thread.status_code == 200
        help_thread_id = help_thread.json()["id"]

        help_threads = client.get("/messages/threads?thread_type=help_request", headers=tutor_headers)
        assert help_threads.status_code == 200
        assert any(item["id"] == help_thread_id for item in help_threads.json()["items"])

        reply_response = client.post(
            f"/messages/threads/{help_thread_id}/reply",
            headers=tutor_headers,
            json={"body": "I will review this with you today."},
        )
        assert reply_response.status_code == 200

        student_help_detail = client.get(f"/messages/threads/{help_thread_id}", headers=student_headers)
        assert student_help_detail.status_code == 200
        assert len(student_help_detail.json()["messages"]) >= 2

        # Teacher starts a direct thread with student.
        direct_thread = client.post(
            "/messages/threads",
            headers=tutor_headers,
            json={
                "thread_type": "direct",
                "recipient_id": str(student.id),
                "initial_body": "Direct check-in from your teacher.",
            },
        )
        assert direct_thread.status_code == 200
        direct_thread_id = direct_thread.json()["id"]

        student_direct_threads = client.get("/messages/threads?thread_type=direct", headers=student_headers)
        assert student_direct_threads.status_code == 200
        assert any(item["id"] == direct_thread_id for item in student_direct_threads.json()["items"])

        direct_detail = client.get(f"/messages/threads/{direct_thread_id}", headers=student_headers)
        assert direct_detail.status_code == 200
        incoming_message = next((m for m in direct_detail.json()["messages"] if m["recipient_id"] == str(student.id)), None)
        assert incoming_message is not None

        mark_read = client.patch(f"/messages/{incoming_message['id']}/read", headers=student_headers)
        assert mark_read.status_code == 200
        assert mark_read.json()["is_read"] is True

        # Parent composes to assigned teacher without explicit recipient.
        parent_thread = client.post(
            "/messages/threads",
            headers=parent_headers,
            json={
                "thread_type": "direct",
                "student_user_id": str(student.id),
                "initial_body": "Can we discuss this week's progress?",
            },
        )
        assert parent_thread.status_code == 200
        assert parent_thread.json()["counterpart_id"] == str(tutor.id)

        # Students cannot initiate direct threads.
        forbidden_direct = client.post(
            "/messages/threads",
            headers=student_headers,
            json={
                "thread_type": "direct",
                "recipient_id": str(tutor.id),
            },
        )
        assert forbidden_direct.status_code == 403
    finally:
        app.dependency_overrides.clear()
        client.close()
        session.close()
