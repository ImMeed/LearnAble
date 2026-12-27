# Frontend Backend Integration Guardrails

This document captures backend-facing contracts that the frontend should keep stable.

## Contract Baseline

### Environment variables

- `VITE_API_BASE_URL`
- `VITE_ICE_SERVERS`
- `READING_LAB_ENABLED`
- `CLASSROOM_SYSTEM_ENABLED`
- `ATTENTION_CALL_ENABLED`

### Local/session storage keys

- `learnable_session`
- `learnable_locale`
- `learnable_onboarding_name`
- `learnable_onboarding_answers`
- `learnable_onboarding_pending`
- `learnable_accessibility_settings`

### Session payload shape

```ts
{ accessToken: string; role: string }
```

### Locale behavior

- Frontend locale routes: `/ar/*` and `/en/*`
- Header passed to backend requests where applicable: `x-lang: "ar" | "en"`

## Route Contracts (Frontend)

### Core

- `/`
- `/login`
- `/call`
- `/call/:roomId`
- `/home`

### Student

- `/student/onboarding`
- `/student/dashboard`
- `/student/course/:id`
- `/student/courses`
- `/student/courses/:courseId`
- `/student/spelling-game`
- `/student/reading-lab` (feature-flagged)

### Teacher and supervisory roles

- `/teacher/dashboard`
- `/teacher/courses/:courseId/review`
- `/parent/dashboard`
- `/psychologist/dashboard`
- `/admin/dashboard`

### Community

- `/forum` (implemented as locale-prefixed route)
- `/quizzes` (currently placeholder page)
- `/games`
- `/library` (currently placeholder page)

All above have locale-prefixed variants under `/ar/...` and `/en/...` where configured in router.

## Backend Endpoints Used by Active Frontend

### Auth

- `POST /auth/register`
- `POST /auth/login`

### Profile and notifications

- `GET /me`
- `GET /student/profile`, `PATCH /student/profile`
- `GET /tutor/profile`, `PATCH /tutor/profile`
- `GET /parent/profile`, `PATCH /parent/profile`
- `GET /psychologist/profile`, `PATCH /psychologist/profile`
- `GET /notifications`
- `PATCH /notifications/{notification_id}/read`

### Calls and assistance

- `POST /calls/rooms`
- `GET /calls/rooms/{room_id}/status`
- `PUT /teacher/presence`
- `GET /teacher/presence/active`
- `POST /teacher/assistance/requests`
- `GET /teacher/assistance/requests`
- `PATCH /teacher/assistance/requests/{request_id}/schedule`
- `PATCH /teacher/assistance/requests/{request_id}/complete`
- WebSocket: `/ws/call/{room_id}?token=...`

### Study and courses

- `GET /study/status`
- `POST /study/screening/complete`
- `GET /study/lessons`
- `GET /study/lessons/{lesson_id}`
- `POST /study/lessons/{lesson_id}/assist`
- `GET /study/lessons/{lesson_id}/flashcards`
- `GET /study/lessons/{lesson_id}/games`
- `POST /study/lessons/{lesson_id}/complete`
- `GET /study/awareness`
- `GET /courses`
- `GET /courses/{course_id}`
- `POST /courses/{course_id}/assist`
- `POST /courses/{course_id}/flashcards`
- `POST /courses/{course_id}/quiz`
- `GET /courses/{course_id}/progress`
- `POST /courses/{course_id}/progress/sections/{section_id}`
- `DELETE /courses/{course_id}/progress/sections/{section_id}`
- `PATCH /courses/{course_id}/progress/last-section`
- `GET /courses/{course_id}/quiz-attempts`
- `POST /courses/{course_id}/quiz-attempts`
- `POST /courses/progress/batch`

### Classroom

- `GET /classrooms/teacher`
- `POST /classrooms/teacher`
- `PUT /classrooms/teacher/{classroom_id}`
- `PATCH /classrooms/teacher/{classroom_id}/archive`
- `POST /classrooms/teacher/{classroom_id}/invite-code/regenerate`
- `GET /classrooms/teacher/{classroom_id}/students`
- `GET /classrooms/teacher/{classroom_id}/detail`
- `POST /classrooms/teacher/{classroom_id}/students/remove`
- `GET /classrooms/teacher/{classroom_id}/courses`
- `POST /classrooms/teacher/{classroom_id}/courses/assign`
- `GET /classrooms/teacher/course-assignments`
- `POST /classrooms/student/join/preview`
- `POST /classrooms/student/join`
- `GET /classrooms/student/me`
- `POST /classrooms/student/{classroom_id}/leave`

### Reading lab, spelling, quiz, forum, library, gamification

- Reading lab: `/reading-lab/*`
- Spelling: `/spelling/*`
- Quiz: `/quizzes/*`
- Forum: `/forum/*`
- Library: `/books`, `/my-library`, `/library/books/{book_id}/redeem`, `/books/{book_id}/read`
- Gamification: `/games`, `/leaderboard`, `/gamification/progression/me`, `/gamification/progress-summary/me`

## High-Risk Integration Files

- `src/api/client.ts`
- `src/api/callApi.ts`
- `src/state/auth.ts`
- `src/app/router.tsx`
- `src/features/auth/ProtectedRoute.tsx`
- `src/pages/CallPage.tsx`
- `src/hooks/useSignaling.ts`
- `src/hooks/useWebRTC.ts`
- `src/app/pages/StudentDashboard.tsx`
- `src/app/pages/TeacherDashboard.tsx`

## Refactor Rules

- Keep route paths and params stable unless backend/frontend are updated together.
- Keep storage key names stable across releases.
- Keep env variable names stable.
- Reuse existing axios client/interceptor for auth headers.
- Preserve locale behavior and `x-lang` header usage.
- Treat signaling/WebRTC/call flows as integration-critical paths.
