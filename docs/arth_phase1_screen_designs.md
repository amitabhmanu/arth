# ARTH Phase 1 - Screen Design Specifications

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Design Phase

---

## Table of Contents

1. [Design Principles](#design-principles)
2. [Screen Flow](#screen-flow)
3. [Screen 1: Login/Register](#screen-1-loginregister)
4. [Screen 2: Main Menu](#screen-2-main-menu)
5. [Screen 3: Game Screen](#screen-3-game-screen)
6. [Screen 4: Settings](#screen-4-settings)
7. [Component Library](#component-library)
8. [Responsive Design](#responsive-design)
9. [Interaction Patterns](#interaction-patterns)

---

## Design Principles

### Visual Style

- **Minimalist & Contemplative:** Clean interface that doesn't distract from dialogue
- **Readable:** Large, clear text optimized for reading philosophical dialogue
- **Warm & Inviting:** Muted colors that create a calm, thoughtful atmosphere
- **Accessible:** WCAG 2.1 AA compliance for readability and usability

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

Mentor-Specific:
- Marcus (Stoic): #718096 (Calm Gray-Blue)
```

### Typography

- **Body Font:** Inter, system-ui, sans-serif
- **Heading Font:** Inter, system-ui, sans-serif
- **Dialogue Text:** 1.125rem (18px) - Large for readability
- **UI Text:** 1rem (16px) - Standard
- **Small Text:** 0.875rem (14px) - Labels, metadata

### Spacing

- **Container Padding:** 2rem (32px)
- **Component Spacing:** 1.5rem (24px)
- **Element Spacing:** 1rem (16px)
- **Tight Spacing:** 0.5rem (8px)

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
    E --> G[Save Game]
    E --> H[Return to Menu]
    G --> E
    H --> D
    F --> D
```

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

### Detailed Layout

**Container:**
- Max width: 480px
- Centered horizontally
- Padding: 2rem
- Background: White surface
- Border radius: 8px
- Box shadow: Subtle elevation

**Header Section:**
- Logo/Title: Centered, large (2rem)
- Tagline: Centered, smaller (1rem), muted color
- Spacing: 3rem from top, 2rem below

**Form Section:**
- Tab Navigation: Two tabs (Login/Register)
- Active tab: Underline, primary color
- Inactive tab: Muted color, hover effect

**Input Fields:**
- Label: Above input, 0.5rem spacing
- Input: Full width, padding 0.75rem, border 1px
- Focus state: Border color changes to primary
- Error state: Red border, error message below

**Buttons:**
- Primary: Full width, padding 0.75rem, primary color
- Secondary: Full width, padding 0.75rem, outlined style
- Hover: Slight darkening
- Disabled: Reduced opacity, no interaction

**Footer:**
- Links: Small text, muted color
- Spacing: 2rem from form

### Register Tab Differences

```
Additional Fields:
- Email (if not using email as username)
- Confirm Password
- Terms & Conditions checkbox

Button:
- [Create Account] instead of [Login]
```

### Component Specifications

**LoginForm Component:**
```typescript
interface LoginFormProps {
  onSubmit: (username: string, password: string) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}
```

**RegisterForm Component:**
```typescript
interface RegisterFormProps {
  onSubmit: (username: string, email: string, password: string) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}
```

### States

**Loading State:**
- Button shows spinner
- Inputs disabled
- "Logging in..." text

**Error State:**
- Error message displayed below form
- Red text color
- Input borders turn red if field-specific error

**Success State:**
- Brief success message
- Redirect to Main Menu

### Responsive Behavior

**Mobile (< 768px):**
- Full width container
- Reduced padding (1rem)
- Smaller logo/title
- Stacked layout for all elements

---

## Screen 2: Main Menu

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [ARTH]                                    [Settings] [X] │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  Welcome back, [Username]                       │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  Your Journeys                           │  │  │
│  │  │                                         │  │  │
│  │  │  ┌───────────────────────────────────┐ │  │  │
│  │  │  │ My First Journey                   │ │  │  │
│  │  │  │ Last played: 2 hours ago          │ │  │  │
│  │  │  │ [Continue] [Delete]                │ │  │  │
│  │  │  └───────────────────────────────────┘ │  │  │
│  │  │                                         │  │  │
│  │  │  ┌───────────────────────────────────┐ │  │  │
│  │  │  │ A New Path                        │ │  │  │
│  │  │  │ Last played: 3 days ago           │ │  │  │
│  │  │  │ [Continue] [Delete]                │ │  │  │
│  │  │  └───────────────────────────────────┘ │  │  │
│  │  │                                         │  │  │
│  │  │  [Empty State: No journeys yet]        │ │  │  │
│  │  │                                         │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  [Start New Journey]                           │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  [Logout]                                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Header:**
- Left: ARTH logo/title
- Right: Settings icon, Close/Logout button
- Height: 64px
- Border bottom: 1px, light color

**Welcome Section:**
- Greeting: "Welcome back, [Username]"
- Font size: 1.25rem
- Spacing: 2rem from header, 1.5rem below

**Journey List Section:**
- Title: "Your Journeys"
- Card-based layout
- Each card:
  - Session name (bold)
  - Last played timestamp
  - Actions: Continue, Delete
  - Hover: Slight elevation
  - Spacing: 1rem between cards

**Empty State:**
- Message: "No journeys yet. Start your first journey to discover meaning."
- Illustration placeholder
- Centered
- Muted text color

**Action Button:**
- "Start New Journey"
- Primary button style
- Full width in container
- Spacing: 2rem from list

**Footer:**
- Logout button
- Small text, muted color
- Bottom right

### Component Specifications

**MainMenuScreen Component:**
```typescript
interface MainMenuScreenProps {
  sessions: GameSession[];
  onCreateSession: () => void;
  onLoadSession: (sessionId: string) => void;
  onDeleteSession: (sessionId: string) => void;
  onLogout: () => void;
}
```

**SessionCard Component:**
```typescript
interface SessionCardProps {
  session: GameSession;
  onContinue: () => void;
  onDelete: () => void;
}
```

### States

**Loading State:**
- Skeleton loaders for session cards
- Spinner in center

**Empty State:**
- Friendly message
- Illustration/icon
- Call-to-action button

**Error State:**
- Error message at top
- Retry button

### Interactions

**Start New Journey:**
1. Click "Start New Journey"
2. Optional: Name dialog appears
3. Creates new session
4. Navigates to Game Screen

**Continue Journey:**
1. Click "Continue" on session card
2. Loads session data
3. Navigates to Game Screen

**Delete Journey:**
1. Click "Delete" on session card
2. Confirmation dialog appears
3. On confirm: Deletes session, updates list

---

## Screen 3: Game Screen

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [Menu] [Save] [Settings]                    [Session] │
│  ──────────────────────────────────────────────────────  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  [Mentor Avatar]                                │  │
│  │  Marcus - The Stoic Elder                      │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Dialogue History (Scrollable)                 │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Marcus:                                       │  │
│  │  "I notice you've been seeking something.      │  │
│  │   Tell me, what brings you here?"              │  │
│  │                                                 │  │
│  │  You:                                          │  │
│  │  "I'm searching for meaning in my life."       │  │
│  │                                                 │  │
│  │  Marcus:                                       │  │
│  │  "The search for meaning is itself meaningful. │  │
│  │   But tell me, what do you control in this     │  │
│  │   search?"                                     │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Current Message                                │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  "The search for meaning is itself meaningful.  │  │
│  │   But tell me, what do you control in this     │  │
│  │   search?"                                     │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Your Response                                 │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │ [Option 1] I control my actions and     │  │  │
│  │  │           choices                        │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │ [Option 2] I control very little        │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │ [Option 3] I'm not sure what I control  │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  [Loading indicator when processing]                   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Header Bar:**
- Left: Menu button, Save button
- Right: Settings icon, Session name
- Height: 48px
- Background: White
- Border bottom: 1px

**Mentor Section:**
- Avatar: Circular, 80px diameter
- Name: Below avatar, bold
- Title: Below name, smaller, muted
- Centered
- Spacing: 1.5rem from header, 1rem below

**Dialogue History:**
- Scrollable container
- Max height: 300px
- Messages alternate:
  - Mentor: Left-aligned, gray background
  - Player: Right-aligned, primary color background
- Timestamp: Small, muted, below each message
- Smooth scroll to bottom on new message

**Current Message:**
- Highlighted message box
- Background: Light gray (#F7FAFC)
- Border: 2px, primary color
- Padding: 1.5rem
- Font size: 1.125rem (18px)
- Line height: 1.6

**Choice Options:**
- Card-based buttons
- Full width
- Padding: 1rem
- Border: 1px, light color
- Hover: Border color changes, slight elevation
- Active: Primary color border
- Spacing: 0.75rem between options

**Loading State:**
- Spinner below choices
- "Marcus is thinking..." text
- Disable all interactions

### Component Specifications

**GameScreen Component:**
```typescript
interface GameScreenProps {
  sessionId: string;
  mentorId: string;
  onSave: () => void;
  onMenu: () => void;
  onSettings: () => void;
}
```

**DialogueView Component:**
```typescript
interface DialogueViewProps {
  sessionId: string;
  mentorId: string;
  dialogueHistory: DialogueMessage[];
  currentMessage: DialogueMessage | null;
  isLoading: boolean;
  onSendMessage: (input: string, choiceId: string) => void;
}
```

**MentorAvatar Component:**
```typescript
interface MentorAvatarProps {
  mentorId: string;
  name: string;
  title: string;
}
```

**ChoiceOption Component:**
```typescript
interface ChoiceOptionProps {
  option: DialogueOption;
  onSelect: (optionId: string, text: string) => void;
  disabled: boolean;
}
```

### States

**Initial State (No Dialogue):**
- Mentor avatar visible
- "Start Conversation" button
- No history shown

**Dialogue Active:**
- History scrollable
- Current message highlighted
- Choice options visible
- All interactions enabled

**Loading State:**
- Spinner visible
- "Marcus is thinking..." message
- Choices disabled
- History scroll locked

**Error State:**
- Error message above choices
- Retry button
- Option to return to menu

### Interactions

**Starting Dialogue:**
1. Click "Start Conversation"
2. Loading state
3. First message appears
4. Choice options appear

**Selecting Choice:**
1. Click choice option
2. Choice appears in history (right-aligned)
3. Loading state
4. Mentor response appears
5. New choice options appear

**Scrolling History:**
- Auto-scroll to bottom on new message
- Manual scroll enabled
- Smooth scrolling

**Saving:**
1. Click "Save" button
2. Brief "Saving..." indicator
3. "Saved" confirmation (2 seconds)
4. Auto-save on choice selection

---

## Screen 4: Settings

### Layout (ASCII Art)

```
┌─────────────────────────────────────────────────────────┐
│  [← Back]                    Settings                   │
│  ──────────────────────────────────────────────────────  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  Account                                       │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Username: [player123]                          │  │
│  │  Email: [player@example.com]                   │  │
│  │  [Change Password]                              │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  Display                                        │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  Text Size:  [Small] [Medium] [Large]         │  │
│  │              ●───────○───────○                  │  │
│  │                                                 │  │
│  │  Theme:       [Light] [Dark] [Auto]            │  │
│  │              ●───────○───────○                  │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  Audio                                         │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [✓] Enable sound effects                      │  │
│  │  [✓] Enable background music                  │  │
│  │                                                 │  │
│  │  Volume:  [────────●────]  75%                │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  Privacy                                       │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  [✓] Allow analytics (anonymized)             │  │
│  │  [ ] Share gameplay data                      │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │                                                 │  │
│  │  About                                          │  │
│  │  ─────────────────────────────────────────────  │  │
│  │                                                 │  │
│  │  ARTH Version 1.0.0                            │  │
│  │  [View License] [Privacy Policy]               │  │
│  │                                                 │  │
│  └─────────────────────────────────────────────────┘  │
│                                                         │
│  [Logout]                                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Detailed Layout

**Header:**
- Left: Back button (arrow icon)
- Center: "Settings" title
- Height: 64px

**Settings Sections:**
- Each section in a card
- Section title: Bold, 1.125rem
- Divider line below title
- Spacing: 1.5rem between sections

**Account Section:**
- Read-only username and email
- "Change Password" button
- Opens password change dialog

**Display Section:**
- Text size selector: Radio buttons
- Theme selector: Radio buttons
- Visual indicators for current selection

**Audio Section:**
- Toggle switches for sound/music
- Volume slider
- Percentage display

**Privacy Section:**
- Checkboxes for privacy options
- Descriptive text for each option

**About Section:**
- Version number
- Links to license and privacy policy

**Footer:**
- Logout button
- Red color to indicate destructive action

### Component Specifications

**SettingsScreen Component:**
```typescript
interface SettingsScreenProps {
  user: User;
  settings: UserSettings;
  onBack: () => void;
  onUpdateSettings: (settings: Partial<UserSettings>) => void;
  onLogout: () => void;
}
```

**SettingsSection Component:**
```typescript
interface SettingsSectionProps {
  title: string;
  children: React.ReactNode;
}
```

**ToggleSwitch Component:**
```typescript
interface ToggleSwitchProps {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  description?: string;
}
```

**RadioGroup Component:**
```typescript
interface RadioGroupProps {
  label: string;
  options: { value: string; label: string }[];
  value: string;
  onChange: (value: string) => void;
}
```

### States

**Loading State:**
- Skeleton loaders for settings
- Disable all inputs

**Saving State:**
- "Saving..." indicator
- Disable inputs temporarily

**Success State:**
- Brief "Settings saved" confirmation
- Auto-dismiss after 2 seconds

---

## Component Library

### Buttons

**Primary Button:**
```
┌─────────────────────────┐
│   Start New Journey     │
└─────────────────────────┘

- Background: #4A5568 (Primary color)
- Text: White
- Padding: 0.75rem 1.5rem
- Border radius: 4px
- Font weight: 500
- Hover: Darken 10%
- Active: Darken 20%
- Disabled: Opacity 0.5
```

**Secondary Button:**
```
┌─────────────────────────┐
│   Continue              │
└─────────────────────────┘

- Background: Transparent
- Text: Primary color
- Border: 1px, Primary color
- Padding: 0.75rem 1.5rem
- Border radius: 4px
- Hover: Background light gray
```

**Text Button:**
```
Delete

- Background: Transparent
- Text: Error color (#E53E3E)
- Padding: 0.5rem
- Hover: Background light red
```

### Input Fields

**Text Input:**
```
┌─────────────────────────────────────┐
│ Username or Email                   │
│ ┌─────────────────────────────────┐ │
│ │                                 │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘

- Label: Above input, 0.5rem spacing
- Input: Full width, padding 0.75rem
- Border: 1px, #E2E8F0
- Border radius: 4px
- Focus: Border color #4A5568
- Error: Border color #E53E3E, error text below
```

**Password Input:**
```
┌─────────────────────────────────────┐
│ Password                            │
│ ┌─────────────────────────────────┐ │
│ │  ••••••••              [👁]    │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘

- Same as text input
- Show/hide toggle on right
- Password strength indicator (optional)
```

### Cards

**Session Card:**
```
┌─────────────────────────────────────┐
│ My First Journey                    │
│ Last played: 2 hours ago            │
│                                     │
│ [Continue]  [Delete]                │
└─────────────────────────────────────┘

- Background: White
- Border: 1px, #E2E8F0
- Border radius: 8px
- Padding: 1.5rem
- Hover: Box shadow elevation
- Spacing: 1rem between cards
```

**Dialogue Message Card:**
```
┌─────────────────────────────────────┐
│ Marcus:                             │
│ "The search for meaning is itself   │
│  meaningful. But tell me, what do   │
│  you control in this search?"       │
│                                     │
│ 10:30 AM                            │
└─────────────────────────────────────┘

- Mentor messages: Left-aligned, gray background
- Player messages: Right-aligned, primary color background
- Padding: 1rem
- Border radius: 8px
- Timestamp: Small, muted, below message
```

### Loading States

**Spinner:**
```
    ┄┄┄
   ┄  ┄
  ┄    ┄
   ┄  ┄
    ┄┄┄

- Size: 24px
- Color: Primary color
- Animation: Rotate 1s linear infinite
```

**Skeleton Loader:**
```
┌─────────────────────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
└─────────────────────────────────────┘

- Background: Light gray
- Animation: Pulse/shimmer
- Match content shape
```

---

## Responsive Design

### Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Mobile Adaptations

**Login/Register Screen:**
- Full width container
- Reduced padding (1rem)
- Smaller logo
- Stacked buttons

**Main Menu:**
- Full width session cards
- Larger touch targets (min 44px)
- Simplified header

**Game Screen:**
- Stacked layout:
  - Mentor avatar on top
  - Dialogue history below
  - Current message below
  - Choices at bottom
- Reduced font sizes
- Larger choice buttons

**Settings:**
- Full width sections
- Larger touch targets
- Simplified controls

### Tablet Adaptations

- Slightly reduced padding
- Two-column layout where appropriate
- Maintained readability

---

## Interaction Patterns

### Navigation

**Breadcrumbs:**
- Show current location
- Click to go back
- Format: Home > Game > Dialogue

**Back Button:**
- Always visible in header
- Returns to previous screen
- Icon: ← or ← Back

### Feedback

**Success Messages:**
- Green background
- Brief display (2-3 seconds)
- Auto-dismiss
- Position: Top of screen or inline

**Error Messages:**
- Red text/border
- Persistent until resolved
- Position: Near relevant field or top of screen

**Loading Indicators:**
- Spinner for short operations (< 2s)
- Progress bar for longer operations
- Disable interactions during loading

### Animations

**Transitions:**
- Page transitions: Fade (200ms)
- Button hover: Scale 1.02 (100ms)
- Card hover: Elevate (150ms)

**Dialogue:**
- New message: Fade in (300ms)
- Choice selection: Brief highlight (200ms)

**Saving:**
- Brief pulse animation
- Success checkmark (500ms)

---

## Design Notes

### Future Enhancements (Post-Phase 1)

- **Dark Mode:** Full dark theme support
- **Animations:** More sophisticated transitions
- **Illustrations:** Custom artwork for mentors
- **Sound Design:** Ambient sounds, UI feedback
- **Accessibility:** Screen reader optimization, keyboard navigation

### Image Placeholders

Where actual mockups/images would be placed:

1. **Mentor Avatars:** `assets/images/mentors/marcus-avatar.png`
2. **Logo:** `assets/images/logo/arth-logo.svg`
3. **Empty State Illustration:** `assets/images/empty-states/no-journeys.svg`
4. **Background Patterns:** `assets/images/backgrounds/contemplative-pattern.svg`

### Design Tools Recommendations

- **Figma:** For detailed mockups and prototypes
- **Adobe XD:** Alternative design tool
- **Miro:** For wireframes and flow diagrams
- **Storybook:** For component documentation

---

## Conclusion

This screen design specification provides:

1. **Visual Layouts:** ASCII art and detailed descriptions
2. **Component Specifications:** TypeScript interfaces and props
3. **Interaction Patterns:** User flows and behaviors
4. **Responsive Design:** Mobile, tablet, desktop adaptations
5. **Component Library:** Reusable UI components

**Next Steps:**
1. Create high-fidelity mockups in Figma
2. Implement components based on these specifications
3. User testing for usability
4. Iterate based on feedback

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Ready for Mockup Creation

