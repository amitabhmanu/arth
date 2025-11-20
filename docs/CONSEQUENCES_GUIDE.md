# Consequences Guide

## Overview

Consequences are the visible and invisible effects of your choices in ARTH. They create a dynamic world that responds to your philosophical journey.

## Types of Consequences

### Immediate Consequences

Applied instantly when you make a choice.

**Examples:**
- Helping someone → Region shows gratitude
- Making a promise → Commitment is recorded
- Taking action → Immediate visual change

**Visual Feedback:**
- Consequence feedback appears in the top-right corner
- Region state updates immediately
- Visual indicators show changes

### Short-Term Consequences

Applied after a delay (typically 1 day in-game).

**Examples:**
- Promise fulfillment → Region remembers your commitment
- Relationship changes → Affects future interactions
- Regional mood shifts → Atmosphere changes

**Processing:**
- Queued when choice is made
- Processed when time threshold is reached
- Can be manually processed via World State screen

### Long-Term Consequences

Applied after extended time (typically multiple days).

**Examples:**
- Philosophical alignment → Affects available dialogue options
- Regional transformation → Major visual changes
- Cross-region effects → Changes spread to other regions

**Processing:**
- Queued with scheduled time
- Processed automatically or manually
- May trigger ripple effects

### Ripple Effects

Consequences that spread across multiple regions.

**Examples:**
- Your reputation spreads → All regions know of your actions
- Philosophical influence → Changes affect multiple mentors
- World-wide changes → Global state updates

**Characteristics:**
- Affect multiple regions simultaneously
- Can compound with other consequences
- Create interconnected storylines

## How Consequences Work

### Triggering Consequences

Consequences are triggered by:
1. **Player Choices:** Dialogue options, actions, commitments
2. **Keywords:** Specific words in your responses (e.g., "help", "promise")
3. **Context:** Region, mentor, relationship level
4. **Patterns:** Repeated choices create patterns

### Consequence Calculation

The system analyzes:
- **Choice Text:** Keywords and sentiment
- **Context:** Current region, mentor, relationship
- **History:** Previous choices and their effects
- **Patterns:** Detected philosophical alignment

### Applying Consequences

1. **Immediate:** Applied right away
2. **Queued:** Scheduled for future application
3. **Processed:** Applied when time threshold is reached
4. **Visualized:** Shown through UI indicators

## Visual Indicators

### Region Changes

- ✨ Sparkle icon shows regions with changes
- Change count appears when multiple changes exist
- Visual descriptions explain what changed

### Consequence Feedback

- Appears in top-right corner after choices
- Auto-dismisses after 5 seconds
- Can be manually dismissed
- Shows immediate consequences only

### World State Screen

- Shows all pending consequences
- Displays global state changes
- Allows manual queue processing
- Tracks consequence history

## Managing Consequences

### Viewing Consequences

1. **In-Game:** Consequence feedback appears automatically
2. **World State Screen:** View all pending and applied consequences
3. **Region Details:** See region-specific changes
4. **Main Menu:** Summary of world state

### Processing

- **Automatic:** Queued consequences process when time threshold is reached
- **Manual:** Use "Process Queue" button in World State screen
- **Immediate:** Immediate consequences apply instantly

## Tips

1. **Pay Attention:** Watch for consequence feedback after choices
2. **Check World State:** Regularly review pending consequences
3. **Plan Ahead:** Consider long-term effects of choices
4. **Explore Connections:** See how choices in one region affect others
5. **Embrace Consequences:** They make your journey unique and meaningful

## Example Scenarios

### Scenario 1: Helping in Mountain Monasteries

**Choice:** "I want to help the monks"

**Immediate Consequence:**
- Region state: `help_given: true`
- Visual change: "Your assistance has been noticed"
- Feedback appears in UI

**Short-Term Consequence (1 day later):**
- Region state: `gratitude_shown: true`
- Visual change: "The monks remember your kindness"

### Scenario 2: Making a Promise

**Choice:** "I promise to return"

**Immediate Consequence:**
- Region state: `promise_made: true`
- Visual change: "A commitment has been made"

**Short-Term Consequence (1 day later):**
- If you return: `promise_fulfilled: true`
- If you don't: `promise_broken: true`
- Affects relationship with mentor

### Scenario 3: Philosophical Alignment

**Pattern:** Multiple Stoic choices

**Long-Term Consequence:**
- Philosophical profile: Increased Stoicism alignment
- Dialogue options: More Stoic responses available
- Regional influence: Stoic regions respond more positively

