import { useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";

import { apiClient } from "../../api/client";
import { errorMessage, formatDate, localeRequestConfig } from "./roleDashboardShared";

type QuestionnaireLikertSection = {
  q1: number | null;
  q2: number | null;
  q3: number | null;
  q4: number | null;
};

type QuestionnaireResponses = {
  section1_attention_focus: QuestionnaireLikertSection;
  section2_reading_language: QuestionnaireLikertSection;
  section3_emotional_social: QuestionnaireLikertSection;
  section4_open_observations: {
    notable_progress_or_regressions_this_period: string | null;
    recommended_accommodations_or_interventions: string | null;
  };
};

type QuestionnaireItem = {
  id: string;
  teacher_id: string;
  student_id: string;
  psychologist_id: string | null;
  period_start: string;
  period_end: string;
  responses: QuestionnaireResponses;
  status: "draft" | "submitted";
  submitted_at: string | null;
  created_at: string;
};

type TeacherStudentStatus = {
  student_id: string;
  student_label: string;
  status: "Due" | "Submitted" | "Draft";
  latest_questionnaire_id: string | null;
  period_start: string | null;
  period_end: string | null;
  submitted_at: string | null;
};

type TeacherQuestionnaireListResponse = {
  items: QuestionnaireItem[];
  students: TeacherStudentStatus[];
};

const SECTION_QUESTIONS = {
  section1_attention_focus: [
    "The student sustains focus during structured activities",
    "The student completes tasks without repeated reminders",
    "The student is easily distracted by surroundings",
    "The student transitions between tasks smoothly",
  ],
  section2_reading_language: [
    "The student reads aloud with reasonable fluency",
    "The student demonstrates comprehension after reading",
    "The student confuses similar-looking letters or words",
    "The student struggles with phonics or decoding new words",
  ],
  section3_emotional_social: [
    "The student participates willingly in group activities",
    "The student shows frustration or avoidance during academic tasks",
    "The student responds well to encouragement and positive reinforcement",
    "The student interacts appropriately with peers",
  ],
};

function createEmptyResponses(): QuestionnaireResponses {
  return {
    section1_attention_focus: { q1: null, q2: null, q3: null, q4: null },
    section2_reading_language: { q1: null, q2: null, q3: null, q4: null },
    section3_emotional_social: { q1: null, q2: null, q3: null, q4: null },
    section4_open_observations: {
      notable_progress_or_regressions_this_period: "",
      recommended_accommodations_or_interventions: "",
    },
  };
}

function twoWeekWindow() {
  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - 13);
  return {
    period_start: start.toISOString().slice(0, 10),
    period_end: end.toISOString().slice(0, 10),
  };
}

