# PRD: Sustained Attention Score (Behavioral Engagement Index)

**Product:** LearnAble call experience  
**Version:** 2.0  
**Status:** Partially implemented (feature-flagged)  
**Last updated:** 2026-04-17

## 1. Problem

During live tutoring calls, teachers need a low-friction signal that indicates whether a student is staying visually engaged.

## 2. Current Scope (What Exists in Code)

### Implemented

- Frontend feature domain under `frontend/src/features/attention`.
- Signal extraction utilities from MediaPipe Face Mesh landmarks.
- Attention score computation pipeline with weighted scoring and EMA smoothing.
- Blink detector utility.
- Receiver hook for teacher-side timeline, stale detection, and distraction thresholding.
- Call signaling message type support: `attention_metrics`.
- Call page integration behind `ATTENTION_CALL_ENABLED` feature flag.
- Consent indicator label on the student local tile when attention tracking is active.
- Unit tests for extraction/scoring/receiver hooks.

### Integrated architecture

- Student side: computes attention metrics from local camera stream.
- Transport: metrics are sent over existing call WebSocket signaling.
- Teacher side: receives metrics and renders attention widget states/timeline.
- Persistence: none. Data is in-memory and resets on call end.

### Not implemented as persisted platform feature

- No backend storage for attention sessions.
- No parent/psychologist historical reporting.
- No cross-session analytics endpoint.

## 3. Product Rules

- No diagnosis output.
- No emotion classification output.
- No raw video/frame persistence.
- Metrics are used as learning support cues only.

## 4. Technical Contract

### Message envelope

```ts
{
  type: "attention_metrics",
  payload: {
    score: number,
    label: "high" | "moderate" | "low",
    distraction: boolean,
    signals: {
      facePresent: boolean,
      headYaw: number,
      headPitch: number,
      eyeOpennessRatio: number,
      irisDeviation: number,
      blinkRate: number
    },
    timestamp: number
  }
}
```

### Scoring model (implemented)

- Weights:
  - Face presence: 0.35
  - Head orientation: 0.35
  - Eye openness: 0.20
  - Iris direction: 0.10
- Label mapping:
  - `>= 70`: high
  - `40..69`: moderate
  - `< 40`: low
- Smoothing:
  - `smoothed(t) = 0.7 * smoothed(t-1) + 0.3 * raw(t)`

## 5. UX Behavior

- Teacher receives live score/label and timeline when the flag is enabled.
- Receiver marks stale state after 15 seconds of silence.
- Distraction state is raised after at least two consecutive low readings.
- Widget state resets when call ends.

## 6. Dependencies and Flags

- Frontend package dependencies:
  - `@mediapipe/face_mesh`
  - `@mediapipe/camera_utils`
  - `recharts`
- Feature flag:
  - `ATTENTION_CALL_ENABLED=true|false`

## 7. Next Product Steps

1. Harden browser/device fallback behavior (camera denied, model load failure, low-performance mode).
2. Expand end-to-end tests for signaling transport in full call sessions.
3. Define optional privacy-reviewed persistence model for supervised reporting (future scope).
# PRD: Sustained Attention Score (Behavioral Engagement Index)

**Product:** LearnAble call experience  
**Version:** 2.0  
**Status:** Partially implemented (feature-flagged)  
**Last updated:** 2026-04-17

## 1. Problem

During live tutoring calls, teachers need a low-friction signal that indicates whether a student is staying visually engaged.

## 2. Current Scope (What Exists in Code)

### Implemented

- Frontend feature domain under `frontend/src/features/attention`.
- Signal extraction utilities from MediaPipe Face Mesh landmarks.
- Attention score computation pipeline with weighted scoring and EMA smoothing.
- Blink detector utility.
- Receiver hook for teacher-side timeline, stale detection, and distraction thresholding.
- Call signaling message type support: `attention_metrics`.
- Call page integration behind `ATTENTION_CALL_ENABLED` feature flag.
- Consent indicator label on the student local tile when attention tracking is active.
- Unit tests for extraction/scoring/receiver hooks.

### Integrated architecture

- Student side: computes attention metrics from local camera stream.
- Transport: metrics are sent over existing call WebSocket signaling.
- Teacher side: receives metrics and renders attention widget states/timeline.
- Persistence: none. Data is in-memory and resets on call end.

### Not implemented as persisted platform feature

- No backend storage for attention sessions.
- No parent/psychologist historical reporting.
- No cross-session analytics endpoint.

## 3. Product Rules

- No diagnosis output.
- No emotion classification output.
- No raw video/frame persistence.
- Metrics are used as learning support cues only.

## 4. Technical Contract

### Message envelope

