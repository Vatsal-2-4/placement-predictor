# Placify AI — Future Product Requirements

**Document type:** Future-state product requirements  
**Product:** Placify AI  
**Institutional context:** BMS Institute of Technology & Management (BMSIT)  
**Current baseline:** React/TypeScript/Vite frontend, FastAPI service, PostgreSQL prototype database, synthetic data  
**Target:** A student placement-preparation workspace with a separate, carefully governed cohort-insights view

## 1. Product vision

Placify helps students understand and improve their placement preparation. A student should be able to set a goal, practise relevant skills, see evidence of progress, and choose a useful next step. Faculty should be able to understand aggregate preparation needs and offer support without turning prototype predictions into decisions about individuals.

Placify is a preparation and guidance tool. It is not a hiring, eligibility, or student-ranking system.

## 2. Problem

Students often receive preparation material, practice assessments, and placement information in separate places. It can be difficult to tell which skills to work on, whether preparation is progressing, and how reliable a placement-related estimate is.

The current prototype demonstrates several related features, but it uses synthetic records, does not save a student account, and presents several features as separate dashboard sections. The future product should connect these tasks into a guided, transparent experience while treating real student data as a separate, approval-gated phase.

## 3. Users and needs

### Student — primary

- Wants to understand what to practise for a target role or placement goal.
- Needs assessments that explain strengths and gaps, not just a score.
- Wants a manageable action plan and a way to see progress over time.
- Needs plain-language explanations and clear limits on predictions.

### Faculty or placement staff — secondary

- Wants aggregate views of preparation and skill coverage by cohort or department.
- Needs filters and definitions that make data scope and freshness clear.
- Needs to identify topics where students may benefit from support, without automated adverse decisions about individual students.

### Product administrator

- Needs to manage approved content, role access, data sources, and model versions.
- Needs an auditable way to update or withdraw unreliable data and recommendations.

## 4. Product outcomes

1. Students can move from self-assessment to a specific next action in one session.
2. Students can see their own practice history and progress when authenticated accounts are introduced.
3. Students can distinguish practice results, model estimates, and verified placement information.
4. Staff can review aggregate insights with clear cohort, date, and source context.
5. Any future use of real student or placement data has defined approval, privacy, validation, and human-review controls before release.

## 5. Product principles and safeguards

- **Support, not selection:** never rank students or make eligibility, hiring, or support decisions automatically.
- **Explain the evidence:** each score, estimate, company figure, and recommendation identifies its source and limits.
- **Student control:** students can review and correct profile inputs and choose whether to use optional guidance.
- **Human context:** staff use aggregate indicators to offer help; a model does not label a student as a risk.
- **No false precision:** show uncertainty and limitations where a model estimate is displayed; do not imply causal explanations.
- **Privacy by design:** collect only required data, define retention, and restrict access by role before real records are used.
- **No fabricated data:** synthetic examples remain visibly labelled and are never presented as actual BMSIT outcomes.

## 6. Future scope and release phases

### Phase 0 — Project-ready prototype (current submission)

The current submission uses a React frontend, FastAPI API, and PostgreSQL persistence for demo accounts, profile values, assessment attempts, and preparation actions. It retains the predictor, two practice assessments, skill coverage, company summaries, support indicators, and model metrics with synthetic data. Do not connect real student records.

### Phase 1 — Safer, more complete student preparation (next build)

- Add institutional single sign-on only after the identity provider and account policy are approved; the current email/password flow is for demo accounts.
- Add account export and deletion, retention rules, and a reviewed migration process for schema changes.
- Improve assessment drafts, explanations, reviewed content links, and topic-specific practice; current question banks are fixed prototype questions.
- Give the skill library named content owners and review dates; current ideas are examples, not curated links.
- Improve accessibility and run moderated keyboard, screen-reader, and mobile reviews.
- Keep the predictor an optional synthetic demonstration until a separate validation and approval gate is met.

### Phase 2 — Approved institutional pilot (gated)

Begin only after BMSIT approves the data purpose, consent and notice, access roles, retention, security, and evaluation plan.

- Authenticated student accounts and saved preparation progress.
- Staff views limited to authorized users, with aggregate-first reporting and minimum cohort-size protections.
- Approved institutional placement data with documented provenance, time period, definitions, and refresh ownership.
- Model evaluation on appropriately separated data, subgroup checks, calibration and uncertainty review, monitoring, and a documented human-review process.
- A way to correct profile data, report a misleading result, and request help.

### Later / optional

- Verified role or company opportunity catalog with source links and last-updated dates.
- Role-based practice plans based on reviewed skill frameworks.
- Exportable student progress summaries only if privacy and institutional policy permit.

These later capabilities depend on reliable sources, content ownership, and institutional approval. They are not promises of the current prototype.

## 7. Core future journeys

### Student: make a preparation plan

