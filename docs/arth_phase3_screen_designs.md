# ARTH Phase 3 - Screen Design Specifications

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
7. [Screen 5: Mentor Selection (Enhanced)](#screen-5-mentor-selection-enhanced)
8. [Screen 6: Relationship Overview](#screen-6-relationship-overview)
9. [Screen 7: Philosophical Profile](#screen-7-philosophical-profile)
10. [Screen 8: World State Overview](#screen-8-world-state-overview)
11. [Screen 9: Time Management](#screen-9-time-management)
12. [Screen 10: Settings](#screen-10-settings)
13. [Component Library](#component-library)
14. [Responsive Design](#responsive-design)
15. [Interaction Patterns](#interaction-patterns)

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

Region-Specific Colors (Phase 3):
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
```

### Typography

- **Body Font:** Inter, system-ui, sans-serif
- **Heading Font:** Inter, system-ui, sans-serif
- **Dialogue Text:** 1.125rem (18px) - Large for readability
- **UI Text:** 1rem (16px) - Standard
- **Small Text:** 0.875rem (14px) - Labels, metadata
- **Region Name:** 1.25rem (20px) - Medium emphasis
- **Attention Points:** 1.5rem (24px) - Prominent display

### Spacing

- **Container Padding:** 2rem (32px)
- **Component Spacing:** 1.5rem (24px)
- **Element Spacing:** 1rem (16px)
- **Tight Spacing:** 0.5rem (8px)
- **Card Spacing:** 1rem (16px) - Between region/mentor cards
- **Map Spacing:** 2rem (32px) - Between region map elements

### Visual Enhancements for Phase 3

- **Region Indicators:** Visual map, region cards, location markers
- **World State Visualization:** Change indicators, history timeline, consequence feedback
- **Time Management Display:** Always-visible attention points, activity costs, warnings
- **Consequence Feedback:** Toast notifications, visual change markers, state comparison
- **Navigation Elements:** Region switching, location selection, travel confirmation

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
    E --> F
    E --> M[Select Location]
    M --> F
    F --> H
    F --> N[Travel to Region]
    F --> O[Save Game]
    F --> P[Return to Menu]
    N --> E
    H --> F
    I --> F
    J --> F
    K --> F
    L --> F
    O --> F
    P --> D
    G --> D
```

### Navigation Enhancements (Phase 3)

**From Game Screen:**
- Access to Region Selection (travel between regions)
- Access to Location Selection (within current region)
- Quick view of current region and location
- Access to World State Overview
- Access to Time Management
- Access to Mentor Selection (switch mentors)
- Quick view of current relationship level
- Access to Relationship Overview
- Access to Philosophical Profile

**From Main Menu:**
- Direct access to Region Selection
- View current region at a glance
- View world state summary
- View time/attention status
- Direct access to Mentor Selection
- View all relationships at a glance
- View philosophical profile summary

**New Navigation Paths:**
- Region Selection → Location Selection → Game Screen
- Game Screen → Travel → Region Selection
- Game Screen → World State → World State Overview
- Game Screen → Time → Time Management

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

- **Unchanged from Phase 2:** Login/Register screen remains the same
- **No Phase 3 enhancements:** This screen does not require changes for Phase 3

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
│  │  Current Location (Phase 3)                    │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  🏔️ Mountain Monasteries                      │  │
│  │  Location: Temple Garden                      │  │
│  │                                                 │  │
│  │  Attention Points: 3/5 remaining              │  │
│  │  [█████░░░░]                                   │  │
│  │                                                 │  │
│  │  [Travel to Another Region →]                  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  World State (Phase 3)                         │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Recent Changes:                               │  │
│  │  • New meditation path cleared (Mountain)     │  │
│  │  • Market activity increased (Coastal)        │  │
│  │                                                 │  │
│  │  [View Full World State →]                     │  │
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
│  │  [Region Selection]  [Mentor Selection]        │  │
│  │  [Time Management]  [Settings]                │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Enhanced Features (Phase 3)

**Current Location Section:**
- Shows current region with icon/emoji
- Shows current location within region
- Displays attention points remaining
- Visual progress bar for attention points
- Quick link to travel to another region

**World State Summary:**
- Recent changes displayed as bullet list
- Shows which region was affected
- Quick link to full world state view
- Visual indicators for regions with changes

**New Navigation Options:**
- Direct access to Region Selection
- Direct access to Time Management
- Direct access to World State Overview

### Visual Enhancements

**Region Display:**
- Region icon/emoji (🏔️ Mountain, 🏛️ Coastal, 🌾 Grasslands)
- Region-specific color accent
- Location name in smaller text below region

**Attention Points Display:**
- Large, prominent number (3/5)
- Visual progress bar
- Color-coded (green/yellow/red based on remaining)
- Warning if low (< 2 remaining)

---

## Screen 3: Region Selection

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Choose a Region                    [Time: 3/5]│
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  World Map                                      │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │         ┌─────────────────────┐                │  │
│  │         │  🏔️                │                │  │
│  │         │  Mountain           │                │  │
│  │         │  Monasteries        │                │  │
│  │         │  [Current]          │                │  │
│  │         │  ✨ New path        │                │  │
│  │         └─────────────────────┘                │  │
│  │                                                 │  │
│  │  ┌─────────────────────┐                       │  │
│  │  │  🏛️                │                       │  │
│  │  │  Coastal            │                       │  │
│  │  │  Trade Cities        │                       │  │
│  │  │  [Travel: 1 point]   │                       │  │
│  │  └─────────────────────┘                       │  │
│  │                                                 │  │
│  │         ┌─────────────────────┐                │  │
│  │         │  🌾                │                │  │
│  │         │  Open              │                │  │
│  │         │  Grasslands        │                │  │
│  │         │  [Travel: 1 point]  │                │  │
│  │         └─────────────────────┘                │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Region Details                                │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  🏔️ Mountain Monasteries                      │  │
│  │  "Ancient Buddhist temples nestled in misty    │  │
│  │   peaks"                                       │  │
│  │                                                 │  │
│  │  Philosophy: Buddhism                          │  │
│  │  Mentor: Kenji                                 │  │
│  │                                                 │  │
│  │  Locations:                                    │  │
│  │  • Temple Garden [Current]                    │  │
│  │  • Meditation Hall                            │  │
│  │                                                 │  │
│  │  Recent Changes:                               │  │
│  │  ✨ New meditation path cleared                │  │
│  │                                                 │  │
│  │  [Enter Region]                                │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 1400px
- Centered horizontally
- Padding: 2rem
- Two-column layout: Map (left) + Details (right)

**World Map Section:**
- Visual representation of regions
- Region cards arranged spatially
- Current region highlighted
- Visual indicators for regions with changes (✨)
- Travel cost displayed on each region card
- Click to select region

**Region Card (on map):**
- Width: 200px
- Padding: 1rem
- Border: 2px solid (region-specific color)
- Border radius: 8px
- Background: White with region-specific tint
- Icon/emoji: Large (2rem)
- Region name: Bold (1.25rem)
- Current indicator: Badge
- Change indicator: Sparkle icon (✨)
- Travel cost: Small text

**Region Details Section:**
- Width: 400px
- Padding: 1.5rem
- Border: 1px solid #E2E8F0
- Border radius: 8px
- Background: White
- Shows selected region information
- Lists available locations
- Shows recent changes
- Action button to enter region

### States

**Current Region State:**
- Highlighted border (thicker, region color)
- "Current" badge
- Cannot travel to current region
- Shows current location

**Other Regions State:**
- Standard border
- Travel cost displayed
- Clickable to travel
- Shows if changes exist

**Unavailable State:**
- Grayed out
- "Not yet available" text
- Disabled interaction

### Responsive Behavior

**Desktop (> 1024px):**
- Two-column layout (Map + Details)
- Side-by-side display

**Tablet (768px - 1024px):**
- Stacked layout
- Map on top, details below
- Smaller region cards

**Mobile (< 768px):**
- Single column
- Map simplified or hidden
- Details full width
- List view instead of map

---

## Screen 4: Game Screen (Enhanced)

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Menu]  [Regions]  [Mentors]  [World]  [Time]  [Save]│
│                                                         │
│  🏔️ Mountain Monasteries  |  Temple Garden  |  ⚡ 3/5  │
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
│  │  Cost: 1 attention point                       │  │
│  │  [Submit Response]                             │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  ✨ World Change: New meditation path cleared │  │
│  │  Relationship Update: +5 Understanding        │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Enhanced Features (Phase 3)

**Top Navigation Bar:**
- Quick access to Region Selection
- Quick access to Mentor Selection
- Quick access to World State Overview
- Quick access to Time Management
- Save game button

**Region/Location Header:**
- Current region with icon
- Current location name
- Attention points display (always visible)
- Color-coded attention points (green/yellow/red)

**Mentor Header:**
- Current mentor avatar and name
- Relationship level badge
- Quick stats (Understanding, Trust, Impact)
- Click to view full relationship details

**Activity Cost Indicator:**
- Shows attention point cost before action
- Warning if insufficient points
- Disabled state if can't afford

**World Change Indicator:**
- Appears after choices that affect world state
- Shows what changed and where
- Visual sparkle icon (✨)
- Auto-dismisses after 5 seconds

**Relationship Update Indicator:**
- Appears after dialogue exchanges
- Shows deltas for Understanding, Trust, Impact
- Animated appearance
- Auto-dismisses after 3 seconds

### Component Specifications

**Enhanced DialogueView:**
- Includes region context display
- Shows relationship updates
- Shows world state updates
- Mentor-specific styling
- Region-specific background tint

**RegionIndicator:**
- Compact display of current region and location
- Click to open region selection
- Visual change indicators

**AttentionPointsDisplay:**
- Always visible in header
- Large, prominent number
- Visual progress bar
- Color-coded warnings
- Click to open time management

**ConsequenceFeedback:**
- Toast-style notification
- Shows world changes
- Shows which region affected
- Visual change indicator

---

## Screen 5: Mentor Selection (Enhanced)

### Notes

- **Enhanced from Phase 2:** Mentor Selection screen now includes region context
- **New Features:** Shows which mentors are available in current region
- **Layout:** Similar to Phase 2, with region filter/indicator

### Enhanced Features (Phase 3)

**Region Context:**
- Shows current region at top
- Filters mentors by region (if applicable)
- Shows mentor's primary region
- Indicates if mentor is in current region

**Location Context:**
- Shows current location
- Some mentors may only be available at specific locations

---

## Screen 6: Relationship Overview

### Notes

- **Unchanged from Phase 2:** Relationship Overview screen remains the same
- **No Phase 3 enhancements:** This screen does not require changes for Phase 3

---

## Screen 7: Philosophical Profile

### Notes

- **Unchanged from Phase 2:** Philosophical Profile screen remains the same
- **No Phase 3 enhancements:** This screen does not require changes for Phase 3

---

## Screen 8: World State Overview

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  World State Overview                 [Time]  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Global State                                  │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Days Passed: 5                                │  │
│  │  Global Mood: Contemplative                    │  │
│  │  Major Events: None                            │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Region States                                 │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  🏔️ Mountain Monasteries                      │  │
│  │  ────────────────────────────────────────────  │  │
│  │  Mood: Peaceful                                │  │
│  │  Temple Attitude: Welcoming                   │  │
│  │                                                 │  │
│  │  Recent Changes:                               │  │
│  │  ✨ New meditation path cleared (2 days ago)  │  │
│  │  • Temple understanding increased (1 day ago) │  │
│  │                                                 │  │
│  │  [View Region Details →]                      │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  🏛️ Coastal Trade Cities                      │  │
│  │  ────────────────────────────────────────────  │  │
│  │  Mood: Busy                                    │  │
│  │  Market Activity: High                        │  │
│  │                                                 │  │
│  │  Recent Changes:                               │  │
│  │  • Market activity increased (3 days ago)     │  │
│  │                                                 │  │
│  │  [View Region Details →]                      │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Pending Consequences                          │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  • Building completion (scheduled: tomorrow)   │  │
│  │  • Trade route change (scheduled: 3 days)     │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 1000px
- Centered horizontally
- Padding: 2rem
- Stacked sections

**Global State Section:**
- Overview of world-wide state
- Days passed counter
- Global mood indicator
- Major events list

**Region States Section:**
- One card per region
- Shows region mood and key metrics
- Lists recent changes with timestamps
- Visual change indicators (✨)
- Link to detailed region view

**Pending Consequences Section:**
- List of scheduled consequences
- Shows when they will trigger
- Type of consequence indicated

---

## Screen 9: Time Management

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]  Time & Attention Management                  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Current Status                                 │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Attention Points: 3 / 5                      │  │
│  │  [█████░░░░]                                   │  │
│  │                                                 │  │
│  │  Current Date: Day 5                           │  │
│  │  Next Reset: Tomorrow                         │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Today's Activities                             │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  • Dialogue with Marcus (Mountain) - 1 point   │  │
│  │    [2 hours ago]                                │  │
│  │                                                 │  │
│  │  • Travel to Coastal Cities - 1 point         │  │
│  │    [1 hour ago]                                │  │
│  │                                                 │  │
│  │  • Exploration (Market Square) - 1 point      │  │
│  │    [30 minutes ago]                            │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Activity Costs                                │  │
│  │  ────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Dialogue: 1 point                            │  │
│  │  Travel: 1 point                               │  │
│  │  Exploration: 1 point                         │  │
│  │  Reflection: 0 points (unlimited)             │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  [Rest to Reset Day] (Admin/Testing)           │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Container:**
- Max width: 800px
- Centered horizontally
- Padding: 2rem
- Stacked sections

**Current Status Section:**
- Large attention points display
- Visual progress bar
- Current date and reset information
- Color-coded based on remaining points

**Today's Activities Section:**
- Chronological list of activities
- Shows activity type, location, and cost
- Timestamp for each activity
- Running total of points used

**Activity Costs Section:**
- Reference guide for activity costs
- Clear indication of which activities cost points
- Notes on unlimited activities

---

## Screen 10: Settings

### Notes

- **Unchanged from Phase 2:** Settings screen remains the same
- **No Phase 3 enhancements:** This screen does not require changes for Phase 3

---

## Component Library

### New Components (Phase 3)

#### RegionCard

**Purpose:** Display region information with state context

**Props:**
```typescript
interface RegionCardProps {
  region: Region;
  isCurrent?: boolean;
  hasChanges?: boolean;
  travelCost?: number;
  onClick: () => void;
}
```

**Visual:**
- Region icon/emoji
- Region name and description
- Current indicator badge
- Change indicator (✨)
- Travel cost display
- Region-specific color scheme

#### RegionMap

**Purpose:** Visual map showing all regions

**Props:**
```typescript
interface RegionMapProps {
  regions: Region[];
  currentRegionId: string | null;
  onRegionSelect: (regionId: string) => void;
}
```

**Visual:**
- Spatial arrangement of regions
- Current region highlighted
- Visual change indicators
- Click to select region

#### AttentionPointsDisplay

**Purpose:** Show remaining attention points

**Props:**
```typescript
interface AttentionPointsDisplayProps {
  remaining: number;
  total: number;
  onClick?: () => void;
}
```

**Visual:**
- Large number display (3/5)
- Visual progress bar
- Color-coded (green/yellow/red)
- Warning state if low

#### ConsequenceFeedback

**Purpose:** Show world state changes after choices

**Props:**
```typescript
interface ConsequenceFeedbackProps {
  changes: Array<{
    regionId: string;
    description: string;
    type: 'immediate' | 'short_term' | 'long_term';
  }>;
  onDismiss: () => void;
}
```

**Visual:**
- Toast-style notification
- Sparkle icon (✨)
- List of changes
- Auto-dismiss after 5 seconds
- Smooth animation

#### WorldStateCard

**Purpose:** Display region state with changes

**Props:**
```typescript
interface WorldStateCardProps {
  regionId: string;
  regionName: string;
  state: RegionStateData;
  onViewDetails: () => void;
}
```

**Visual:**
- Region header with icon
- State metrics
- Recent changes list
- Timestamps
- Link to details

#### TimeAllocationView

**Purpose:** Display time/attention allocation

**Props:**
```typescript
interface TimeAllocationViewProps {
  allocation: TimeAllocationData;
  onReset?: () => void;
}
```

**Visual:**
- Current status display
- Activity list
- Cost reference
- Reset button (admin)

### Enhanced Components (Phase 3)

#### GameScreen (Enhanced)

**New Features:**
- Region/location header
- Attention points display
- World state update indicators
- Region-specific styling
- Travel navigation

#### DialogueView (Enhanced)

**New Features:**
- Region context in dialogue
- Activity cost display
- World change feedback
- Region-specific background

---

## Responsive Design

### Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Mobile Adaptations

**Region Selection:**
- Single column layout
- List view instead of map
- Full-width region cards
- Simplified details
- Reduced padding (1rem)

**Game Screen:**
- Collapsible navigation
- Full-width dialogue area
- Stacked region/attention header
- Bottom navigation bar
- Simplified world change indicators

**World State Overview:**
- Single column
- Full-width region cards
- Simplified change lists
- Condensed timestamps

**Time Management:**
- Single column
- Simplified activity list
- Full-width status display

### Tablet Adaptations

**Region Selection:**
- Stacked layout (map top, details bottom)
- Medium-width cards
- Standard spacing

**Game Screen:**
- Side-by-side where possible
- Standard navigation
- Compact header

**World State Overview:**
- Single column (full width)
- Standard card layout

### Desktop Optimizations

**Region Selection:**
- Two-column layout (Map + Details)
- Optimal card sizing
- Hover effects
- Enhanced spacing

**Game Screen:**
- Multi-column layout
- Enhanced navigation
- Quick access panels
- Side panels for context

**World State Overview:**
- Optimal card width (1000px max)
- Enhanced spacing
- Hover interactions

---

## Interaction Patterns

### Region Navigation

**Interaction Flow:**
1. User clicks "Regions" in navigation
2. Region Selection screen appears
3. User views world map
4. User clicks region card
5. Region details appear
6. User clicks "Enter Region" or "Travel"
7. Confirmation if travel costs points
8. Game Screen loads with new region
9. Attention points updated

**Visual Feedback:**
- Hover: Card elevation increases
- Click: Brief highlight animation
- Travel: Confirmation dialog
- Loading: Spinner during travel
- Success: Region indicator updates

### Time Management

**Interaction Flow:**
1. User performs activity (dialogue, travel, etc.)
2. Activity cost displayed before action
3. User confirms action
4. Attention points deducted
5. Activity logged
6. Warning if points low
7. Disabled state if insufficient points

**Visual Feedback:**
- Cost preview before action
- Points update animation
- Warning color if low (< 2)
- Disabled state if can't afford
- Activity added to list

### World State Changes

**Interaction Flow:**
1. User makes choice that affects world
2. Consequence calculated
3. Immediate consequences applied
4. World change indicator appears
5. Shows what changed and where
6. Auto-dismisses after 5 seconds
7. Region state updated
8. Visual change markers appear

**Visual Feedback:**
- Toast notification slides in
- Sparkle icon (✨) animation
- Change description displayed
- Region highlighted
- Visual markers on region cards
- Smooth animations

### Returning to Regions

**Interaction Flow:**
1. User travels to previously visited region
2. System checks for changes
3. Visual change indicators shown
4. User can view change history
5. Dialogue reflects changes
6. New locations may be available

**Visual Feedback:**
- Change indicators on region card
- "New" badges on changed locations
- Change history timeline
- Before/after comparison (optional)

### Attention Point Warnings

**Interaction Flow:**
1. User has 2 or fewer points remaining
2. Warning color appears (yellow)
3. User attempts expensive action
4. Warning message displayed
5. User has 0 points remaining
6. Red color, disabled actions
7. Message: "Rest to restore points"

**Visual Feedback:**
- Color change (green → yellow → red)
- Warning message
- Disabled button states
- Clear messaging

### Consequence Queue

**Interaction Flow:**
1. User makes choice with delayed consequence
2. Consequence queued
3. User can view in World State Overview
4. Time passes (session or day)
5. Queued consequence triggers
6. Notification appears
7. World state updates

**Visual Feedback:**
- Queued consequences listed
- Scheduled time displayed
- Trigger notification
- Smooth state update

---

## Conclusion

This screen design specification provides detailed visual and interaction designs for all Phase 3 screens. The designs maintain consistency with Phase 2 while adding new functionality for regions, world state, and time management.

**Key Design Additions:**
1. Region Selection screen with world map
2. Enhanced Game Screen with region context and attention points
3. World State Overview screen with change tracking
4. Time Management screen with activity logging
5. New components for region navigation and world state visualization
6. Enhanced navigation with region and time management access

**Design Principles Maintained:**
- Minimalist and contemplative aesthetic
- Readable dialogue-focused interface
- Warm and inviting color palette
- Accessible and responsive design
- Clear spatial and temporal context

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

