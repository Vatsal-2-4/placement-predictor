# Placify AI — Future Design Specification

**Document type:** Future-state product design  
**Product:** Placify AI  
**Audience:** Students first; authorized faculty and placement staff second  
**Current implementation:** React/TypeScript/Vite frontend, FastAPI API, PostgreSQL prototype persistence  
**Future direction:** A calm, accessible preparation workspace that can grow into an approved institutional pilot

## 1. Product experience

Placify should feel like a practical campus service that helps students prepare. Its visual identity should come from clear hierarchy, useful feedback, and real BMSIT context—not from generic AI decoration.

Students should be able to scan the home screen, understand their preparation status, and choose one next action. Staff should see well-scoped aggregate insights with visible data provenance. A prediction should always look like an optional estimate, never a verdict.

## 2. Experience principles

1. **Put the next useful action first.** Give each screen one clear primary task.
2. **Show context with every number.** Include units, cohort or personal scope, date range, source, and limitations where relevant.
3. **Make progress understandable.** Explain practice feedback in terms a student can act on.
4. **Keep students in control.** Let them edit goals and profile information and choose whether to use optional recommendations.
5. **Respect the stakes.** Keep individual predictions out of staff ranking and decision workflows.
6. **Use the institution honestly.** Show only approved BMSIT identity assets and verified institutional data.

## 3. Brand and visual direction

The current prototype uses a dark, gradient-heavy dashboard, repeated metric and feature cards, emoji decoration, tracked uppercase eyebrow text, and a hand-built BMS badge. The future interface should remove these treatments and build a distinct identity around student preparation and campus context.

Use official BMSIT logo files and brand colors only after an institutional source confirms them. Until then, use the Placify wordmark as plain text and a provisional neutral palette. Do not draw or imply an official crest or badge.

### Provisional color tokens

These values are for the future product concept and are not approved BMSIT brand colors.

| Token | Value | Intended use |
|---|---|---|
| `page` | `#F6F7F5` | Main page background |
| `surface` | `#FFFFFF` | Primary panels and forms |
| `surface-subtle` | `#EEF1EF` | Quiet grouping and selected items |
| `text-primary` | `#1E2927` | Main text and values |
| `text-secondary` | `#586561` | Supporting text |
| `text-muted` | `#74807B` | Metadata, only where contrast remains sufficient |
| `border` | `#D9E0DC` | Separators and outlines |
| `accent` | `#27685F` | Primary actions, selection, and key chart series |
| `accent-soft` | `#E5F0ED` | Selected backgrounds |
| `success` | `#28724F` | Positive state, paired with a label |
| `warning` | `#8A5B17` | Caution state, paired with a label |
| `danger` | `#A4433D` | Error state, paired with a label |

Use color alongside text or icons with accessible names. Avoid gradients, glows, colored shadows, and rainbow chart scales.

## 4. Type and spacing

- Use a system sans-serif font stack for the prototype and future web implementation.
- Use 28–32 px / 600 weight for page titles, 20–24 px / 600 for section titles, and 16–18 px / 600 for card titles.
- Use 14–16 px body and input text with 1.45–1.6 line height.
- Use 12–13 px metadata only when legible at the required contrast.
- Avoid 800–900 weights, widely tracked uppercase labels, and small negative letter spacing.
- Use a 4 px spacing base: 4, 8, 12, 16, 24, 32, 40 px.
- Use a consistent 8–12 px radius for panels and controls. Prefer borders over shadows.
- Align labels, values, units, and chart annotations to a consistent grid.

## 5. Information architecture

### Student navigation

- Home
- My preparation
- Assessments
- Skills and resources
- Placement estimate (optional, label as a demo while using synthetic data)
- Profile and privacy

### Staff navigation

- Cohort overview
- Skill coverage
- Assessment themes
- Data and model information

Staff navigation is a future pilot feature and must be permission-gated. Do not expose individual student estimates or support flags in a staff list.

## 6. Responsive layout

- **Desktop:** persistent narrow navigation, a main content area up to about 1,280 px, and an optional contextual side panel only when it helps complete the current task.
- **Tablet:** compact or collapsible navigation; use two columns only for related content.
- **Mobile:** single-column content and full-width primary actions; no core journey should depend on a hover state or horizontal chart scrolling.
- Keep page titles and first task visible near the top. Do not add a decorative hero band that pushes useful content below the fold.

## 7. Screen specifications

### 7.1 Student home

**Purpose:** Orient the student and provide a clear next action.

**Content order:**

1. Greeting-free page title: “Your placement preparation”.
2. Brief context: selected goal, or a prompt to choose one.
3. One primary action, such as “Continue assessment” or “Choose a goal”.
4. Compact progress summary: completed practice, saved plan actions, and last activity where available.
5. A short list of suggested next steps, each linked to its reason and resource.
6. A clear academic-prototype or data-source notice when the environment uses synthetic data.

**Layout:** Put the primary next action in the main column. Use a compact progress panel beside it on wide screens. Avoid a row of four equal, decorative KPI cards.

**States:** New student, no goal, no completed assessments, incomplete plan, returning student, stale content, and load error.

### 7.2 My preparation

**Purpose:** Let the student choose goals and manage an action plan.

- Show each goal with a plain-language description and optional target date.
- Keep the plan short and editable; each action has an action verb, reason, resource, and completion control.
- Distinguish student-selected actions from system suggestions.
- Show progress without implying a placement guarantee.
- If account persistence is not enabled, disclose that changes last only for the current session.