export function TeacherQuestionnaireTab({ onStatus }: { onStatus: (value: string) => void }) {
  const { i18n } = useTranslation();
  const locale = i18n.resolvedLanguage === "en" ? "en" : "ar";
  const requestConfig = useMemo(() => localeRequestConfig(i18n.resolvedLanguage), [i18n.resolvedLanguage]);

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [items, setItems] = useState<QuestionnaireItem[]>([]);
  const [students, setStudents] = useState<TeacherStudentStatus[]>([]);
  const [selectedStudentId, setSelectedStudentId] = useState<string>("");
  const [questionnaireId, setQuestionnaireId] = useState<string | null>(null);
  const [periodStart, setPeriodStart] = useState(twoWeekWindow().period_start);
  const [periodEnd, setPeriodEnd] = useState(twoWeekWindow().period_end);
  const [responses, setResponses] = useState<QuestionnaireResponses>(createEmptyResponses());

  const selectedStudent = students.find((student) => student.student_id === selectedStudentId) ?? null;

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<TeacherQuestionnaireListResponse>("/api/questionnaires/", requestConfig);
      const nextItems = response.data.items || [];
      const nextStudents = response.data.students || [];
      setItems(nextItems);
      setStudents(nextStudents);

      const nextStudentId = selectedStudentId && nextStudents.some((item) => item.student_id === selectedStudentId)
        ? selectedStudentId
        : (nextStudents[0]?.student_id ?? "");
      setSelectedStudentId(nextStudentId);

      if (!nextStudentId) {
        setQuestionnaireId(null);
        setResponses(createEmptyResponses());
        onStatus("No students available for questionnaire.");
        return;
      }

      const latestId = nextStudents.find((item) => item.student_id === nextStudentId)?.latest_questionnaire_id;
      const latest = latestId ? nextItems.find((item) => item.id === latestId) : null;
      if (latest) {
        setQuestionnaireId(latest.id);
        setPeriodStart(latest.period_start);
        setPeriodEnd(latest.period_end);
        setResponses(latest.responses);
      } else {
        setQuestionnaireId(null);
        const period = twoWeekWindow();
        setPeriodStart(period.period_start);
        setPeriodEnd(period.period_end);
        setResponses(createEmptyResponses());
      }

      onStatus("Questionnaire data loaded.");
    } catch (error) {
      onStatus(errorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [i18n.resolvedLanguage]);

  useEffect(() => {
    if (!selectedStudentId) return;
    const latestId = students.find((item) => item.student_id === selectedStudentId)?.latest_questionnaire_id;
    const latest = latestId ? items.find((item) => item.id === latestId) : null;
    if (latest) {
      setQuestionnaireId(latest.id);
      setPeriodStart(latest.period_start);
      setPeriodEnd(latest.period_end);
      setResponses(latest.responses);
      return;
    }

    setQuestionnaireId(null);
    const period = twoWeekWindow();
    setPeriodStart(period.period_start);
    setPeriodEnd(period.period_end);
    setResponses(createEmptyResponses());
  }, [items, selectedStudentId, students]);

  const setLikert = (
    section: keyof Pick<QuestionnaireResponses, "section1_attention_focus" | "section2_reading_language" | "section3_emotional_social">,
    question: keyof QuestionnaireLikertSection,
    value: number,
  ) => {
    setResponses((prev) => ({
      ...prev,
      [section]: {
        ...prev[section],
        [question]: value,
      },
    }));
  };

  const setOpenObservation = (
    field: keyof QuestionnaireResponses["section4_open_observations"],
    value: string,
  ) => {
    setResponses((prev) => ({
      ...prev,
      section4_open_observations: {
        ...prev.section4_open_observations,
        [field]: value,
      },
    }));
  };

  const submitWithStatus = async (status: "draft" | "submitted") => {
    if (!selectedStudentId) return;
    setSaving(true);
    try {
      await apiClient.post(
        "/api/questionnaires/",
        {
          questionnaire_id: questionnaireId,
          student_id: selectedStudentId,
          period_start: periodStart,
          period_end: periodEnd,
          responses,
          status,
        },
        requestConfig,
      );
      onStatus(status === "draft" ? "Draft saved." : "Questionnaire submitted.");
      await loadData();
    } catch (error) {
      onStatus(errorMessage(error));
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="portal-grid">
      <article className="card portal-main-card">
        <div className="request-head-row">
          <h3>Bi-Weekly Questionnaire</h3>
          <button type="button" className="secondary" onClick={() => void loadData()} disabled={loading || saving}>
            Refresh
          </button>
        </div>

        <div className="questionnaire-shell checkpoint-block">
          <aside className="questionnaire-student-list">
            {students.map((student) => (
              <button
                key={student.student_id}
                type="button"
                className={`questionnaire-student-item ${student.student_id === selectedStudentId ? "is-active" : ""}`}
                onClick={() => setSelectedStudentId(student.student_id)}
              >
                <div className="request-head-row">
                  <strong>{student.student_label}</strong>
                  <span
                    className={`status-chip ${
                      student.status === "Submitted" ? "status-success" : student.status === "Due" ? "status-accent" : ""
                    }`}
                  >
                    {student.status}
                  </span>
                </div>
                <p className="muted">
                  {student.submitted_at ? `Last submitted: ${formatDate(student.submitted_at, locale)}` : "No recent submission"}
                </p>
              </button>
            ))}
            {students.length === 0 ? <p className="muted">No students available.</p> : null}
          </aside>

          <div className="questionnaire-form-wrap">
            <div className="questionnaire-period-row">
              <label>
                Period start
                <input type="date" value={periodStart} onChange={(event) => setPeriodStart(event.target.value)} />
              </label>
              <label>
                Period end
                <input type="date" value={periodEnd} onChange={(event) => setPeriodEnd(event.target.value)} />
              </label>
            </div>

            <article className="questionnaire-section card">
              <h4>Section 1 - Attention & Focus (rate 1-5)</h4>
              {SECTION_QUESTIONS.section1_attention_focus.map((question, index) => {
                const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                return (
                  <div key={question} className="questionnaire-question-row">
                    <p>{index + 1}. {question}</p>
                    <div className="likert-grid" role="group" aria-label={question}>
                      {[1, 2, 3, 4, 5].map((value) => (
                        <button
                          key={value}
                          type="button"
                          className={`likert-option ${responses.section1_attention_focus[key] === value ? "is-selected" : ""}`}
                          onClick={() => setLikert("section1_attention_focus", key, value)}
                          aria-pressed={responses.section1_attention_focus[key] === value}
                        >
                          {value}
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </article>

            <article className="questionnaire-section card checkpoint-block">
              <h4>Section 2 - Reading & Language (rate 1-5)</h4>
              {SECTION_QUESTIONS.section2_reading_language.map((question, index) => {
                const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                return (
                  <div key={question} className="questionnaire-question-row">
                    <p>{index + 1}. {question}</p>
                    <div className="likert-grid" role="group" aria-label={question}>
                      {[1, 2, 3, 4, 5].map((value) => (
                        <button
                          key={value}
                          type="button"
                          className={`likert-option ${responses.section2_reading_language[key] === value ? "is-selected" : ""}`}
                          onClick={() => setLikert("section2_reading_language", key, value)}
                          aria-pressed={responses.section2_reading_language[key] === value}
                        >
                          {value}
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </article>

            <article className="questionnaire-section card checkpoint-block">
              <h4>Section 3 - Emotional & Social (rate 1-5)</h4>
              {SECTION_QUESTIONS.section3_emotional_social.map((question, index) => {
                const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                return (
                  <div key={question} className="questionnaire-question-row">
                    <p>{index + 1}. {question}</p>
                    <div className="likert-grid" role="group" aria-label={question}>
                      {[1, 2, 3, 4, 5].map((value) => (
                        <button
                          key={value}
                          type="button"
                          className={`likert-option ${responses.section3_emotional_social[key] === value ? "is-selected" : ""}`}
                          onClick={() => setLikert("section3_emotional_social", key, value)}
                          aria-pressed={responses.section3_emotional_social[key] === value}
                        >
                          {value}
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </article>

            <article className="questionnaire-section card checkpoint-block">
              <h4>Section 4 - Open observations (free text, optional)</h4>
              <label>
                Notable progress or regressions this period
                <textarea
                  rows={4}
                  value={responses.section4_open_observations.notable_progress_or_regressions_this_period ?? ""}
                  onChange={(event) => setOpenObservation("notable_progress_or_regressions_this_period", event.target.value)}
                />
              </label>
              <label className="checkpoint-block">
                Recommended accommodations or interventions
                <textarea
                  rows={4}
                  value={responses.section4_open_observations.recommended_accommodations_or_interventions ?? ""}
                  onChange={(event) => setOpenObservation("recommended_accommodations_or_interventions", event.target.value)}
                />
              </label>
            </article>

            <div className="inline-actions checkpoint-block">
              <button type="button" className="secondary" onClick={() => void submitWithStatus("draft")} disabled={saving || !selectedStudent}>
                Save Draft
              </button>
              <button type="button" onClick={() => void submitWithStatus("submitted")} disabled={saving || !selectedStudent}>
                Submit
              </button>
            </div>
          </div>
        </div>
      </article>
    </section>
  );
}
