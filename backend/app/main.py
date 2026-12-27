import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.i18n import get_request_locale, resolve_request_locale, translate
from app.modules.ai.router import router as ai_router
from app.modules.auth.router import router as auth_router
from app.modules.courses.router import student_router as courses_student_router, teacher_router as courses_teacher_router
from app.modules.call.router import router as call_router, http_router as call_http_router, _cleanup_stale_rooms
from app.modules.classrooms.router import router as classrooms_router
from app.modules.forum.router import router as forum_router
from app.modules.gamification.router import router as gamification_router
from app.modules.library.router import router as library_router
from app.modules.messages.router import router as messages_router
from app.modules.notifications.router import router as notifications_router
from app.modules.psychologist.router import router as psychologist_router
from app.modules.quiz.router import router as quiz_router
from app.modules.questionnaires.router import router as questionnaires_router
from app.modules.reading_lab.router import router as reading_lab_router
from app.modules.spelling.router import router as spelling_router
from app.modules.study.router import router as study_router
from app.modules.teacher.router import router as teacher_router
from app.modules.users.router import router as users_router


def create_app() -> FastAPI:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        asyncio.create_task(_cleanup_stale_rooms())
        yield

    app = FastAPI(
        title="LearnAble API",
        version="0.1.0",
        description="Arabic-first learning platform API.",
        lifespan=lifespan,
    )

    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(classrooms_router)
    app.include_router(study_router)
    app.include_router(quiz_router)
    app.include_router(reading_lab_router)
    app.include_router(spelling_router)
    app.include_router(gamification_router)
    app.include_router(forum_router)
    app.include_router(library_router)
    app.include_router(messages_router)
    app.include_router(notifications_router)
    app.include_router(ai_router)
    app.include_router(teacher_router)
    app.include_router(questionnaires_router)
    app.include_router(courses_teacher_router)
    app.include_router(courses_student_router)
    app.include_router(psychologist_router)
    app.include_router(call_http_router)
    app.include_router(call_router)

    # Allow browser clients from local Vite dev servers to call the API.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3001",
            "http://127.0.0.1:3001",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def locale_middleware(request: Request, call_next):
        # Skip locale resolution for WebSocket upgrade requests
        if request.url.path.startswith("/ws/"):
            return await call_next(request)
        request.state.locale = resolve_request_locale(request)
        response = await call_next(request)
        response.headers["Content-Language"] = get_request_locale(request)
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        locale = get_request_locale(request)

        if isinstance(exc.detail, dict):
            code = exc.detail.get("code", "HTTP_ERROR")
            message = exc.detail.get("message") or translate(code, locale)
            payload = {"code": code, "message": message, "locale": locale}
            if "details" in exc.detail:
                payload["details"] = exc.detail["details"]
            return JSONResponse(status_code=exc.status_code, content=payload)

        return JSONResponse(
            status_code=exc.status_code,
            content={"code": "HTTP_ERROR", "message": str(exc.detail), "locale": locale},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        locale = get_request_locale(request)
        return JSONResponse(
            status_code=422,
            content={
                "code": "VALIDATION_ERROR",
                "message": translate("VALIDATION_ERROR", locale),
                "locale": locale,
                "details": jsonable_encoder(exc.errors()),
            },
        )

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