### 7.3 Assessment flow

**Before starting:** State the assessment purpose, topic coverage, question count, expected time if known, and what the score measures.

**During:** Show answered-question progress, group content in manageable sections, allow review before submission, and preserve answers for the active session. Keep keyboard navigation and focus order predictable.

**After:** Show the score with its denominator, topic-level feedback, answer explanations, and suggested practice. Clearly state that a multiple-choice or scenario selection score is not a certification or a measure of spoken communication.

**States:** Not started, in progress, unanswered items, submitted, review available, and submission error.

### 7.4 Skills and resources

- Show a browsable skill list connected to the student’s chosen goal or assessment feedback.
- Give each resource a title, short description, source, owner, and review date.
- Mark unavailable or stale resources clearly; do not show fabricated links or recommendations.
- Use simple progress indicators only when the underlying activity is recorded.

### 7.5 Optional placement estimate

- Introduce purpose and data scope before the inputs.
- Group inputs into academics, projects and experience, practice scores, and skills.
- Label optional fields and state how values are used.
- Show output in a compact result panel with “estimate” language, input summary, model/data version, and limitations.
- Include uncertainty only when the model has been evaluated to support it; never invent confidence ranges.
- Do not use red/green scoring, a pass/fail treatment, or a gauge that makes the estimate look certain.
- Keep suggested preparation actions visually separate from the estimated probability and salary.
- In synthetic-data mode, label the entire result “Synthetic demonstration” and explain that it does not predict a real BMSIT outcome.

### 7.6 Staff cohort overview

**Future pilot only.** Show aggregate trends for an authorized cohort and period. Put filters and data scope at the top, followed by a small number of explanatory charts and actions staff can take, such as planning a workshop. Suppress small cohorts according to an institution-approved threshold. Do not include student-level risk labels or sortable prediction tables.

### 7.7 Data and model information

- Provide a plain-language explanation of data source, coverage period, missingness, and last refresh.
- Show model purpose, version, evaluation approach, known limitations, and owner.
- Distinguish demonstration metrics from approved pilot metrics.
- Provide a clear status when data or model validation is incomplete; hide unsupported outputs rather than implying they are ready.

## 8. Component behavior

### Buttons

- One solid accent primary button per main task area.
- Secondary buttons use a neutral outline or text treatment.
- Use clear verbs: “Start assessment”, “Save plan”, “Review answers”.
- Include hover, pressed, disabled, and visible keyboard-focus states.

### Forms

- Keep labels persistently visible; do not rely on placeholder text.
- Show units and valid ranges in the field label or helper text.
- Validate close to the field and preserve valid entries after errors.
- Group long forms and provide progress or a review step.

### Cards and status

- Use cards only to group related actions or content, not as decoration around every widget.
- Use restrained borders and consistent padding.
- Pair status color with a word label and accessible icon where needed.
- Avoid emoji as navigation icons or status marks. Use a single line-icon family if icons improve recognition.

### Charts and tables

- Prefer direct labels, clear units, neutral gridlines, and one accent series.
- Add source, scope, date range, and synthetic/verified label near each chart.
- Do not rely on color alone to distinguish categories.
- Make table headings meaningful and numeric columns consistently aligned.
- On small screens, provide a readable summary or alternate view rather than forcing wide chart interaction.

## 9. Content and trust language

- Prefer “practice”, “preparation”, “estimate”, “synthetic example”, and “verified source”.
- Avoid claims such as “guaranteed placement”, “AI knows your chances”, or “risk student”.
- Explain recommendations in a short sentence: “Suggested because your SQL practice score was lower than your other topics.”
- Identify data freshness and model status in plain language.
- Keep caveats next to the output they qualify, not only in a footer or documentation page.

## 10. Accessibility and interaction

- Target WCAG 2.2 AA for the future web experience.
- Support keyboard-only journeys, logical focus order, visible focus rings, semantic headings, and announced form errors and result updates.
- Maintain text contrast and avoid small low-contrast metadata.
- Respect reduced-motion preferences; default to no decorative motion.
- Do not use color, shape, or position as the only signal for progress, status, or meaning.
- Test key student journeys at mobile widths and with screen-reader and keyboard users before an institutional pilot.

## 11. Current implementation and remaining design work

The React/FastAPI submission now uses the proposed neutral palette, task-based navigation, persistent student progress, and synthetic-data notices. The old Streamlit `app.py` remains as a reference prototype and is not the primary app.

Remaining design work before a real institutional pilot:

- Replace demo email/password authentication with the institution-approved identity provider.
- Add account deletion, privacy and retention screens, and explain what profile information is saved.
- Verify official BMSIT identity assets and brand colors before adding them.
- Review focus order, screen-reader announcements, contrast, keyboard operation, and mobile layouts with people using assistive technology.
- Replace example resource cards with reviewed content that has a source, owner, and review date.
- Keep real institutional data and validated model output behind the approval gates in `prd.md`.

## 12. Design review checklist

- [ ] A student can identify the next useful action without scanning a wall of metrics.
- [ ] Estimates look optional and uncertain, not like pass/fail decisions.
- [ ] Practice feedback says what was measured and what to practise next.
- [ ] Every cohort metric shows scope, date range, and source.
- [ ] Synthetic data is unmistakable wherever it appears.
- [ ] Staff views are aggregate-first and do not rank students.
- [ ] BMSIT identity assets are approved or omitted.
- [ ] Contrast, keyboard focus, responsive behavior, and screen-reader states are reviewed.