```ts
{
  type: "attention_metrics",
  payload: {
    score: number,
    label: "high" | "moderate" | "low",
    distraction: boolean,
    signals: {
      facePresent: boolean,
      headYaw: number,
      headPitch: number,
      eyeOpennessRatio: number,
      irisDeviation: number,
      blinkRate: number
    },
    timestamp: number
  }
}
```

### Scoring model (implemented)

- Weights:
  - Face presence: 0.35
  - Head orientation: 0.35
  - Eye openness: 0.20
  - Iris direction: 0.10
- Label mapping:
  - `>= 70`: high
  - `40..69`: moderate
  - `< 40`: low
- Smoothing:
  - `smoothed(t) = 0.7 * smoothed(t-1) + 0.3 * raw(t)`

## 5. UX Behavior

- Teacher receives live score/label and timeline when the flag is enabled.
- Receiver marks stale state after 15 seconds of silence.
- Distraction state is raised after at least two consecutive low readings.
- Widget state resets when call ends.

## 6. Dependencies and Flags

- Frontend package dependencies:
  - `@mediapipe/face_mesh`
  - `@mediapipe/camera_utils`
  - `recharts`
- Feature flag:
  - `ATTENTION_CALL_ENABLED=true|false`

## 7. Next Product Steps

1. Harden browser/device fallback behavior (camera denied, model load failure, low-performance mode).
2. Expand end-to-end tests for signaling transport in full call sessions.
3. Define optional privacy-reviewed persistence model for supervised reporting (future scope).

---

### 4.4 Attention Score Calculation

A **weighted rule-based formula** — no ML model needed for MVP.

#### Per-frame raw attention score:

```
raw_score = (
  w1 * face_presence_score      +   # 0 or 1
  w2 * head_orientation_score   +   # 1 if within threshold, 0 if outside
  w3 * eye_openness_score       +   # normalised 0–1
  w4 * iris_direction_score         # 1 if centered, 0 if deviated
)
```

#### Weights (tunable):

| Signal | Weight | Rationale |
|---|---|---|
| `face_presence` | **0.35** | Highest — face must be visible |
| `head_orientation` | **0.35** | Strong proxy for visual attention in kids |
| `eye_openness` | **0.20** | Fatigue / drowsiness signal |
| `iris_deviation` | **0.10** | Supporting signal only — less reliable |

**Total weights sum to 1.0.**

#### Sub-score definitions:

```
face_presence_score     = 1.0 if face detected, else 0.0

head_orientation_score  = 1.0 if |yaw| ≤ 25° AND pitch ≥ -20°
                        = 0.5 if one threshold exceeded
                        = 0.0 if both exceeded

eye_openness_score      = clamp(eye_openness_ratio / 0.30, 0, 1)
                          (normalises to 1.0 at fully open)

iris_direction_score    = 1.0 if iris_deviation ≤ 0.25
                        = 0.5 if iris_deviation ≤ 0.40
                        = 0.0 if iris_deviation > 0.40
```

#### Final displayed score (smoothed):

```
attention_score(t) = 0.7 * attention_score(t-1) + 0.3 * raw_score(t)
```

This exponential moving average prevents the score from jumping around every frame.

#### Focus Label:

```
score ≥ 70%  →  🟢 High Focus
score 40–69% →  🟡 Moderate Focus
score < 40%  →  🔴 Low Focus
```

---

### 4.5 Temporal Aggregation (Live Timeline)

Every 4 seconds, a new data point is appended to an in-memory array:

```typescript
type AttentionDataPoint = {
  timestamp: number;       // seconds since call start
  score: number;           // 0–100
  label: 'high' | 'moderate' | 'low';
  distraction: boolean;    // true if alert was triggered this interval
};

const timeline: AttentionDataPoint[] = [];
```

This array powers the live graph in Panel 2. Maximum 900 points (1 hour session at 4s intervals). Array is cleared when the call ends.

---

## 5. Data Flow

```
Student Camera
     │
     ▼ (every 4 seconds)
Offscreen Canvas (320×240)
     │
     ▼
MediaPipe Face Mesh
     │
     ▼
Feature Extraction
  ├─ face_presence
  ├─ head_yaw / head_pitch
  ├─ eye_openness_ratio
  ├─ blink_rate
  └─ iris_deviation
     │
     ▼
Attention Score Formula
  └─ raw_score → smoothed score (0–100)
     │
     ▼
Distraction Check
  └─ if score < 40 for 2+ consecutive intervals → flag distraction
     │
     ▼
WebSocket Message (existing channel)
  └─ { type: "attention_metrics", score, label, distraction, timestamp }
     │
     ▼  (teacher's browser receives)
Teacher UI State (in-memory only)
  ├─ Current score → Overlay indicator
  ├─ Label → Color (green/yellow/red)
  ├─ Distraction flag → Popup alert
  └─ Timeline array → Live graph (Panel 2)
     │
     ▼
Call Ends → All state cleared, nothing persisted
```

