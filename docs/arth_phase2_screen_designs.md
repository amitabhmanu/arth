# ARTH Phase 2 - Screen Design Specifications

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase

---

## Table of Contents

1. [Design Principles](#design-principles)
2. [Screen Flow](#screen-flow)
3. [Screen 1: Login/Register](#screen-1-loginregister)
4. [Screen 2: Main Menu](#screen-2-main-menu)
5. [Screen 3: Mentor Selection](#screen-3-mentor-selection)
6. [Screen 4: Game Screen (Enhanced)](#screen-4-game-screen-enhanced)
7. [Screen 5: Relationship Overview](#screen-5-relationship-overview)
8. [Screen 6: Philosophical Profile](#screen-6-philosophical-profile)
9. [Screen 7: Settings](#screen-7-settings)
10. [Component Library](#component-library)
11. [Responsive Design](#responsive-design)
12. [Interaction Patterns](#interaction-patterns)

---

## Design Principles

### Visual Style

- **Minimalist & Contemplative:** Clean interface that doesn't distract from dialogue
- **Readable:** Large, clear text optimized for reading philosophical dialogue
- **Warm & Inviting:** Muted colors that create a calm, thoughtful atmosphere
- **Accessible:** WCAG 2.1 AA compliance for readability and usability
- **Mentor Distinctiveness:** Each mentor has unique visual identity while maintaining overall coherence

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
- Lin (Confucian): #2C5282 (Deep Blue) [Optional]

Relationship Colors:
- Level 1 (Acquaintance): #CBD5E0 (Light Gray)
- Level 2 (Student): #90CDF4 (Light Blue)
- Level 3 (Friend): #63B3ED (Medium Blue)
- Level 4 (Confidant): #3182CE (Deep Blue)
```

### Typography

- **Body Font:** Inter, system-ui, sans-serif
- **Heading Font:** Inter, system-ui, sans-serif
- **Dialogue Text:** 1.125rem (18px) - Large for readability
- **UI Text:** 1rem (16px) - Standard
- **Small Text:** 0.875rem (14px) - Labels, metadata
- **Relationship Level Text:** 0.9375rem (15px) - Medium emphasis

### Spacing

- **Container Padding:** 2rem (32px)
- **Component Spacing:** 1.5rem (24px)
- **Element Spacing:** 1rem (16px)
- **Tight Spacing:** 0.5rem (8px)
- **Card Spacing:** 1rem (16px) - Between mentor cards

### Visual Enhancements for Phase 2

- **Relationship Indicators:** Progress bars, level badges, visual hierarchy
- **Profile Visualization:** Charts, graphs, pattern displays
- **Mentor Cards:** Distinctive styling per mentor with relationship context
- **Navigation Elements:** Clear mentor switching, relationship quick view

---

## Screen Flow

```mermaid
graph TD
    A[Start App] --> B{Authenticated?}
    B -->|No| C[Login/Register Screen]
    B -->|Yes| D[Main Menu]
    C -->|Login Success| D
    C -->|Register Success| D
    D --> E[Game Screen]
    D --> F[Settings]
    D --> G[Mentor Selection]
    D --> H[Relationship Overview]
    D --> I[Philosophical Profile]
    E --> G
    E --> J[Save Game]
    E --> K[Return to Menu]
    G --> E
    H --> E
    I --> E
    J --> E
    K --> D
    F --> D
```

### Navigation Enhancements

**From Game Screen:**
- Access to Mentor Selection (switch mentors)
- Quick view of current relationship level
- Access to Relationship Overview
- Access to Philosophical Profile

**From Main Menu:**
- Direct access to Mentor Selection
- View all relationships at a glance
- View philosophical profile summary

---

## Screen 1: Login/Register

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│                    [ARTH Logo/Title]                    │
│                  "A journey to discover                 │
│                  what gives life meaning"               │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  [Login Tab]  [Register Tab]                   │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Username or Email                             │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  Password                                      │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  ••••••••                               │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  [Show Password] [Forgot Password?]           │  │
│  │                                                 │  │
│  │  [Login Button]                                │  │
│  │                                                 │  │
│  │  ──────────── or ────────────                  │  │
│  │                                                 │  │
│  │  [Continue as Guest]                           │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│              [Footer: About | Privacy]                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Notes

- **Unchanged from Phase 1:** Login/Register screen remains the same
- **No Phase 2 enhancements:** This screen does not require changes for Phase 2

---

## Screen 2: Main Menu

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [ARTH Logo]                    [Settings] [Logout]    │
│                                                         │
│  Welcome back, [Username]                             │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Journey                                  │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [Continue Game]                               │  │
│  │  [New Game]                                    │  │
│  │  [Load Game]                                   │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Relationships (Phase 2)                  │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │  │
│  │  │ Marcus  │  │  Kenji   │  │   Sage   │     │  │
│  │  │ Level 2 │  │ Level 1  │  │  Not Met │     │  │
│  │  │ Student │  │Acquaint. │  │          │     │  │
│  │  └──────────┘  └──────────┘  └──────────┘     │  │
│  │                                                 │  │
│  │  [View All Relationships →]                    │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Philosophical Profile (Phase 2)          │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Dominant Traditions:                          │  │
│  │  ████████░░ Stoicism (45%)                     │  │
│  │  ██████░░░░ Buddhism (30%)                     │  │
│  │  ████░░░░░░ Existentialism (25%)                │  │
│  │                                                 │  │
│  │  [View Full Profile →]                         │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  [Mentor Selection]  [Settings]                │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Enhanced Features (Phase 2)

**Relationship Summary:**
- Quick view of all mentor relationships
- Shows relationship level for each mentor
- "Not Met" indicator for mentors not yet encountered
- Click to view full relationship details

**Philosophical Profile Summary:**
- Top 3 dominant traditions displayed
- Visual progress bars
- Quick alignment scores
- Click to view full profile

**New Navigation Options:**
- Direct access to Mentor Selection
- Direct access to Relationship Overview
- Direct access to Philosophical Profile

---

## Screen 3: Mentor Selection

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Choose a Mentor                    [Profile] │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  [M]                                      │  │  │
│  │  │  Marcus                                   │  │  │
│  │  │  The Stoic Elder                          │  │  │
│  │  │  "Lost everything, found peace"          │  │  │
│  │  │                                           │  │  │
│  │  │  Relationship: Level 2 - Student         │  │  │
│  │  │  Understanding: ████████░░ 45%           │  │  │
│  │  │  Trust:        ██████░░░░ 38%            │  │  │
│  │  │  Impact:       ███████░░░ 42%             │  │  │
│  │  │                                           │  │  │
│  │  │  [Continue Conversation]                 │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  [K]                                      │  │  │
│  │  │  Kenji                                    │  │  │
│  │  │  The Zen Monk                             │  │  │
│  │  │  "Wandering teacher of impermanence"      │  │  │
│  │  │                                           │  │  │
│  │  │  Relationship: Level 1 - Acquaintance    │  │  │
│  │  │  Understanding: ███░░░░░░░ 15%          │  │  │
│  │  │  Trust:        ██░░░░░░░░ 12%            │  │  │
│  │  │  Impact:       ███░░░░░░░ 18%            │  │  │
│  │  │                                           │  │  │
│  │  │  [Continue Conversation]                 │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  [S]                                      │  │  │
│  │  │  Sage                                     │  │  │
│  │  │  The Existentialist Artist                │  │  │
│  │  │  "Creates meaning through expression"     │  │  │
│  │  │                                           │  │  │
│  │  │  Relationship: Not Yet Met                │  │  │
│  │  │                                           │  │  │
│  │  │  [Meet for the First Time]                │  │  │
│  │  └─────────────────────────────────────────┘  │  │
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
- Grid layout: 1-3 columns (responsive)

**Mentor Card:**
- Width: 350px (desktop), full width (mobile)
- Padding: 1.5rem
- Border: 1px solid #E2E8F0
- Border radius: 8px
- Background: White
- Box shadow: Subtle elevation
- Hover: Slight elevation increase

**Card Header:**
- Avatar: Large circle (80px), mentor initial, mentor-specific color
- Name: Large, bold (1.5rem)
- Title: Medium, italic (1rem), muted color
- Description: Small (0.875rem), muted color

**Relationship Section:**
- Relationship Level: Badge with level name and number
- Progress Bars: Three bars (Understanding, Trust, Impact)
- Each bar: Label, progress bar, percentage
- Color coding based on relationship level

**Action Button:**
- Full width within card
- Primary style for "Continue Conversation"
- Secondary style for "Meet for the First Time"
- Disabled state if mentor unavailable

### States

**Not Met State:**
- Grayed out avatar
- "Not Yet Met" text instead of relationship stats
- "Meet for the First Time" button

**Met State:**
- Full color avatar
- Relationship stats displayed
- "Continue Conversation" button

**Current Mentor State:**
- Highlighted border (mentor-specific color)
- "Currently Speaking" badge
- Slightly elevated appearance

### Responsive Behavior

**Desktop (> 1024px):**
- 3-column grid
- Cards side-by-side

**Tablet (768px - 1024px):**
- 2-column grid
- Cards stacked

**Mobile (< 768px):**
- Single column
- Full width cards
- Reduced padding

---

## Screen 4: Game Screen (Enhanced)

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Menu]  [Mentors]  [Relationships]  [Profile]  [Save]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  [M]  Marcus - The Stoic Elder                 │  │
│  │  Relationship: Level 2 - Student               │  │
│  │  Understanding: 45%  Trust: 38%  Impact: 42%   │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Dialogue History (scrollable)                 │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Marcus: "I notice you've been seeking..."     │  │
│  │  You: "I'm searching for meaning in my life"    │  │
│  │  Marcus: "The search for meaning is itself..." │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Current Message                                │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  "But tell me, what do you control in this     │  │
│  │   search? What is truly within your power?"     │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Response                                 │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [ ] I control my actions and choices          │  │
│  │  [ ] I control very little                     │  │
│  │  [ ] I'm not sure what I control               │  │
│  │                                                 │  │
│  │  [Submit Response]                             │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Relationship Update:                          │  │
│  │  Understanding +5  Trust +3  Impact +4         │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Enhanced Features (Phase 2)

**Top Navigation Bar:**
- Quick access to Mentor Selection
- Quick access to Relationship Overview
- Quick access to Philosophical Profile
- Save game button

**Mentor Header:**
- Current mentor avatar and name
- Relationship level badge
- Quick stats (Understanding, Trust, Impact)
- Click to view full relationship details

**Relationship Update Indicator:**
- Appears after dialogue exchanges
- Shows deltas for Understanding, Trust, Impact
- Animated appearance
- Auto-dismisses after 3 seconds

**Mentor Switching:**
- Accessible from top navigation
- Maintains dialogue context
- Shows relationship context for each mentor

### Component Specifications

**Enhanced DialogueView:**
- Includes relationship context display
- Shows relationship updates
- Mentor-specific styling

**RelationshipIndicator:**
- Compact display of current relationship
- Click to expand full details
- Color-coded by level

---

## Screen 5: Relationship Overview

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Your Relationships                  [Profile]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Marcus - The Stoic Elder                      │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Relationship Level: 2 - Student               │  │
│  │  [████████░░░░░░░░░░░░] 42% to Level 3         │  │
│  │                                                 │  │
│  │  Understanding: ████████░░ 45%                 │  │
│  │  Trust:        ██████░░░░ 38%                  │  │
│  │  Impact:       ███████░░░ 42%                  │  │
│  │                                                 │  │
│  │  Progression History:                          │  │
│  │  • Level 1 (Acquaintance) - Jan 10, 2025       │  │
│  │    Trigger: Initial meeting                    │  │
│  │  • Level 2 (Student) - Jan 12, 2025            │  │
│  │    Trigger: 5 meaningful conversations        │  │
│  │                                                 │  │
│  │  [Continue Conversation with Marcus]           │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Kenji - The Zen Monk                           │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Relationship Level: 1 - Acquaintance          │  │
│  │  [████░░░░░░░░░░░░░░░░] 18% to Level 2         │  │
│  │                                                 │  │
│  │  Understanding: ███░░░░░░░ 15%                 │  │
│  │  Trust:        ██░░░░░░░░ 12%                  │  │
│  │  Impact:       ███░░░░░░░ 18%                  │  │
│  │                                                 │  │
│  │  Progression History:                          │  │
│  │  • Level 1 (Acquaintance) - Jan 11, 2025       │  │
│  │    Trigger: Initial meeting                    │  │
│  │                                                 │  │
│  │  [Continue Conversation with Kenji]           │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Sage - The Existentialist Artist               │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Relationship: Not Yet Met                      │  │
│  │                                                 │  │
│  │  [Meet Sage for the First Time]                │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 900px
- Centered horizontally
- Padding: 2rem
- Stacked layout (one relationship card per row)

**Relationship Card:**
- Full width
- Padding: 1.5rem
- Border: 1px solid #E2E8F0
- Border radius: 8px
- Background: White
- Spacing: 1.5rem between cards

**Card Header:**
- Mentor name and title
- Large, bold (1.5rem)
- Mentor-specific accent color

**Relationship Level Section:**
- Level badge: Large, prominent
- Progress to next level: Visual progress bar
- Percentage to next level displayed

**Stats Section:**
- Three progress bars (Understanding, Trust, Impact)
- Each with label, bar, and percentage
- Color-coded by relationship level

**Progression History:**
- Timeline of level changes
- Date and trigger for each progression
- Visual timeline indicator

**Action Button:**
- Full width within card
- Primary style
- Navigates to dialogue with that mentor

---

## Screen 6: Philosophical Profile

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Your Philosophical Profile          [Relations]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Philosophical Alignment                       │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Stoicism:        ████████░░ 45%              │  │
│  │  Buddhism:        ██████░░░░ 30%               │  │
│  │  Existentialism:  ████░░░░░░ 25%               │  │
│  │  Confucianism:    ░░░░░░░░░░  0%               │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Dominant Traditions                           │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  1. Stoicism (45%)                             │  │
│  │     "Your choices often focus on control and   │  │
│  │      accepting what cannot be changed"         │  │
│  │                                                 │  │
│  │  2. Buddhism (30%)                              │  │
│  │     "You show understanding of impermanence    │  │
│  │      and non-attachment"                       │  │
│  │                                                 │  │
│  │  3. Existentialism (25%)                        │  │
│  │     "You value creating your own meaning"       │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Choice Patterns                                │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  • Focus on Control (8 times)                  │  │
│  │    Associated with: Stoicism                   │  │
│  │                                                 │  │
│  │  • Accept Impermanence (5 times)                │  │
│  │    Associated with: Buddhism                    │  │
│  │                                                 │  │
│  │  • Create Meaning (3 times)                     │  │
│  │    Associated with: Existentialism               │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 900px
- Centered horizontally
- Padding: 2rem
- Stacked sections

**Alignment Scores Section:**
- Bar chart visualization
- Each tradition: Label, progress bar, percentage
- Color-coded by tradition
- Sorted by score (highest first)

**Dominant Traditions Section:**
- Top 3 traditions highlighted
- Each with score and brief description
- Visual emphasis (larger text, accent color)

**Choice Patterns Section:**
- List of detected patterns
- Frequency count
- Associated traditions
- Bullet point format

### Visual Enhancements

**Progress Bars:**
- Smooth animations
- Color gradients based on score
- Hover shows exact percentage

**Tradition Cards:**
- Distinct styling per tradition
- Icon or symbol (optional)
- Brief philosophical insight

---

## Screen 7: Settings

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Settings                                     │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Account Settings                               │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Username: [player123]                          │  │
│  │  Email: [player@example.com]                    │  │
│  │  [Change Password]                              │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Game Settings                                  │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Auto-save: [✓] Enabled                         │  │
│  │  Dialogue Speed: [Normal ▼]                    │  │
│  │  Sound Effects: [✓] Enabled                    │  │
│  │  Music: [✓] Enabled                             │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Data Management                                │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [Export Game Data]                             │  │
│  │  [Delete All Data]                              │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  [Logout]                                       │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Notes

- **Unchanged from Phase 1:** Settings screen remains the same
- **No Phase 2 enhancements:** This screen does not require changes for Phase 2

---

## Component Library

### New Components (Phase 2)

#### MentorCard

**Purpose:** Display mentor information with relationship context

**Props:**
```typescript
interface MentorCardProps {
  mentor: Mentor;
  relationship?: RelationshipData;
  isCurrent?: boolean;
  onClick: () => void;
}
```

**Visual:**
- Avatar circle with mentor initial
- Mentor-specific color scheme
- Relationship level badge
- Progress bars for stats
- Action button

#### RelationshipCard

**Purpose:** Display detailed relationship information

**Props:**
```typescript
interface RelationshipCardProps {
  mentorId: string;
  mentorName: string;
  relationship: RelationshipData;
  onContinue?: () => void;
}
```

**Visual:**
- Full relationship stats
- Progression history
- Level progress indicator
- Action button

#### RelationshipProgress

**Purpose:** Show progress bars for Understanding, Trust, Impact

**Props:**
```typescript
interface RelationshipProgressProps {
  understanding: number;
  trust: number;
  impact: number;
  level: RelationshipLevel;
}
```

**Visual:**
- Three horizontal progress bars
- Color-coded by level
- Percentage labels

#### PhilosophicalProfileChart

**Purpose:** Visualize philosophical alignment scores

**Props:**
```typescript
interface PhilosophicalProfileChartProps {
  alignmentScores: Record<string, number>;
  dominantTraditions: Array<{tradition: string; score: number}>;
}
```

**Visual:**
- Bar chart
- Color-coded by tradition
- Sorted by score

#### RelationshipUpdateIndicator

**Purpose:** Show relationship changes after dialogue

**Props:**
```typescript
interface RelationshipUpdateIndicatorProps {
  understandingDelta: number;
  trustDelta: number;
  impactDelta: number;
  onDismiss: () => void;
}
```

**Visual:**
- Toast-style notification
- Delta values with +/- indicators
- Auto-dismiss after 3 seconds
- Smooth animation

### Enhanced Components (Phase 2)

#### DialogueView (Enhanced)

**New Features:**
- Relationship context header
- Relationship update indicators
- Mentor-specific styling
- Cross-mentor reference display

#### GameScreen (Enhanced)

**New Features:**
- Top navigation bar with quick links
- Mentor switching capability
- Relationship quick view
- Profile quick access

---

## Responsive Design

### Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Mobile Adaptations

**Mentor Selection:**
- Single column layout
- Full-width cards
- Stacked relationship stats
- Reduced padding (1rem)

**Relationship Overview:**
- Single column
- Full-width cards
- Simplified progression history
- Touch-friendly buttons

**Philosophical Profile:**
- Single column
- Simplified charts
- Stacked alignment scores
- Condensed pattern list

**Game Screen:**
- Collapsible navigation
- Full-width dialogue area
- Stacked relationship header
- Bottom navigation bar

### Tablet Adaptations

**Mentor Selection:**
- 2-column grid
- Medium-width cards
- Standard spacing

**Relationship Overview:**
- Single column (full width)
- Standard card layout

**Game Screen:**
- Side-by-side layout where possible
- Standard navigation

### Desktop Optimizations

**Mentor Selection:**
- 3-column grid
- Optimal card sizing
- Hover effects

**Relationship Overview:**
- Optimal card width (900px max)
- Enhanced spacing
- Hover interactions

**Game Screen:**
- Multi-column layout
- Enhanced navigation
- Quick access panels

---

## Interaction Patterns

### Mentor Selection

**Interaction Flow:**
1. User clicks mentor card
2. Card highlights (hover state)
3. Click triggers navigation to Game Screen
4. Game Screen loads with selected mentor
5. Relationship context displayed

**Visual Feedback:**
- Hover: Card elevation increases
- Click: Brief highlight animation
- Loading: Spinner on card
- Error: Error message below cards

### Relationship Updates

**Interaction Flow:**
1. User submits dialogue response
2. Relationship update indicator appears
3. Shows deltas for Understanding, Trust, Impact
4. Auto-dismisses after 3 seconds
5. Relationship stats update in background

**Visual Feedback:**
- Smooth slide-in animation
- Color-coded deltas (green for positive)
- Progress bars animate to new values
- Level change: Special animation if level increases

### Mentor Switching

**Interaction Flow:**
1. User clicks "Mentors" in navigation
2. Mentor Selection screen appears
3. User selects different mentor
4. Game Screen reloads with new mentor
5. Dialogue context maintained

**Visual Feedback:**
- Smooth transition animation
- Loading state during switch
- Relationship context updates
- Dialogue history preserved

### Profile Viewing

**Interaction Flow:**
1. User clicks "Profile" in navigation
2. Philosophical Profile screen appears
3. User can view alignment scores
4. User can view choice patterns
5. User can navigate back

**Visual Feedback:**
- Smooth page transition
- Chart animations on load
- Hover effects on tradition cards
- Interactive tooltips

### Relationship Progression

**Interaction Flow:**
1. User reaches relationship threshold
2. Level change notification appears
3. Progression history updates
4. New level unlocks additional content
5. Visual celebration (subtle)

**Visual Feedback:**
- Level badge updates
- Progress bar resets
- Progression history entry added
- Unlock notification (if applicable)

### Cross-Mentor References

**Interaction Flow:**
1. User reaches Relationship Level 3+ with a mentor
2. Mentor mentions other mentors in dialogue
3. Reference appears naturally in dialogue
4. User can click to view that mentor's relationship

**Visual Feedback:**
- Subtle highlight on mentor name
- Tooltip on hover
- Click navigates to relationship overview

---

## Conclusion

This screen design specification provides detailed visual and interaction designs for all Phase 2 screens. The designs maintain consistency with Phase 1 while adding new functionality for multiple mentors, relationships, and philosophical profiles.

**Key Design Additions:**
1. Mentor Selection screen with relationship context
2. Enhanced Game Screen with relationship indicators
3. Relationship Overview screen with detailed stats
4. Philosophical Profile screen with visualizations
5. New components for relationship and profile display
6. Enhanced navigation and quick access features

**Design Principles Maintained:**
- Minimalist and contemplative aesthetic
- Readable dialogue-focused interface
- Warm and inviting color palette
- Accessible and responsive design

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

