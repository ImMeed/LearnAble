import { useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";

import { apiClient } from "../../api/client";
import { errorMessage, formatDate, localeRequestConfig } from "./roleDashboardShared";

type PsychologistInboxItem = {
  id: string;
  student_id: string;
  student_label: string;
  teacher_id: string;
  teacher_label: string;
  period_start: string;
  period_end: string;
  submitted_at: string;
  created_at: string;
  has_concern: boolean;
};

type PsychologistInboxResponse = {
  items: PsychologistInboxItem[];
};

type QuestionnaireLikertSection = {
  q1: number | null;
  q2: number | null;
  q3: number | null;
  q4: number | null;
};

type QuestionnaireDetail = {
  questionnaire: {
    id: string;
    period_start: string;
    period_end: string;
    status: string;
    responses: {
      section1_attention_focus: QuestionnaireLikertSection;
      section2_reading_language: QuestionnaireLikertSection;
      section3_emotional_social: QuestionnaireLikertSection;
      section4_open_observations: {
        notable_progress_or_regressions_this_period: string | null;
        recommended_accommodations_or_interventions: string | null;
      };
    };
  };
  student_label: string;
  teacher_label: string;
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

function score(section: QuestionnaireLikertSection, key: keyof QuestionnaireLikertSection): string {
  const value = section[key];
  return typeof value === "number" ? String(value) : "-";
}

export function PsychologistQuestionnairesSection({ onStatus }: { onStatus: (value: string) => void }) {
  const { i18n } = useTranslation();
  const locale = i18n.resolvedLanguage === "en" ? "en" : "ar";
  const requestConfig = useMemo(() => localeRequestConfig(i18n.resolvedLanguage), [i18n.resolvedLanguage]);

  const [loading, setLoading] = useState(false);
  const [items, setItems] = useState<PsychologistInboxItem[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [detail, setDetail] = useState<QuestionnaireDetail | null>(null);

  const loadInbox = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<PsychologistInboxResponse>("/api/questionnaires/inbox", requestConfig);
      const next = response.data.items || [];
      setItems(next);
      const nextSelectedId = selectedId && next.some((item) => item.id === selectedId) ? selectedId : (next[0]?.id ?? "");
      setSelectedId(nextSelectedId);
      onStatus("Questionnaire inbox loaded.");
    } catch (error) {
      onStatus(errorMessage(error));
      setItems([]);
    } finally {
      setLoading(false);
    }
  };

  const loadDetail = async (questionnaireId: string) => {
    if (!questionnaireId) {
      setDetail(null);
      return;
    }

    try {
      const response = await apiClient.get<QuestionnaireDetail>(`/api/questionnaires/${questionnaireId}`, requestConfig);
      setDetail(response.data);
    } catch (error) {
      setDetail(null);
      onStatus(errorMessage(error));
    }
  };

  useEffect(() => {
    void loadInbox();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [i18n.resolvedLanguage]);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }
    void loadDetail(selectedId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedId]);

  return (
    <section className="card portal-inner-card checkpoint-block">
      <div className="request-head-row">
        <h4>Questionnaires</h4>
        <button type="button" className="secondary" onClick={() => void loadInbox()} disabled={loading}>
          Refresh
        </button>
      </div>

      <div className="questionnaire-shell checkpoint-block">
        <aside className="questionnaire-student-list">
          {items.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`questionnaire-student-item ${selectedId === item.id ? "is-active" : ""} ${item.has_concern ? "is-concern" : ""}`}
              onClick={() => setSelectedId(item.id)}
            >
              <div className="request-head-row">
                <strong>{item.student_label}</strong>
                <span className={`status-chip ${item.has_concern ? "status-accent" : "status-success"}`}>
                  {item.has_concern ? "Concern" : "Stable"}
                </span>
              </div>
              <p className="muted">Teacher: {item.teacher_label}</p>
              <p className="muted">Period: {item.period_start} - {item.period_end}</p>
              <p className="muted">Submitted: {formatDate(item.submitted_at, locale)}</p>
            </button>
          ))}
          {items.length === 0 ? <p className="muted">No submitted questionnaires.</p> : null}
        </aside>

        <div className="questionnaire-form-wrap">
          {!detail ? <p className="muted">Select a questionnaire to view details.</p> : null}
          {detail ? (
            <article className="questionnaire-section card">
              <h4>{detail.student_label} - Read-only response</h4>
              <p className="muted">Submitted by: {detail.teacher_label}</p>
              <p className="muted">Period: {detail.questionnaire.period_start} - {detail.questionnaire.period_end}</p>

              <div className="checkpoint-block">
                <h5>Section 1 - Attention & Focus</h5>
                {SECTION_QUESTIONS.section1_attention_focus.map((question, index) => {
                  const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                  const value = detail.questionnaire.responses.section1_attention_focus[key];
                  return (
                    <div key={question} className={`questionnaire-readonly-row ${typeof value === "number" && value <= 2 ? "is-concern" : ""}`}>
                      <span>{index + 1}. {question}</span>
                      <strong>{score(detail.questionnaire.responses.section1_attention_focus, key)}</strong>
                    </div>
                  );
                })}
              </div>

              <div className="checkpoint-block">
                <h5>Section 2 - Reading & Language</h5>
                {SECTION_QUESTIONS.section2_reading_language.map((question, index) => {
                  const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                  const value = detail.questionnaire.responses.section2_reading_language[key];
                  return (
                    <div key={question} className={`questionnaire-readonly-row ${typeof value === "number" && value <= 2 ? "is-concern" : ""}`}>
                      <span>{index + 1}. {question}</span>
                      <strong>{score(detail.questionnaire.responses.section2_reading_language, key)}</strong>
                    </div>
                  );
                })}
              </div>

              <div className="checkpoint-block">
                <h5>Section 3 - Emotional & Social</h5>
                {SECTION_QUESTIONS.section3_emotional_social.map((question, index) => {
                  const key = `q${index + 1}` as keyof QuestionnaireLikertSection;
                  return (
                    <div key={question} className="questionnaire-readonly-row">
                      <span>{index + 1}. {question}</span>
                      <strong>{score(detail.questionnaire.responses.section3_emotional_social, key)}</strong>
                    </div>
                  );
                })}
              </div>

              <div className="checkpoint-block">
                <h5>Section 4 - Open observations</h5>
                <p><strong>Notable progress or regressions this period:</strong> {detail.questionnaire.responses.section4_open_observations.notable_progress_or_regressions_this_period || "-"}</p>
                <p><strong>Recommended accommodations or interventions:</strong> {detail.questionnaire.responses.section4_open_observations.recommended_accommodations_or_interventions || "-"}</p>
              </div>
            </article>
          ) : null}
        </div>
      </div>
    </section>
  );
}