---

## 6. Backend Design

### MVP Scope: No backend involvement

All attention processing and display is handled entirely client-side. The existing WebSocket connection carries the metrics messages between student and teacher browsers — no new backend endpoints are required for MVP.

### WebSocket Message Format

The student browser sends this message type through the existing WebSocket channel:

```json
{
  "type": "attention_metrics",
  "payload": {
    "score": 78,
    "label": "high",
    "distraction": false,
    "signals": {
      "face_present": true,
      "head_yaw": 8.2,
      "head_pitch": -5.1,
      "eye_openness": 0.31,
      "blink_rate": 16,
      "iris_deviation": 0.18
    },
    "timestamp": 142
  }
}
```

The teacher browser filters for `type === "attention_metrics"` and updates local React state. All other message types (WebRTC signaling etc.) are unaffected.

### Future Backend (when DB is added)

When the database is implemented, add these endpoints:

```
POST /api/sessions/{session_id}/attention
  Body: { student_id, teacher_id, duration_seconds, avg_score, timeline[] }
  → Store aggregated session summary

GET /api/sessions/{session_id}/attention
  → Retrieve attention summary for a session

GET /api/students/{student_id}/attention/history
  → Longitudinal attention trend for a student
```

Schema (PostgreSQL, for future reference):

```sql
CREATE TABLE attention_sessions (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id      UUID NOT NULL,
  student_id      UUID NOT NULL,
  teacher_id      UUID NOT NULL,
  started_at      TIMESTAMPTZ NOT NULL,
  duration_sec    INTEGER NOT NULL,
  avg_score       FLOAT NOT NULL,
  high_focus_pct  FLOAT,
  mod_focus_pct   FLOAT,
  low_focus_pct   FLOAT,
  distraction_count INTEGER,
  timeline        JSONB,          -- array of AttentionDataPoint
  created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 7. UI/UX Requirements

### Panel 1 — Attention Overlay (on student video tile)

Displayed as a minimal overlay at the bottom of the student's video tile, always visible during the call.

```
┌────────────────────────────────────┐
│                                    │
│        [Student Video Feed]        │
│                                    │
│                                    │
│  ┌──────────────────────────────┐  │
│  │  🟢  High Focus     82%      │  │
│  └──────────────────────────────┘  │
└────────────────────────────────────┘
```

- **Color dot:** Green / Yellow / Red based on label
- **Label text:** "High Focus" / "Moderate Focus" / "Low Focus"
- **Percentage:** Current smoothed score
- **Background:** Semi-transparent dark bar (does not block the video)
- **Update frequency:** Every 4 seconds (smooth transition, not a hard jump)

---

### Distraction Alert

Triggered when: `score < 40` for **2 consecutive intervals** (8 seconds of low focus).  
Dismissed automatically after 6 seconds, or on teacher click.

```
┌─────────────────────────────────────┐
│  ⚠️  Student appears distracted     │
│      Focus dropped below threshold  │
│                              [Dismiss] │
└─────────────────────────────────────┘
```

- Position: Top-right corner of the call view
- Style: Subtle dark popup, non-blocking
- No sound — color change + text only
- Does not repeat for the same distraction event (cooldown: 30 seconds)

---

### Panel 2 — Live Attention Timeline (scrollable / switchable)

Teacher can tap/click a "Details" button on the overlay to switch to Panel 2.

```
┌──────────────────────────────────────────────────┐
│  Attention Timeline                    [← Back]  │
│                                                  │
│  100% ┤                                          │
│       │   ▁▂▃▄▅▆▅▄▃▄▅▆▇▆▅▄▃▂▃▄▅▆▅▆▇▆▅           │
│   50% ┤                                          │
│       │                                          │
│    0% ┤──────────────────────────────────────    │
│       0s        5min       10min       15min     │
│                                                  │
│  ● High Focus   ● Moderate   ● Low               │
└──────────────────────────────────────────────────┘
```

- X-axis: Time elapsed since call start
- Y-axis: Attention score 0–100%
- Line color changes based on score zone (green/yellow/red)
- Distraction events shown as small red markers on the line
- Rendered using **Recharts** (already common in React projects, lightweight)

```bash
npm install recharts
```

---

## 8. Privacy & Ethics

### No Video Storage

- Raw video frames are captured onto an offscreen canvas in the student's browser and immediately discarded after MediaPipe processes them.
- No frame, image, or video clip is ever transmitted or stored.
- The WebSocket only carries computed numeric metrics.

### Local Processing

- All computer vision runs exclusively in the student's browser.
- MediaPipe runs as a WASM module — no data sent to any MediaPipe/Google server.
- The teacher's browser receives numbers only, never video beyond the standard WebRTC stream.

### Child Safety Considerations (ages 6–15)

- No biometric data is stored in MVP scope.
- No emotion, mood, or psychological state is inferred.
- Score labels ("High/Moderate/Low Focus") describe observable behaviour only, not the child's character or capability.
- Teachers must be informed that the score is a **behavioural proxy**, not a clinical measurement.
- A visible indicator should be shown to the student that their attention is being tracked (consent transparency).
- When DB is added: data must be stored under the student's parent/guardian consent model, not the student's own consent (under-13 COPPA / GDPR-K rules apply).

### Ethical Use Guidelines (for onboarding teachers)

- The score is a **teaching aid**, not a performance grade.
- Do not share raw scores with students directly.
- Distraction events reflect environment and session context, not intelligence or effort.

---

## 9. Implementation Roadmap

### Phase 0 — Role Picker Screen
**Goal:** Differentiate teacher and student before the call begins, with no auth.

- [ ] Create `RolePickerScreen.tsx` — two buttons: "I'm a Teacher" / "I'm a Student"
- [ ] Store selected role in React local state (`'teacher' | 'student'`)
- [ ] Show role picker after room is joined, before call UI renders
- [ ] Gate MediaPipe initialisation behind `role === 'student'`
- [ ] Gate attention overlay UI behind `role === 'teacher'`
- [ ] Handle edge cases: both pick Teacher → teacher sees "Waiting for student data…" · both pick Student → MediaPipe runs on both, no UI shown (silent, acceptable for MVP)

---

### Phase 1 — Frame Capture + MediaPipe Setup
**Goal:** Get MediaPipe running in the student's browser during a call.

- [ ] Install `@mediapipe/face_mesh`
- [ ] Create `useAttentionProcessor` hook
- [ ] Implement offscreen canvas frame capture (every 4s via `setInterval`)
- [ ] Initialise FaceMesh with iris refinement enabled
- [ ] Log raw landmark output to console (verification step)
- [ ] Confirm face detection works on a test video stream

---

### Phase 2 — Feature Extraction + Score Calculation
**Goal:** Produce a reliable attention score from landmarks.

- [ ] Implement `extractFeatures(landmarks)` function
  - face_presence, head_yaw, head_pitch, eye_openness, iris_deviation
- [ ] Implement blink detection (state machine: open → closed → open)
- [ ] Implement `computeAttentionScore(features)` with weighted formula
- [ ] Apply exponential moving average smoothing
- [ ] Map score to label (High / Moderate / Low Focus)
- [ ] Unit test the score formula with mock landmark data

---

### Phase 3 — WebSocket Integration
**Goal:** Send metrics from student to teacher in real time.

- [ ] Add `attention_metrics` message type to existing WebSocket handler
- [ ] Student side: emit metrics payload every 4 seconds
- [ ] Teacher side: create `useAttentionReceiver` hook to receive and buffer metrics
- [ ] Implement distraction detection logic (2 consecutive low intervals)
- [ ] Test end-to-end: metrics flow from student browser to teacher browser

---

### Phase 4 — Teacher UI
**Goal:** Render attention data on the teacher's call screen.

- [ ] Build `AttentionOverlay.tsx` — semi-transparent bar on student video tile
- [ ] Implement color indicator + score + label display
- [ ] Build distraction alert popup (auto-dismiss after 6s, 30s cooldown)
- [ ] Install Recharts
- [ ] Build `AttentionPanel.tsx` — live timeline graph (Panel 2)
- [ ] Wire "Details" toggle button between overlay and panel
- [ ] Clear all attention state on call end

---

## 10. Future Improvements

### Real-Time Feedback for Student *(post-MVP)*
A subtle, non-distracting cue on the **student's** screen (e.g. a small pulsing dot) that encourages self-regulation without calling attention from the teacher.

### Improved Head Pose via 3D Estimation *(post-MVP)*
Replace the landmark-ratio-based yaw/pitch approximation with a proper PnP (Perspective-n-Point) solve using MediaPipe's 3D landmark coordinates. More accurate, especially for children who move a lot.

### Session History Dashboard *(when DB is added)*
After auth and DB are implemented, add a teacher dashboard showing per-student attention trends across sessions, with a simple sparkline per student.

### Adaptive Sampling Rate *(optimisation)*
Reduce sampling to every 6–8 seconds if the student has shown consistently high focus for 5+ minutes, reducing CPU load further. Increase back to 4 seconds on any distraction signal.

### Parent & Psychologist Report *(post-MVP)*
PDF export of session attention timeline, average score, and distraction count — shareable with parents or clinical staff with teacher approval.

### TURN Server + Reliability *(infrastructure)*
For production deployment, add a TURN server (e.g. Cloudflare TURN or Twilio's free tier) to ensure WebRTC connections work across strict school/corporate firewalls.

---

*This PRD is scoped for MVP development. All backend persistence sections are forward-looking and should be implemented once auth and database layers are in place.*
