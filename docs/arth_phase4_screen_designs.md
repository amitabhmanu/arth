# ARTH Phase 4 - Screen Design Specifications

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase

---

## Table of Contents

1. [Design Principles](#design-principles)
2. [Screen Flow](#screen-flow)
3. [Screen 1: Login/Register](#screen-1-loginregister)
4. [Screen 2: Main Menu](#screen-2-main-menu)
5. [Screen 3: Region Selection](#screen-3-region-selection)
6. [Screen 4: Game Screen (Enhanced)](#screen-4-game-screen-enhanced)
7. [Screen 5: Mentor Selection](#screen-5-mentor-selection)
8. [Screen 6: Relationship Overview](#screen-6-relationship-overview)
9. [Screen 7: Philosophical Profile](#screen-7-philosophical-profile)
10. [Screen 8: World State Overview](#screen-8-world-state-overview)
11. [Screen 9: Time Management](#screen-9-time-management)
12. [Screen 11: Journal](#screen-11-journal)
13. [Screen 12: Insights](#screen-12-insights)
14. [Screen 13: Synthesis Crisis](#screen-13-synthesis-crisis)
15. [Screen 10: Settings](#screen-10-settings)
16. [Component Library](#component-library)
17. [Responsive Design](#responsive-design)
18. [Interaction Patterns](#interaction-patterns)

---

## Design Principles

### Visual Style

- **Minimalist & Contemplative:** Clean interface that doesn't distract from dialogue
- **Readable:** Large, clear text optimized for reading philosophical dialogue
- **Warm & Inviting:** Muted colors that create a calm, thoughtful atmosphere
- **Accessible:** WCAG 2.1 AA compliance for readability and usability
- **Mentor Distinctiveness:** Each mentor has unique visual identity while maintaining overall coherence
- **Spatial Clarity:** Clear visual distinction between regions and locations
- **Change Visibility:** Visual indicators for world state changes are prominent but not intrusive
- **Reflective Space:** Journal and insights should feel like quiet, contemplative spaces
- **Non-Judgmental:** Insights present observations, not evaluations
- **Discoverable:** Patterns and insights should feel like discoveries, not impositions

### Color Palette

```
Primary Colors:
- Background: #F7FAFC (Light Gray)
- Surface: #FFFFFF (White)
- Primary Text: #1A202C (Almost Black)
- Secondary Text: #4A5568 (Dark Gray)

Accent Colors:
- Primary: #4A5568 (Dark Gray)
- Border: #E2E8F0 (Light Border)
- Error: #E53E3E (Red)
- Success: #38A169 (Green)

Mentor-Specific Colors:
- Marcus (Stoic): #718096 (Calm Gray-Blue)
- Kenji (Buddhist): #8B7355 (Earth Tone Brown)
- Sage (Existentialist): #6B46C1 (Deep Purple)
- Lin (Confucian): #2C5282 (Deep Blue)

Region-Specific Colors:
- Mountain Monasteries: #6B7A8F (Muted Blue-Gray)
- Coastal Cities: #D4A574 (Warm Orange-Brown)
- Open Grasslands: #9CAF88 (Soft Green)

Relationship Colors:
- Level 1 (Acquaintance): #CBD5E0 (Light Gray)
- Level 2 (Student): #90CDF4 (Light Blue)
- Level 3 (Friend): #63B3ED (Medium Blue)
- Level 4 (Confidant): #3182CE (Deep Blue)

Time/Attention Colors:
- Available: #38A169 (Green)
- Warning: #D69E2E (Yellow)
- Depleted: #E53E3E (Red)

Phase 4 New Colors:
- Journal: #F5F1E8, #E8E0D3 (Warm paper-like tones)
- Insights: #6B7A8F, #8B9DC3, #A8B5D1 (Thoughtful blues and purples)
- Synthesis: #C19A6B, #B8860B (Tension colors - deep oranges)
- Reflection: #D4C5A9 (Soft, contemplative beige)
- Pattern Visualization: #9CAF88, #6B7A8F (Soft greens and grays)
```

### Typography

- **Body Font:** Inter, system-ui, sans-serif
- **Heading Font:** Inter, system-ui, sans-serif
- **Dialogue Text:** 1.125rem (18px) - Large for readability
- **UI Text:** 1rem (16px) - Standard
- **Small Text:** 0.875rem (14px) - Labels, metadata
- **Journal Entry Text:** 1rem (16px) - Comfortable reading
- **Insight Text:** 1.125rem (18px) - Prominent for insights
- **Reflection Prompt:** 1.25rem (20px) - Emphasis for prompts

### Spacing

- **Container Padding:** 2rem (32px)
- **Component Spacing:** 1.5rem (24px)
- **Element Spacing:** 1rem (16px)
- **Tight Spacing:** 0.5rem (8px)
- **Journal Entry Spacing:** 1.5rem (24px) - Between entries
- **Insight Card Spacing:** 1rem (16px) - Between insight cards
- **Synthesis Section Spacing:** 2rem (32px) - More space for contemplation

### Visual Enhancements for Phase 4

- **Journal Interface:** Paper-like background, readable typography, entry cards
- **Insight Visualization:** Card-based layout, confidence indicators, pattern charts
- **Reflection Prompts:** Prominent display, thoughtful spacing, response areas
- **Synthesis Crisis:** Dramatic but not overwhelming, clear conflict visualization
- **Pattern Analysis:** Charts and graphs, temporal visualization, philosophical alignment displays
- **Reasoning Analysis:** Framework indicators, quality scores, alignment visualization

---

## Screen Flow

```mermaid
graph TD
    A[Start App] --> B{Authenticated?}
    B -->|No| C[Login/Register Screen]
    B -->|Yes| D[Main Menu]
    C -->|Login Success| D
    C -->|Register Success| D
    D --> E[Region Selection]
    D --> F[Game Screen]
    D --> G[Settings]
    D --> H[Mentor Selection]
    D --> I[Relationship Overview]
    D --> J[Philosophical Profile]
    D --> K[World State Overview]
    D --> L[Time Management]
    D --> M[Journal]
    D --> N[Insights]
    F --> M
    F --> N
    F --> O[Synthesis Crisis]
    F --> P[Reflection Prompt]
    M --> Q[Journal Entry Detail]
    M --> R[New Journal Entry]
    N --> S[Insight Detail]
    N --> T[Pattern Visualization]
    O --> F
    P --> M
    E --> F
    F --> H
    F --> K
    F --> L
    F --> U[Save Game]
    F --> V[Return to Menu]
    V --> D
    G --> D
```

### Navigation Enhancements (Phase 4)

**From Game Screen:**
- Access to Journal (new)
- Access to Insights (new)
- Access to Synthesis Crisis (when triggered)
- Reflection prompts appear inline
- Reasoning analysis during choice input

**From Main Menu:**
- Direct access to Journal
- Direct access to Insights
- View unviewed insights count
- View recent journal entries summary

**New Navigation Paths:**
- Game Screen → Reflection Prompt → Journal
- Game Screen → Choice with Reasoning → Reasoning Analysis
- Game Screen → Synthesis Crisis Trigger → Synthesis Crisis Screen
- Journal → New Entry → Journal Editor
- Insights → Pattern Visualization → Detailed Analysis

---

## Screen 1: Login/Register

### Notes

- **Unchanged from Phase 3:** Login/Register screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 2: Main Menu

### Enhanced Features (Phase 4)

**Journal Summary:**
- Recent journal entries preview (last 2-3 entries)
- Total entries count
- Quick link to Journal screen
- "New entry" indicator if auto-entry generated

**Insights Summary:**
- Unviewed insights count badge
- Recent insight preview (most recent)
- Quick link to Insights screen
- Pattern summary (dominant philosophy)

**New Navigation Options:**
- Direct access to Journal
- Direct access to Insights
- Synthesis crisis indicator (if active)

### Visual Enhancements

**Journal Card:**
- Paper-like background color (#F5F1E8)
- Recent entry titles
- Entry count
- "View Journal" button

**Insights Card:**
- Thoughtful blue-purple accent
- Unviewed count badge (prominent)
- Recent insight text preview
- "View Insights" button

---

## Screen 3: Region Selection

### Notes

- **Unchanged from Phase 3:** Region Selection screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 4: Game Screen (Enhanced)

### Enhanced Features (Phase 4)

**Top Navigation Bar:**
- Quick access to Journal (new)
- Quick access to Insights (new)
- Synthesis crisis indicator (if active)
- Reflection prompt indicator (if pending)

**Choice Input Enhancement:**
- Free-text reasoning input option
- Reasoning analysis display (after submission)
- Philosophical framework indicators
- Alignment feedback

**Reflection Prompt Integration:**
- Inline reflection prompts after significant choices
- Prompt appears below dialogue
- Response area with text input
- Link to journal entry

**Synthesis Crisis Trigger:**
- Modal overlay when crisis triggered
- Cannot be dismissed until resolved
- Clear conflict visualization
- Resolution input area

### Component Specifications

**ReasoningInput:**
- Text area for free-text reasoning
- Character counter (max 2000)
- Submit button
- Optional: guided choice still available

**ReasoningAnalysis:**
- Framework detection display
- Confidence scores
- Quality assessment
- Alignment with choice
- Suggestions for improvement

**ReflectionPromptInline:**
- Prominent prompt text
- Response text area
- Submit button
- "Save to Journal" option

---

## Screen 5: Mentor Selection

### Notes

- **Unchanged from Phase 3:** Mentor Selection screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 6: Relationship Overview

### Notes

- **Unchanged from Phase 3:** Relationship Overview screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 7: Philosophical Profile

### Notes

- **Unchanged from Phase 3:** Philosophical Profile screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 8: World State Overview

### Notes

- **Unchanged from Phase 3:** World State Overview screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 9: Time Management

### Notes

- **Unchanged from Phase 3:** Time Management screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Screen 11: Journal

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Journal                            [New Entry]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Search & Filter                               │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [Search entries...]                           │  │
│  │                                                 │  │
│  │  Type: [All ▼]  Category: [All ▼]  Tags: [...]│  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Entry List                                    │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  📝 Meeting with Kenji                   │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  Today I spoke with Kenji at the temple │  │  │
│  │  │  garden. His words about impermanence... │  │  │
│  │  │                                           │  │  │
│  │  │  [Auto] • Dialogue • 2 hours ago        │  │  │
│  │  │  Tags: [buddhism] [kenji] [impermanence] │  │  │
│  │  │  [View Full Entry →]                     │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  ✍️ Reflections on today's journey       │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  I've been thinking about what Kenji... │  │  │
│  │  │                                           │  │  │
│  │  │  [Player] • Reflection • 1 hour ago      │  │  │
│  │  │  Tags: [reflection] [personal]           │  │  │
│  │  │  [View Full Entry →] [Edit]             │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  💭 What does this choice reveal...      │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  [Reflection Prompt]                     │  │  │
│  │  │  "What does this choice reveal about     │  │  │
│  │  │   what you value most?"                   │  │  │
│  │  │                                           │  │  │
│  │  │  [Answer Prompt →]                       │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  Total Entries: 25  |  Showing: 1-10                   │
│  [← Previous]  [Next →]                                │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 1000px
- Centered horizontally
- Padding: 2rem
- Paper-like background (#F5F1E8)

**Search & Filter Section:**
- Search input (full width)
- Filter dropdowns (Type, Category)
- Tag filter chips
- Clear filters button

**Entry List:**
- Chronological order (newest first)
- Entry cards with preview
- Visual distinction: Auto vs Player entries
- Reflection prompts shown inline
- Pagination controls

**Entry Card:**
- Title (bold, 1.125rem)
- Content preview (2-3 lines, truncated)
- Metadata (type, category, timestamp)
- Tags (chips)
- Action buttons (View, Edit if player entry)

**Entry Types:**
- **Auto:** 📝 icon, gray border
- **Player:** ✍️ icon, blue border
- **Reflection:** 💭 icon, beige background
- **Synthesis:** ⚖️ icon, orange border

### Entry Detail View

```
┌─────────────────────────────────────────────────────────┐
│  [← Back to Journal]                                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  📝 Meeting with Kenji                          │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [Auto] • Dialogue • Mountain Monasteries     │  │
│  │  2 hours ago                                    │  │
│  │  Tags: [buddhism] [kenji] [impermanence]       │  │
│  │                                                 │  │
│  │  Today I spoke with Kenji at the temple       │  │
│  │  garden. His words about impermanence made me  │  │
│  │  think deeply about my own attachments...       │  │
│  │                                                 │  │
│  │  [Full content continues...]                   │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Related Entries                               │  │
│  │  ────────────────────────────────────────────  │  │
│  │  • Previous dialogue with Kenji (3 days ago)  │  │
│  │  • Reflection on attachment (1 day ago)      │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### New Entry Editor

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  New Journal Entry                            │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Title                                          │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  Content                                       │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │  Characters: 0 / 10,000                       │  │
│  │                                                 │  │
│  │  Category: [Reflection ▼]                     │  │
│  │  Tags: [Add tag...]                           │  │
│  │                                                 │  │
│  │  [Save Entry]  [Cancel]                       │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### States

**Empty State:**
- "No entries yet" message
- "Write your first entry" button
- Illustration or icon

**Loading State:**
- Skeleton loaders for entry cards
- Spinner during fetch

**Filtered State:**
- "X entries found" message
- Clear filters option
- No results message if empty

### Responsive Behavior

**Mobile:**
- Single column
- Full-width entry cards
- Simplified filters
- Bottom sheet for entry detail

**Tablet:**
- Single column
- Standard card layout
- Side panel for entry detail

**Desktop:**
- Optimal width (1000px)
- Two-column possible for entry list + detail

---

## Screen 12: Insights

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Insights                    [3 New] [Generate]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Filter                                        │  │
│  │  ────────────────────────────────────────────  │  │
│  │  Type: [All ▼]  Viewed: [All ▼]              │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Insights List                                 │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  🔍 Pattern Insight                     │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  You consistently choose actions that   │  │  │
│  │  │  prioritize individual freedom over      │  │  │
│  │  │  social harmony.                        │  │  │
│  │  │                                           │  │  │
│  │  │  Confidence: 87%                         │  │  │
│  │  │  Based on: 8 choices                     │  │  │
│  │  │  Tags: [existentialism] [individualism] │  │  │
│  │  │  [View Details →]                        │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  ⚠️ Contradiction Insight               │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  You said you value stability, but      │  │  │
│  │  │  later chose change over tradition.      │  │  │
│  │  │                                           │  │  │
│  │  │  Confidence: 72%                         │  │  │
│  │  │  [View Details →]                        │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Patterns                                      │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Philosophical Alignment Over Time            │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  │    [Line Chart: Existentialism ↑]      │  │  │
│  │  │    [Line Chart: Stoicism →]            │  │  │
│  │  │    [Line Chart: Buddhism ↓]            │  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  [View Full Analysis →]                       │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 1200px
- Centered horizontally
- Padding: 2rem
- Thoughtful blue-purple background tint

**Filter Section:**
- Insight type filter
- Viewed/unviewed filter
- Sort options

**Insights List:**
- Card-based layout
- Unviewed insights highlighted
- Confidence score displayed
- Supporting data summary
- Expandable detail view

**Pattern Visualization Section:**
- Charts and graphs
- Philosophical alignment over time
- Choice pattern analysis
- Temporal trends

**Insight Card:**
- Type icon (🔍 Pattern, ⚠️ Contradiction, 📈 Growth, 🎯 Alignment)
- Insight text (prominent)
- Confidence score (visual indicator)
- Supporting data count
- Tags
- View details button

### Insight Detail View

```
┌─────────────────────────────────────────────────────────┐
│  [← Back to Insights]                                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  🔍 Pattern Insight                            │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  You consistently choose actions that          │  │
│  │  prioritize individual freedom over social     │  │
│  │  harmony.                                       │  │
│  │                                                 │  │
│  │  Confidence: 87%                                │  │
│  │  Generated: 2 hours ago                        │  │
│  │                                                 │  │
│  │  Supporting Evidence:                          │  │
│  │  • Choice 1: "I choose my own path"           │  │
│  │  • Choice 3: "Individual freedom matters"    │  │
│  │  • Choice 5: "I won't conform"                │  │
│  │                                                 │  │
│  │  Based on: 8 choices over 5 days             │  │
│  │                                                 │  │
│  │  Tags: [existentialism] [individualism]       │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Pattern Visualization

**Philosophical Alignment Chart:**
- Line chart showing alignment scores over time
- Multiple philosophy lines
- Time axis (days/sessions)
- Interactive tooltips

**Choice Pattern Analysis:**
- Bar chart of choice types
- Frequency analysis
- Trend indicators

---

## Screen 13: Synthesis Crisis

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  ⚖️ A Moment of Conflict                       │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  A village needs immediate help, but you've   │  │
│  │  made a promise to meet a mentor at a          │  │
│  │  specific time. Both commitments matter, but   │  │
│  │  you cannot fulfill both.                     │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Conflicting Perspectives                     │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  Lin (Confucianism)                     │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  "Duty to community comes first. The     │  │  │
│  │  │   village needs help now. Your personal  │  │  │
│  │  │   commitments must yield to the greater  │  │  │
│  │  │   good."                                  │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  Marcus (Stoicism)                      │  │  │
│  │  │  ───────────────────────────────────────  │  │  │
│  │  │  "Keep your promises. Maintain your      │  │  │
│  │  │   integrity. Your word is your bond.     │  │  │
│  │  │   Find another way to help the village." │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Resolution                               │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  What will you do?                            │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  Explain your reasoning:                       │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │  Characters: 0 / 1,000                        │  │
│  │                                                 │  │
│  │  Synthesis Approach:                          │  │
│  │  [ ] Prioritize one philosophy                │  │
│  │  [ ] Integrate both perspectives              │  │
│  │  [ ] Question the premise                     │  │
│  │                                                 │  │
│  │  [Resolve Crisis]                              │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Full screen modal overlay
- Cannot be dismissed until resolved
- Centered content
- Max width: 900px
- Tension color background (#C19A6B)

**Crisis Header:**
- Title: "A Moment of Conflict"
- Situation description
- Urgency indicator

**Conflicting Perspectives:**
- Side-by-side or stacked cards
- Each philosophy's position clearly stated
- Mentor name and philosophy
- Visual distinction (colors)

**Resolution Input:**
- Choice input (what will you do)
- Reasoning text area (explain your reasoning)
- Synthesis approach selection
- Character counter
- Submit button

### States

**Triggered State:**
- Modal appears
- Cannot close
- Focus on resolution input

**Resolved State:**
- Success message
- Synthesis score displayed
- Consequences shown
- Return to game screen

### Visual Design

**Tension Colors:**
- Deep oranges (#C19A6B, #B8860B)
- Dramatic but not overwhelming
- Clear conflict visualization

**Philosophy Cards:**
- Each philosophy in distinct color
- Clear separation
- Equal weight given to each position

---

## Screen 10: Settings

### Notes

- **Unchanged from Phase 3:** Settings screen remains the same
- **No Phase 4 enhancements:** This screen does not require changes for Phase 4

---

## Component Library

### New Components (Phase 4)

#### JournalEntryCard

**Purpose:** Display journal entry with preview

**Props:**
```typescript
interface JournalEntryCardProps {
  entry: JournalEntry;
  onView: () => void;
  onEdit?: () => void;
}
```

**Visual:**
- Entry type icon
- Title and content preview
- Metadata (type, category, timestamp)
- Tags as chips
- Action buttons

#### JournalEditor

**Purpose:** Rich text editor for journal entries

**Props:**
```typescript
interface JournalEditorProps {
  entry?: JournalEntry;
  onSave: (entry: Partial<JournalEntry>) => void;
  onCancel: () => void;
}
```

**Visual:**
- Title input
- Rich text content area
- Category selector
- Tag input
- Character counter
- Save/Cancel buttons

#### InsightCard

**Purpose:** Display insight with confidence and details

**Props:**
```typescript
interface InsightCardProps {
  insight: Insight;
  isUnviewed?: boolean;
  onView: () => void;
}
```

**Visual:**
- Insight type icon
- Insight text (prominent)
- Confidence score (visual bar)
- Supporting data count
- Tags
- Unviewed badge

#### PatternVisualization

**Purpose:** Visualize philosophical patterns over time

**Props:**
```typescript
interface PatternVisualizationProps {
  patterns: PatternAnalysis[];
  timeRange: 'week' | 'month' | 'all';
}
```

**Visual:**
- Line charts for philosophical alignment
- Bar charts for choice patterns
- Interactive tooltips
- Time axis
- Legend

#### ReflectionPrompt

**Purpose:** Display reflection prompt with response area

**Props:**
```typescript
interface ReflectionPromptProps {
  prompt: ReflectionPrompt;
  onAnswer: (response: string) => void;
  inline?: boolean;
}
```

**Visual:**
- Prompt text (prominent)
- Response text area
- Submit button
- "Save to Journal" option

#### ReasoningAnalysis

**Purpose:** Display analysis of player's reasoning

**Props:**
```typescript
interface ReasoningAnalysisProps {
  analysis: ReasoningAnalysis;
  choice: string;
}
```

**Visual:**
- Framework detection badges
- Confidence scores
- Quality assessment
- Alignment indicator
- Suggestions

#### SynthesisCrisisView

**Purpose:** Display synthesis crisis with resolution input

**Props:**
```typescript
interface SynthesisCrisisViewProps {
  crisis: SynthesisCrisis;
  onResolve: (resolution: CrisisResolution) => void;
}
```

**Visual:**
- Crisis situation description
- Conflicting philosophy cards
- Resolution input areas
- Synthesis approach selector
- Submit button

### Enhanced Components (Phase 4)

#### GameScreen (Enhanced)

**New Features:**
- Journal access button
- Insights access button
- Reflection prompt inline display
- Reasoning analysis display
- Synthesis crisis modal trigger

#### ChoiceView (Enhanced)

**New Features:**
- Free-text reasoning input option
- Reasoning analysis after submission
- Framework indicators
- Alignment feedback

---

## Responsive Design

### Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Mobile Adaptations

**Journal:**
- Single column layout
- Full-width entry cards
- Simplified filters
- Bottom sheet for entry detail
- Simplified editor

**Insights:**
- Single column
- Full-width insight cards
- Simplified pattern charts
- Bottom sheet for insight detail

**Synthesis Crisis:**
- Full screen modal
- Stacked philosophy cards
- Full-width input areas
- Simplified visualization

### Tablet Adaptations

**Journal:**
- Single column
- Standard card layout
- Side panel for entry detail
- Standard editor

**Insights:**
- Single column
- Standard card layout
- Side panel for insight detail
- Standard charts

**Synthesis Crisis:**
- Centered modal
- Side-by-side philosophy cards (if space)
- Standard input areas

### Desktop Optimizations

**Journal:**
- Optimal width (1000px)
- Two-column possible (list + detail)
- Enhanced editor with formatting
- Hover effects

**Insights:**
- Optimal width (1200px)
- Enhanced pattern visualizations
- Interactive charts
- Hover effects

**Synthesis Crisis:**
- Optimal width (900px)
- Enhanced visualization
- Side-by-side philosophy cards
- Rich input experience

---

## Interaction Patterns

### Journal Entry Creation

**Interaction Flow:**
1. User clicks "New Entry" button
2. Journal editor opens
3. User enters title and content
4. User selects category and adds tags
5. User clicks "Save Entry"
6. Entry saved and appears in list
7. Success feedback shown

**Visual Feedback:**
- Editor opens smoothly
- Character counter updates
- Save button enabled when valid
- Success toast notification
- Entry appears in list with animation

### Insight Generation

**Interaction Flow:**
1. User clicks "Generate Insights" button
2. Loading state shown
3. LLM analyzes player choices
4. Insights generated and displayed
5. Unviewed badge appears
6. User can view insight details

**Visual Feedback:**
- Loading spinner
- Progress indicator
- Insights appear with animation
- Unviewed badge highlighted
- Confidence scores displayed

### Reflection Prompt

**Interaction Flow:**
1. Significant choice made
2. Reflection prompt appears inline
3. User reads prompt
4. User enters response
5. User submits response
6. Response saved to journal (optional)
7. Prompt marked as answered

**Visual Feedback:**
- Prompt slides in smoothly
- Response area highlighted
- Character counter
- Submit button enabled
- Success confirmation

### Reasoning Analysis

**Interaction Flow:**
1. User enters free-text reasoning
2. User submits choice
3. Reasoning analyzed by LLM
4. Analysis displayed
5. Framework indicators shown
6. Quality assessment displayed
7. Suggestions shown (if applicable)

**Visual Feedback:**
- Analysis loading state
- Framework badges appear
- Confidence scores animate
- Quality score displayed
- Suggestions highlighted

### Synthesis Crisis

**Interaction Flow:**
1. Crisis trigger conditions met
2. Modal overlay appears (cannot dismiss)
3. User reads situation and conflicts
4. User enters resolution choice
5. User explains reasoning
6. User selects synthesis approach
7. User submits resolution
8. Synthesis score calculated
9. Consequences shown
10. Return to game screen

**Visual Feedback:**
- Modal appears dramatically
- Philosophy cards highlighted
- Input areas focused
- Submit button enabled when complete
- Success animation
- Score displayed
- Consequences shown

### Pattern Discovery

**Interaction Flow:**
1. User views Insights screen
2. User scrolls to Patterns section
3. User views pattern visualizations
4. User interacts with charts (hover, click)
5. User views detailed analysis

**Visual Feedback:**
- Charts animate on load
- Interactive tooltips
- Hover effects on data points
- Smooth transitions
- Detailed view expands

---

## Conclusion

This screen design specification provides detailed visual and interaction designs for all Phase 4 screens. The designs maintain consistency with Phase 3 while adding new functionality for journal, insights, reflection, and synthesis.

**Key Design Additions:**
1. Journal screen with entry list, detail view, and editor
2. Insights screen with pattern visualization
3. Synthesis Crisis screen with conflict resolution
4. Enhanced Game Screen with reflection prompts and reasoning analysis
5. New components for journal, insights, and synthesis
6. Enhanced navigation with journal and insights access

**Design Principles Maintained:**
- Minimalist and contemplative aesthetic
- Readable dialogue-focused interface
- Warm and inviting color palette
- Accessible and responsive design
- Reflective and non-judgmental presentation
- Discoverable patterns and insights

**Phase 4 Visual Identity:**
- Journal: Paper-like, warm, personal
- Insights: Thoughtful, analytical, discovery-focused
- Synthesis: Dramatic, tension-filled, integrative
- Reflection: Contemplative, spacious, meaningful

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