1. Open the student home screen and choose a goal, such as improving technical interview readiness.
2. Review existing assessment results or take a practice assessment.
3. See topic-level feedback with an explanation of what the score measures.
4. Choose or edit a small set of recommended actions.
5. Mark actions complete and return to see progress, if persistent accounts are enabled.

### Student: explore a placement estimate

1. Open the optional predictor and review its purpose and data scope.
2. Enter or confirm profile information and choose whether to include practice scores.
3. Review the estimate with uncertainty, input summary, and limitations together.
4. Use the estimate only as a prompt to explore preparation actions; it does not determine eligibility or outcomes.

### Staff: identify cohort-wide support topics

1. Sign in with an authorized staff role.
2. Select a permitted cohort and time period.
3. Review aggregate preparation or skill trends with source and freshness labels.
4. Use the view to plan workshops or offer support; do not use it to rank or exclude individual students.

## 8. Future functional requirements

### Student workspace

- **FR-1:** Present a student’s chosen goals, available practice, recent progress, and next actions on one home screen.
- **FR-2:** Let students choose, edit, dismiss, and complete suggested preparation actions.
- **FR-3:** Explain how each recommendation follows from a practice result or selected goal.
- **FR-4:** If accounts are introduced, let students inspect and correct saved profile information and understand what is retained.
- **FR-5:** Provide useful empty states for students who have not completed an assessment or chosen a goal.

### Assessments and learning content

- **FR-6:** Show assessment purpose, question count, domains, expected time, and progress before and during an assessment.
- **FR-7:** Give topic-level feedback and explain whether a result measures selected-response practice, practical skill, or another defined construct.
- **FR-8:** Allow a student to retry practice and compare attempts without describing an unvalidated score as a certification.
- **FR-9:** Show owner or review date for curated learning content.

### Predictor and recommendations

- **FR-10:** Keep prediction optional and separate from formal assessment results.
- **FR-11:** Display model purpose, data period, input summary, estimate, uncertainty where validated, and key limitations together.
- **FR-12:** Do not show a prediction if data quality, model status, or required notices are unavailable.
- **FR-13:** Do not expose individual predictions to staff as rankings or decision scores.
- **FR-14:** Recommendations must be actionable, traceable to a stated goal or evidence, and editable by the student.

### Staff insights and governance

- **FR-15:** Restrict staff insights to authorized roles and permitted cohorts.
- **FR-16:** Show aggregation level, data source, date range, and last refresh for every institutional metric.
- **FR-17:** Suppress small cohorts where an individual could be inferred, according to an institution-approved threshold.
- **FR-18:** Keep support indicators descriptive and aggregate-first; no automated risk labels or adverse actions.
- **FR-19:** Record model and data-source versions for displayed estimates and metrics.
- **FR-20:** Provide a process to report data errors and suspend a metric or model when it is misleading.

## 9. Non-functional requirements

- **Accessibility:** target WCAG 2.2 AA, including keyboard operation, visible focus, semantic labels, contrast, reduced-motion support, and screen-reader feedback.
- **Responsive design:** support desktop, tablet, and mobile without horizontal scrolling for core journeys.
- **Privacy and security:** define data minimization, consent or notice, role access, secure storage, retention, deletion, and incident ownership before any real-data pilot.
- **Reliability:** show recoverable errors and do not silently replace missing or stale data with synthetic-looking values.
- **Performance:** keep core student screens responsive on institution-supported devices and networks; define measurable budgets before pilot.
- **Maintainability:** separate user-facing content, design tokens, data access, model serving, and page layout as the product grows beyond the prototype.
- **Auditability:** document data provenance, model version, evaluation period, and material changes.

## 10. Success measures

Define baselines and targets with students and staff before a pilot. Candidate measures:

- Share of first-time students who can identify a useful next action after completing an assessment.
- Assessment completion and repeat-practice rates, segmented only where privacy permits.
- Student-reported clarity and usefulness of feedback.
- Accessibility issues found in moderated keyboard and screen-reader reviews.
- Staff ability to identify a cohort-level workshop need from an aggregate view.
- Data freshness, correction, and misleading-result reports resolved within an agreed service window.

Do not use model accuracy or placement rate alone as evidence that the product improves student outcomes.

## 11. Release gates and open decisions

Before Phase 1: confirm student goals, content owner, assessment review process, and whether the prototype remains session-only.

Before Phase 2: obtain institutional approval for data use, privacy notice, retention, security, user roles, cohort suppression, model validation, fairness review, human oversight, and support escalation.

Still to decide:

- Which placement goals and student segments should the first guided plan support?
- Which BMSIT data sources, if any, may be approved and who owns each source?
- What identity provider and hosting environment would an approved pilot use?
- What minimum cohort size and retention periods meet institutional policy?
- What validated target and calibration standard would justify showing a prediction beyond a synthetic demo?
