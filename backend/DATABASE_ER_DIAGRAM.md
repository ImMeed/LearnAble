# LearnAble Database ER Diagram

This diagram is aligned with the current SQLAlchemy model set in `backend/app/db/models`.

```mermaid
erDiagram
  users {
    uuid id PK
    string email UK
    string password_hash
    enum user_role role
    string reading_lab_link_id UK
    timestamptz created_at
    timestamptz updated_at
  }

  student_parent_links {
    uuid student_user_id PK, FK
    uuid parent_user_id PK, FK
    timestamptz created_at
  }

  student_psychologist_links {
    uuid student_user_id PK, FK
    uuid psychologist_user_id PK, FK
    timestamptz created_at
  }

  points_wallets {
    uuid user_id PK, FK
    int balance_points
    timestamptz updated_at
  }

  point_transactions {
    uuid id PK
    uuid user_id FK
    int points_delta
    string reason
    jsonb metadata
    timestamptz created_at
  }

  xp_ledgers {
    uuid id PK
    uuid user_id FK
    int xp_delta
    string reason
    jsonb metadata
    timestamptz created_at
  }

  notifications {
    uuid id PK
    uuid user_id FK
    string type
    bool is_read
    jsonb metadata
    timestamptz created_at
  }

  quizzes {
    uuid id PK
    string title_ar
    string title_en
    int reward_points
    int reward_xp
    bool is_active
  }

  quiz_questions {
    uuid id PK
    uuid quiz_id FK
    jsonb options
    string correct_option
  }

  quiz_attempts {
    uuid id PK
    uuid user_id FK
    uuid quiz_id FK
    int score
    int earned_points
    int earned_xp
    jsonb answers
  }

  books {
    uuid id PK
    string title_ar
    string title_en
    int points_cost
    bool is_active
  }

  digital_purchases {
    uuid id PK
    uuid user_id FK
    uuid book_id FK
    int points_spent
  }

  student_screenings {
    uuid id PK
    uuid user_id FK
    int focus_score
    int reading_score
    int memory_score
    string support_level
  }

  lessons {
    uuid id PK
    string title_ar
    string title_en
    bool is_active
  }

  lesson_flashcards {
    uuid id PK
    uuid lesson_id FK
  }

  lesson_reading_games {
    uuid id PK
    uuid lesson_id FK
  }

  student_course_completions {
    uuid id PK
    uuid user_id FK
    uuid lesson_id FK
  }

  courses {
    uuid id PK
    uuid teacher_user_id FK
    string title
    string language
    bool is_published
    jsonb structure_json
  }

  section_progress {
    uuid id PK
    uuid student_user_id FK
    uuid course_id FK
    string section_id
  }

  course_last_visited {
    uuid id PK
    uuid student_user_id FK
    uuid course_id FK
    string section_id
  }

  course_quiz_attempts {
    uuid id PK
    uuid student_user_id FK
    uuid course_id FK
    int score
    int total
  }

  classrooms {
    uuid id PK
    uuid tutor_user_id FK
    string name
    string invite_code UK
    bool is_archived
  }

  classroom_enrollments {
    uuid id PK
    uuid classroom_id FK
    uuid student_user_id FK
  }

  classroom_courses {
    uuid id PK
    uuid classroom_id FK
    uuid course_id FK
  }

  teacher_presence {
    uuid user_id PK, FK
    bool is_online
    timestamptz updated_at
  }

  teacher_assistance_requests {
    uuid id PK
    uuid student_user_id FK
    uuid tutor_user_id FK
    uuid lesson_id FK
    string topic
    enum assistance_request_status status
    timestamptz scheduled_at
    string meeting_url
  }

  student_feedback_prompts {
    uuid id PK
    uuid student_user_id FK
    enum feedback_source_type source_type
    uuid source_id
    bool is_answered
  }

  teacher_questionnaires {
    uuid id PK
    uuid student_user_id FK
    uuid tutor_user_id FK
    int attention_score
    int engagement_score
  }

  psychologist_support_confirmations {
    uuid id PK
    uuid student_user_id FK, UK
    uuid psychologist_user_id FK
    string support_level
  }

  reading_support_profiles {
    uuid id PK
    uuid student_user_id FK
    uuid tutor_user_id FK
    jsonb profile_json
  }

  reading_lab_sessions {
    uuid id PK
    uuid student_user_id FK
    uuid tutor_user_id FK
    string status
    jsonb activity_json
  }

  spelling_activities {
    uuid id PK
    string title_ar
    string title_en
    bool is_active
  }

  spelling_sessions {
    uuid id PK
    uuid user_id FK
    uuid activity_id FK
    int score
    int earned_points
    int earned_xp
  }

  forum_spaces {
    uuid id PK
    string slug UK
    string name_ar
    string name_en
    bool is_active
  }

  forum_posts {
    uuid id PK
    uuid space_id FK
    uuid author_user_id FK
    string title
    string content
    enum forum_post_status status
  }

  forum_comments {
    uuid id PK
    uuid post_id FK
    uuid author_user_id FK
    string content
    enum forum_comment_status status
  }

  forum_votes {
    uuid id PK
    uuid user_id FK
    enum forum_target_type target_type
    uuid target_id
    int value
  }

  forum_reports {
    uuid id PK
    enum forum_report_target_type target_type
    uuid target_id
    uuid reporter_user_id FK
    uuid reviewed_by_user_id FK
    enum forum_report_status status
  }

  users ||--o{ student_parent_links : student
  users ||--o{ student_parent_links : parent
  users ||--o{ student_psychologist_links : student
  users ||--o{ student_psychologist_links : psychologist

  users ||--|| points_wallets : wallet
  users ||--o{ point_transactions : points_ledger
  users ||--o{ xp_ledgers : xp_ledger
  users ||--o{ notifications : notifications

  quizzes ||--o{ quiz_questions : questions
  users ||--o{ quiz_attempts : attempts
  quizzes ||--o{ quiz_attempts : attempts

  users ||--o{ digital_purchases : purchases
  books ||--o{ digital_purchases : purchased

  users ||--o| student_screenings : screening
  lessons ||--o{ lesson_flashcards : flashcards
  lessons ||--o{ lesson_reading_games : reading_games
  users ||--o{ student_course_completions : course_completions
  lessons ||--o{ student_course_completions : lesson_completions

  users ||--o{ courses : teacher_courses
  users ||--o{ section_progress : student_progress
  courses ||--o{ section_progress : course_progress
  users ||--o{ course_last_visited : last_visited
  courses ||--o{ course_last_visited : visit_course
  users ||--o{ course_quiz_attempts : course_attempts
  courses ||--o{ course_quiz_attempts : attempts

  users ||--o{ classrooms : teacher_classrooms
  classrooms ||--o{ classroom_enrollments : enrollments
  users ||--o{ classroom_enrollments : student_enrollments
  classrooms ||--o{ classroom_courses : assigned_courses
  courses ||--o{ classroom_courses : classroom_links

  users ||--|| teacher_presence : presence
  users ||--o{ teacher_assistance_requests : student_requests
  users ||--o{ teacher_assistance_requests : tutor_assignments
  lessons ||--o{ teacher_assistance_requests : lesson_context
  users ||--o{ student_feedback_prompts : feedback_prompts

  users ||--o{ teacher_questionnaires : student_subject
  users ||--o{ teacher_questionnaires : tutor_author
  users ||--o| psychologist_support_confirmations : student_confirmation
  users ||--o{ psychologist_support_confirmations : psychologist_author

  users ||--o{ reading_support_profiles : reading_student
  users ||--o{ reading_support_profiles : reading_tutor
  users ||--o{ reading_lab_sessions : reading_session_student
  users ||--o{ reading_lab_sessions : reading_session_tutor

  users ||--o{ spelling_sessions : spelling_user
  spelling_activities ||--o{ spelling_sessions : activity_sessions

  forum_spaces ||--o{ forum_posts : posts
  users ||--o{ forum_posts : author
  forum_posts ||--o{ forum_comments : comments
  users ||--o{ forum_comments : comment_author
  users ||--o{ forum_votes : voter
  users ||--o{ forum_reports : reporter
  users ||--o{ forum_reports : reviewer
```

Notes:
- `student_feedback_prompts.source_id` is polymorphic (not a direct FK), keyed by `source_type`.
- `forum_votes.target_id` and `forum_reports.target_id` are polymorphic (post/comment).
- This file is a structural overview; exact constraints/indexes live in Alembic migration files.
