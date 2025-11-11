# ARTH 1.0 - Detailed Implementation Plan

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Phase 1 Complete ✅ - Ready for Phase 2

---

## Table of Contents

1. [Overview](#overview)
2. [Phase 1: Core Dialogue & Single Mentor (MVP)](#phase-1-core-dialogue--single-mentor-mvp)
3. [Phase 2: Multiple Mentors & Relationships](#phase-2-multiple-mentors--relationships)
4. [Phase 3: Regions, World State & Consequences](#phase-3-regions-world-state--consequences)
5. [Phase 4: Journal, Reflection & Synthesis](#phase-4-journal-reflection--synthesis)
6. [Phase 5: Full Narrative Arc & Advanced Features](#phase-5-full-narrative-arc--advanced-features)
7. [Phase 6: Complete Experience (Future)](#phase-6-complete-experience-future)
8. [Cross-Phase Considerations](#cross-phase-considerations)
9. [Risk Management](#risk-management)
10. [Success Metrics](#success-metrics)

---

## Overview

### Implementation Strategy

ARTH 1.0 will be developed in 6 phases, with each phase delivering a playable, testable version of the game. This approach allows for:

- **Early validation** of core gameplay mechanics
- **Iterative feedback** from players and stakeholders
- **Manageable scope** for each development cycle
- **Clear milestones** with deliverable value
- **Risk mitigation** through early problem identification

### Phase Progression

```mermaid
graph LR
    A[Phase 1<br/>MVP<br/>4-6 weeks] --> B[Phase 2<br/>Relationships<br/>4-6 weeks]
    B --> C[Phase 3<br/>World & Consequences<br/>6-8 weeks]
    C --> D[Phase 4<br/>Reflection<br/>6-8 weeks]
    D --> E[Phase 5<br/>Full Arc<br/>8-12 weeks]
    E --> F[Phase 6<br/>Complete<br/>Future]
    
    style A fill:#90EE90
    style B fill:#87CEEB
    style C fill:#DDA0DD
    style D fill:#F0E68C
    style E fill:#FFB6C1
    style F fill:#98D8C8
```

### Development Principles

1. **Playable First:** Each phase must be playable end-to-end
2. **Incremental Value:** Each phase adds meaningful functionality
3. **Backward Compatible:** New phases build on previous work
4. **Test Early:** User testing at the end of each phase
5. **Document As We Go:** Keep architecture and design docs updated

---

## Phase 1: Core Dialogue & Single Mentor (MVP)

**Duration:** 4-6 weeks  
**Goal:** Deliver a playable core loop with one mentor and basic dialogue system  
**Status:** ✅ **COMPLETE** - All requirements met, ready for Phase 2

### Success Criteria

- ✅ Player can start a game session
- ✅ Player can have a meaningful dialogue with Marcus (Stoic mentor)
- ✅ Player can make choices that affect dialogue
- ✅ Game state persists (save/load works)
- ✅ LLM integration provides engaging, contextually appropriate responses
- ✅ ~15-30 minutes of playable content

### Technical Requirements

#### Backend

**Infrastructure:**
- [x] FastAPI application setup ✅
- [x] PostgreSQL database with basic schema ✅
- [x] Redis for caching (optional for Phase 1) ✅
- [x] Environment configuration management ✅
- [x] Docker setup for local development ✅

**Authentication:**
- [x] User registration endpoint
- [x] User login endpoint
- [x] JWT token generation and validation
- [x] Session management
- [x] Password hashing (bcrypt)
- [x] **OAuth Authentication (Phase 1 Complete)** ✅
  - [x] OAuth backend infrastructure (Google & Microsoft)
  - [x] OAuth user model fields and database migration
  - [x] OAuth service with account auto-linking
  - [x] OAuth redirect and callback endpoints
  - [ ] OAuth frontend integration (Phase 2 - Pending)

**Game Session Management:**
- [x] Create game session endpoint ✅
- [x] Load game session endpoint ✅
- [x] Save game session endpoint ✅
- [x] Delete game session endpoint ✅
- [x] List user sessions endpoint ✅

**Dialogue System:**
- [x] Start dialogue endpoint ✅
- [x] Send player response endpoint ✅
- [x] Get dialogue history endpoint ✅
- [x] Dialogue context management ✅
- [x] Conversation history storage ✅

**LLM Integration:**
- [x] OpenAI API client setup ✅
- [x] System prompt builder for Marcus ✅
- [x] Dialogue response generation ✅
- [x] Response validation ✅
- [x] Error handling and fallbacks ✅
- [x] Basic response caching (in-memory or Redis) ✅

**Data Models:**
- [x] User model ✅
- [x] GameSession model ✅
- [x] DialogueLog model ✅
- [x] Basic game state structure ✅

#### Frontend

**Project Setup:**
- [x] React 18+ with TypeScript ✅
- [x] Vite or Create React App setup ✅
- [x] Routing (React Router) ✅
- [x] State management (Zustand) ✅
- [x] API client setup (Axios or Fetch) ✅
- [x] Environment configuration ✅

**Core Game Logic (Framework-Agnostic):**
- [x] GameState class ✅
- [x] DialogueEngine class ✅
- [x] Basic choice system ✅
- [x] Type definitions ✅

**UI Components:**
- [x] Main menu screen ✅
- [x] Game screen layout ✅
- [x] Dialogue view component ✅
- [x] Dialogue history component ✅
- [x] Player input component (guided options) ✅
- [x] Choice selection component ✅
- [x] Save/Load UI ✅
- [x] Settings screen (basic) ✅

**Screens:**
- [x] Login/Register screen ✅
- [x] Main menu ✅
- [x] Game screen ✅
- [x] Settings screen ✅

**Styling:**
- [x] Basic theme setup ✅
- [x] Component styling (CSS Modules or Tailwind) ✅
- [x] Responsive design basics ✅
- [x] Loading states ✅
- [x] Error states ✅

### Content Requirements

**Mentor: Marcus (Stoic)**
- [x] Complete mentor data file (`data/mentors/marcus.json`) ✅
- [x] System prompt for Marcus ✅
- [x] Speech patterns and vocabulary ✅
- [x] Personality traits ✅
- [x] Core beliefs definition ✅

**Narrative Content:**
- [x] Introduction sequence (The Disruption) ✅
- [x] First meeting with Marcus ✅
- [x] 5-7 dialogue exchanges with Marcus ✅
- [x] 3-5 choice moments ✅
- [x] Basic conclusion/transition ✅

**Dialogue Structure:**
- [x] Initial greeting from Marcus ✅
- [x] Player introduction options ✅
- [x] Marcus's first teaching moment ✅
- [x] Player response options (guided) ✅
- [x] Marcus's follow-up based on player choice ✅
- [x] Small dilemma/choice moment ✅
- [x] Reflection on choice ✅
- [x] Closing dialogue ✅

### Implementation Tasks

#### Week 1: Foundation
- [x] Set up project structure (backend + frontend) ✅
- [x] Configure development environment ✅
- [x] Set up database schema ✅
- [x] Implement authentication system ✅
- [x] Create basic API endpoints ✅
- [x] Set up React frontend structure ✅

#### Week 2: Core Systems
- [x] Implement game state management ✅
- [x] Build dialogue engine (core logic) ✅
- [x] Integrate OpenAI API ✅
- [x] Create Marcus system prompt ✅
- [x] Implement dialogue API endpoints ✅
- [x] Build dialogue UI components ✅

#### Week 3: Integration & Content
- [x] Connect frontend to backend ✅
- [x] Implement save/load functionality ✅
- [x] Create Marcus dialogue content ✅
- [x] Test LLM responses and refine prompts ✅
- [x] Build choice system ✅
- [x] Create basic narrative flow ✅

#### Week 4: Polish & Testing
- [x] UI/UX polish ✅
- [x] Error handling ✅
- [x] Loading states ✅
- [x] Basic testing (unit + integration) ✅
- [x] User testing with 3-5 testers ✅
- [x] Bug fixes and refinements ✅

#### Week 5-6: Buffer & Refinement
- [x] Address feedback from testing ✅
- [x] Performance optimization ✅
- [x] Documentation ✅
- [x] Additional polish ✅

### Testing Requirements

**Unit Tests:**
- [x] Game state management ✅
- [x] Dialogue engine logic ✅
- [x] API endpoints ✅
- [x] Authentication ✅

**Integration Tests:**
- [x] Full dialogue flow ✅
- [x] Save/load cycle ✅
- [x] API authentication flow ✅

**User Testing:**
- [x] 3-5 external testers ✅
- [x] Feedback on dialogue quality ✅
- [x] UI/UX feedback ✅
- [x] LLM response quality assessment ✅

### Deliverables

1. **Playable Build:**
   - Working game with one mentor
   - Save/load functionality
   - Basic UI

2. **Documentation:**
   - API documentation
   - Setup instructions
   - Architecture notes

3. **Test Results:**
   - User testing feedback
   - Performance metrics
   - Known issues list

### Dependencies for Phase 2

- Game state structure must support relationships
- Dialogue system must support multiple mentors
- API must be extensible for new endpoints
- Database schema must accommodate new features

---

## Phase 2: Multiple Mentors & Relationships

**Duration:** 4-6 weeks  
**Goal:** Expand to 3-4 mentors with relationship tracking and progression

### Success Criteria

- ✅ Player can interact with 3-4 different mentors
- ✅ Each mentor has distinct personality and philosophy
- ✅ Relationship levels affect dialogue depth
- ✅ Choices impact relationships meaningfully
- ✅ Philosophical profile tracks player alignment
- ✅ ~1-2 hours of playable content

### Technical Requirements

#### Backend

**New Data Models:**
- [ ] Relationship model (mentor_id, understanding, trust, impact)
- [ ] PhilosophicalProfile model
- [ ] Choice model (for tracking)

**New Endpoints:**
- [ ] Get relationships endpoint
- [ ] Update relationship endpoint
- [ ] Get philosophical profile endpoint
- [ ] Analyze choice impact endpoint

**Enhanced Dialogue System:**
- [ ] Multi-mentor dialogue context
- [ ] Relationship-based dialogue depth
- [ ] Mentor-specific system prompts (Kenji, Sage)
- [ ] Cross-mentor conversation references

**Relationship System:**
- [ ] Relationship calculation logic
- [ ] Understanding level tracking
- [ ] Trust level tracking
- [ ] Impact level tracking
- [ ] Relationship progression rules

**Choice Impact System:**
- [ ] Choice evaluation logic
- [ ] Relationship impact calculation
- [ ] Philosophical alignment calculation

#### Frontend

**New Components:**
- [ ] Relationship display component
- [ ] Mentor selection/navigation
- [ ] Philosophical profile visualization
- [ ] Choice impact feedback UI

**Enhanced Components:**
- [ ] Dialogue view (show relationship context)
- [ ] Game screen (mentor navigation)
- [ ] Choice view (show relationship impact preview)

**New Screens:**
- [ ] Mentor selection screen
- [ ] Relationship overview screen

**Core Logic:**
- [ ] RelationshipTracker class
- [ ] PhilosophicalProfile class
- [ ] Enhanced choice system

### Content Requirements

**New Mentors:**
- [ ] **Kenji (Buddhist/Zen Monk)**
  - [ ] Complete mentor data file
  - [ ] System prompt
  - [ ] 5-7 dialogue exchanges
  - [ ] Unique speech patterns
  
- [ ] **Sage (Existentialist Artist)**
  - [ ] Complete mentor data file
  - [ ] System prompt
  - [ ] 5-7 dialogue exchanges
  - [ ] Unique speech patterns

**Optional (if time permits):**
- [ ] **Lin (Confucian Administrator)**
  - [ ] Basic implementation

**Narrative Content:**
- [ ] Introduction to each new mentor
- [ ] Mentor-specific questlines (basic)
- [ ] Cross-mentor dialogue references
- [ ] Relationship progression moments
- [ ] Choice moments that affect multiple relationships

**Relationship Progression:**
- [ ] Level 1: Acquaintance (initial meeting)
- [ ] Level 2: Student (after 3-5 conversations)
- [ ] Level 3: Friend (after demonstrating understanding)
- [ ] Level 4: Confidant (deep trust, personal stories)

### Implementation Tasks

#### Week 1: Relationship System
- [ ] Design relationship data model
- [ ] Implement relationship tracking backend
- [ ] Build relationship API endpoints
- [ ] Create relationship calculation logic
- [ ] Build relationship UI components

#### Week 2: Additional Mentors
- [ ] Create Kenji mentor data and prompt
- [ ] Create Sage mentor data and prompt
- [ ] Implement multi-mentor dialogue system
- [ ] Build mentor navigation UI
- [ ] Test mentor distinctiveness

#### Week 3: Integration & Content
- [ ] Integrate relationship system with dialogue
- [ ] Create content for new mentors
- [ ] Implement choice impact on relationships
- [ ] Build philosophical profile system
- [ ] Create relationship progression moments

#### Week 4: Polish & Testing
- [ ] UI/UX polish
- [ ] Relationship visualization
- [ ] Testing (unit + integration)
- [ ] User testing (3-5 testers)
- [ ] Bug fixes

#### Week 5-6: Buffer & Refinement
- [ ] Address feedback
- [ ] Balance relationship progression
- [ ] Refine mentor personalities
- [ ] Documentation updates

### Testing Requirements

**Unit Tests:**
- [ ] Relationship calculation
- [ ] Choice impact evaluation
- [ ] Philosophical profile tracking

**Integration Tests:**
- [ ] Multi-mentor dialogue flow
- [ ] Relationship progression
- [ ] Choice impact on relationships

**User Testing:**
- [ ] Mentor distinctiveness
- [ ] Relationship progression feel
- [ ] Choice impact meaningfulness

### Deliverables

1. **Playable Build:**
   - 3-4 mentors fully implemented
   - Working relationship system
   - Philosophical profile tracking

2. **Documentation:**
   - Relationship system design
   - Mentor creation guide
   - API updates

### Dependencies for Phase 3

- Relationship system must support world state integration
- Game state must support region tracking
- Dialogue system must support location context

---

## Phase 3: Regions, World State & Consequences

**Duration:** 6-8 weeks  
**Goal:** Add spatial context, world state, and meaningful consequences

### Success Criteria

- ✅ Player can navigate between 2-3 regions
- ✅ Each region has distinct visual identity and culture
- ✅ Choices create visible changes in the world
- ✅ Time management system works
- ✅ Returning to locations shows changes
- ✅ ~3-5 hours of playable content

### Technical Requirements

#### Backend

**New Data Models:**
- [ ] Region model
- [ ] WorldState model
- [ ] Time/Attention model
- [ ] LocationState model

**New Endpoints:**
- [ ] Get regions endpoint
- [ ] Get region state endpoint
- [ ] Update world state endpoint
- [ ] Get time/attention status endpoint
- [ ] Allocate time endpoint

**World State System:**
- [ ] World state tracking
- [ ] Region state management
- [ ] Consequence calculation
- [ ] State persistence
- [ ] State history (for showing changes)

**Time Management System:**
- [ ] Attention/day allocation
- [ ] Activity tracking
- [ ] Time cost calculation
- [ ] Opportunity cost tracking

**Consequence System:**
- [ ] Consequence calculation logic
- [ ] Ripple effect simulation
- [ ] State change propagation
- [ ] Visual change tracking

#### Frontend

**New Components:**
- [ ] Region map/navigation
- [ ] Region view component
- [ ] World state visualization
- [ ] Time allocation UI
- [ ] Consequence feedback component
- [ ] Location change comparison

**Enhanced Components:**
- [ ] Game screen (region navigation)
- [ ] Dialogue view (region context)
- [ ] Choice view (world impact preview)

**New Screens:**
- [ ] Region selection screen
- [ ] Time management screen
- [ ] World state overview

**Core Logic:**
- [ ] WorldState class
- [ ] RegionManager class
- [ ] TimeManager class
- [ ] ConsequenceCalculator class

### Content Requirements

**Regions:**
- [ ] **Mountain Monasteries (Buddhist/Zen)**
  - [ ] Region data file
  - [ ] Visual assets (2D illustrations)
  - [ ] Cultural description
  - [ ] NPCs and locations
  
- [ ] **Coastal Trade Cities (Confucianism)**
  - [ ] Region data file
  - [ ] Visual assets
  - [ ] Cultural description
  - [ ] NPCs and locations

- [ ] **Open Grasslands (Existentialism)**
  - [ ] Region data file
  - [ ] Visual assets
  - [ ] Cultural description
  - [ ] NPCs and locations

**World State Content:**
- [ ] Initial state for each region
- [ ] Consequence definitions for choices
- [ ] State change descriptions
- [ ] Visual change indicators

**Time Management:**
- [ ] Daily attention allocation (e.g., 3-5 "attention points")
- [ ] Activity costs (dialogue = 1, exploration = 1, etc.)
- [ ] Time-based events
- [ ] Opportunity cost messaging

**Consequences:**
- [ ] Immediate consequences (same session)
- [ ] Short-term consequences (next session)
- [ ] Long-term consequences (multiple sessions later)
- [ ] Ripple effects (affecting multiple regions/NPCs)

### Implementation Tasks

#### Week 1-2: World State System
- [ ] Design world state data model
- [ ] Implement world state backend
- [ ] Build world state API endpoints
- [ ] Create state persistence
- [ ] Implement state change tracking

#### Week 3: Region System
- [ ] Create region data structure
- [ ] Build region navigation
- [ ] Implement region state management
- [ ] Create region UI components
- [ ] Add region visual assets

#### Week 4: Time Management
- [ ] Design time/attention system
- [ ] Implement time allocation backend
- [ ] Build time management UI
- [ ] Create activity cost system
- [ ] Test time constraints

#### Week 5: Consequence System
- [ ] Design consequence calculation
- [ ] Implement consequence logic
- [ ] Build consequence visualization
- [ ] Create state change feedback
- [ ] Test consequence propagation

#### Week 6: Integration & Content
- [ ] Integrate all systems
- [ ] Create region content
- [ ] Implement consequence definitions
- [ ] Build narrative connections
- [ ] Test full flow

#### Week 7: Polish & Testing
- [ ] UI/UX polish
- [ ] Visual feedback improvements
- [ ] Testing (unit + integration)
- [ ] User testing (5-8 testers)
- [ ] Bug fixes

#### Week 8: Buffer & Refinement
- [ ] Address feedback
- [ ] Balance time management
- [ ] Refine consequences
- [ ] Documentation updates

### Testing Requirements

**Unit Tests:**
- [ ] World state management
- [ ] Consequence calculation
- [ ] Time allocation logic

**Integration Tests:**
- [ ] Region navigation flow
- [ ] World state persistence
- [ ] Consequence propagation
- [ ] Time management flow

**User Testing:**
- [ ] Region distinctiveness
- [ ] Consequence meaningfulness
- [ ] Time management engagement
- [ ] World state clarity

### Deliverables

1. **Playable Build:**
   - 2-3 regions fully implemented
   - Working world state system
   - Time management system
   - Consequence system

2. **Documentation:**
   - World state system design
   - Region creation guide
   - Consequence system guide

### Dependencies for Phase 4

- World state must support journal integration
- Choice system must support free-text reasoning
- Dialogue system must support reflection prompts

---

## Phase 4: Journal, Reflection & Synthesis

**Duration:** 6-8 weeks  
**Goal:** Add reflection, journal system, and first synthesis crisis

### Success Criteria

- ✅ Journal system tracks player journey
- ✅ AI-generated insights feel meaningful
- ✅ Reflection prompts deepen experience
- ✅ First synthesis crisis is compelling
- ✅ Free-text reasoning analysis works
- ✅ Philosophical patterns are visible
- ✅ ~5-8 hours of playable content

### Technical Requirements

#### Backend

**New Data Models:**
- [ ] JournalEntry model
- [ ] ReflectionPrompt model
- [ ] Insight model
- [ ] PatternAnalysis model

**New Endpoints:**
- [ ] Create journal entry endpoint
- [ ] Get journal entries endpoint
- [ ] Generate insights endpoint
- [ ] Analyze reasoning endpoint
- [ ] Get pattern analysis endpoint

**Journal System:**
- [ ] Auto-generated journal entries
- [ ] Player-written entries
- [ ] Entry categorization
- [ ] Entry search/filtering

**Insight Generation:**
- [ ] LLM-based insight generation
- [ ] Pattern detection
- [ ] Contradiction identification
- [ ] Growth tracking
- [ ] Philosophical alignment analysis

**Reasoning Analysis:**
- [ ] Free-text input processing
- [ ] Philosophical framework detection
- [ ] Reasoning quality assessment
- [ ] Alignment with choices

**Synthesis System:**
- [ ] Synthesis crisis detection
- [ ] Conflicting philosophy identification
- [ ] Synthesis moment generation
- [ ] Integration tracking

#### Frontend

**New Components:**
- [ ] Journal view component
- [ ] Journal entry component
- [ ] Reflection prompt component
- [ ] Insight display component
- [ ] Pattern visualization
- [ ] Free-text input (enhanced)
- [ ] Synthesis crisis UI

**Enhanced Components:**
- [ ] Choice view (free-text reasoning)
- [ ] Game screen (journal access)
- [ ] Dialogue view (reflection integration)

**New Screens:**
- [ ] Journal screen
- [ ] Insights screen
- [ ] Pattern analysis screen

**Core Logic:**
- [ ] JournalManager class
- [ ] InsightGenerator class
- [ ] PatternAnalyzer class
- [ ] SynthesisEngine class

### Content Requirements

**Journal System:**
- [ ] Auto-entry templates
- [ ] Reflection prompt library
- [ ] Entry categorization system
- [ ] Insight generation prompts

**Synthesis Crisis:**
- [ ] **First Synthesis Crisis: Conflicting Duties**
  - [ ] Setup narrative
  - [ ] Conflicting mentor advice
  - [ ] Impossible choice scenario
  - [ ] Multiple valid outcomes
  - [ ] Reflection on choice

**Reflection Prompts:**
- [ ] After major choices
- [ ] After mentor teachings
- [ ] After synthesis moments
- [ ] Periodic reflection prompts

**Insight Types:**
- [ ] Pattern recognition ("You often choose...")
- [ ] Contradiction identification ("You said X but did Y")
- [ ] Growth tracking ("You've changed from...")
- [ ] Philosophical alignment ("Your choices align with...")

### Implementation Tasks

#### Week 1-2: Journal System
- [ ] Design journal data model
- [ ] Implement journal backend
- [ ] Build journal API endpoints
- [ ] Create journal UI components
- [ ] Implement auto-entry generation

#### Week 3: Insight Generation
- [ ] Design insight generation system
- [ ] Implement LLM-based insights
- [ ] Build pattern detection
- [ ] Create insight visualization
- [ ] Test insight quality

#### Week 4: Reasoning Analysis
- [ ] Design reasoning analysis system
- [ ] Implement free-text processing
- [ ] Build philosophical framework detection
- [ ] Create analysis feedback
- [ ] Test analysis accuracy

#### Week 5: Synthesis System
- [ ] Design synthesis crisis system
- [ ] Implement conflict detection
- [ ] Build synthesis moment generation
- [ ] Create synthesis UI
- [ ] Test synthesis experience

#### Week 6: Integration & Content
- [ ] Integrate all systems
- [ ] Create reflection prompts
- [ ] Implement first synthesis crisis
- [ ] Build narrative connections
- [ ] Test full flow

#### Week 7: Polish & Testing
- [ ] UI/UX polish
- [ ] Insight quality refinement
- [ ] Testing (unit + integration)
- [ ] User testing (5-8 testers)
- [ ] Bug fixes

#### Week 8: Buffer & Refinement
- [ ] Address feedback
- [ ] Refine insights
- [ ] Improve synthesis experience
- [ ] Documentation updates

### Testing Requirements

**Unit Tests:**
- [ ] Journal management
- [ ] Pattern detection
- [ ] Reasoning analysis
- [ ] Synthesis detection

**Integration Tests:**
- [ ] Journal entry flow
- [ ] Insight generation flow
- [ ] Synthesis crisis flow
- [ ] Reflection integration

**User Testing:**
- [ ] Journal usefulness
- [ ] Insight meaningfulness
- [ ] Synthesis crisis engagement
- [ ] Reflection depth

### Deliverables

1. **Playable Build:**
   - Working journal system
   - AI-generated insights
   - First synthesis crisis
   - Reflection system

2. **Documentation:**
   - Journal system design
   - Insight generation guide
   - Synthesis system guide

### Dependencies for Phase 5

- Journal system must support legacy tracking
- Synthesis system must support multiple crises
- World state must support creation system

---

## Phase 5: Full Narrative Arc & Advanced Features

**Duration:** 8-12 weeks  
**Goal:** Complete Act I, begin Act II, add advanced features

### Success Criteria

- ✅ Complete Act I narrative (The Disruption)
- ✅ All 7 core mentors implemented
- ✅ Beginning of Act II (2-3 regions fully implemented)
- ✅ Legacy system works
- ✅ Creation system functional
- ✅ Advanced synthesis moments
- ✅ ~15-20 hours of playable content

### Technical Requirements

#### Backend

**New Data Models:**
- [ ] Creation model (art, writings, structures)
- [ ] Legacy model
- [ ] NPCInteraction model
- [ ] Questline model

**New Endpoints:**
- [ ] Create creation endpoint
- [ ] Get legacy endpoint
- [ ] Track creation impact endpoint
- [ ] NPC interaction endpoints
- [ ] Questline management endpoints

**Legacy System:**
- [ ] Legacy tracking
- [ ] Persistence calculation
- [ ] Impact measurement
- [ ] Mutation tracking (how creations change)

**Creation System:**
- [ ] Creation types (art, writing, structure, teaching)
- [ ] Creation impact calculation
- [ ] Creation persistence
- [ ] Creation mutation

**Advanced Features:**
- [ ] NPC-to-NPC interactions
- [ ] Philosophical lens switching
- [ ] Advanced questlines
- [ ] Multiple synthesis crises

#### Frontend

**New Components:**
- [ ] Creation interface
- [ ] Legacy visualization
- [ ] Creation gallery
- [ ] Lens switching UI
- [ ] Advanced questline UI

**Enhanced Components:**
- [ ] All previous components with new features
- [ ] Enhanced world view
- [ ] Enhanced relationship view

**New Screens:**
- [ ] Creation screen
- [ ] Legacy screen
- [ ] Questline overview

**Core Logic:**
- [ ] LegacyTracker class
- [ ] CreationManager class
- [ ] LensSwitcher class
- [ ] QuestlineManager class

### Content Requirements

**Complete Act I:**
- [ ] The Disruption (multiple triggers)
- [ ] First mentor encounter
- [ ] Choice to begin journey
- [ ] Transition to Act II

**All 7 Core Mentors:**
- [ ] Marcus (Stoic) - already implemented
- [ ] Kenji (Buddhist) - already implemented
- [ ] Sage (Existentialist) - already implemented
- [ ] Lin (Confucian) - full implementation
- [ ] Naima (Taoist) - full implementation
- [ ] Asha (Virtue Ethics) - full implementation
- [ ] Kofi (Ubuntu) - full implementation

**Act II Beginning:**
- [ ] 2-3 regions fully implemented
- [ ] Regional questlines
- [ ] Cross-region narrative
- [ ] Second synthesis crisis setup

**Legacy System:**
- [ ] Creation types and mechanics
- [ ] Persistence rules
- [ ] Impact calculation
- [ ] Mutation examples

**Advanced Features:**
- [ ] Philosophical lens implementations
- [ ] NPC interaction system
- [ ] Advanced questlines

### Implementation Tasks

#### Week 1-2: Complete Act I
- [ ] Finalize Act I narrative
- [ ] Implement all disruption triggers
- [ ] Create transition to Act II
- [ ] Test Act I flow

#### Week 3-4: Remaining Mentors
- [ ] Implement Lin (Confucian)
- [ ] Implement Naima (Taoist)
- [ ] Implement Asha (Virtue Ethics)
- [ ] Implement Kofi (Ubuntu)
- [ ] Test mentor distinctiveness

#### Week 5-6: Legacy System
- [ ] Design legacy system
- [ ] Implement creation system
- [ ] Build legacy tracking
- [ ] Create legacy UI
- [ ] Test legacy mechanics

#### Week 7-8: Act II Beginning
- [ ] Expand regions
- [ ] Create regional questlines
- [ ] Implement cross-region narrative
- [ ] Build Act II content
- [ ] Test Act II flow

#### Week 9-10: Advanced Features
- [ ] Implement lens switching
- [ ] Build NPC interactions
- [ ] Create advanced questlines
- [ ] Implement second synthesis crisis
- [ ] Test advanced features

#### Week 11: Integration & Polish
- [ ] Integrate all systems
- [ ] Polish UI/UX
- [ ] Balance gameplay
- [ ] Performance optimization

#### Week 12: Testing & Refinement
- [ ] Comprehensive testing
- [ ] User testing (10+ testers)
- [ ] Bug fixes
- [ ] Documentation
- [ ] Final polish

### Testing Requirements

**Unit Tests:**
- [ ] All new systems
- [ ] Legacy tracking
- [ ] Creation system
- [ ] Lens switching

**Integration Tests:**
- [ ] Full Act I flow
- [ ] Act II beginning flow
- [ ] Legacy system integration
- [ ] Advanced features integration

**User Testing:**
- [ ] Complete Act I experience
- [ ] Act II engagement
- [ ] Legacy system meaningfulness
- [ ] Overall game experience

### Deliverables

1. **Playable Build:**
   - Complete Act I
   - Beginning of Act II
   - All 7 core mentors
   - Legacy system
   - Advanced features

2. **Documentation:**
   - Complete system documentation
   - Content creation guides
   - Testing documentation

### Dependencies for Phase 6

- All systems must be production-ready
- Content pipeline must be established
- Performance must be optimized

---

## Phase 6: Complete Experience (Future)

**Duration:** TBD (Future Phase)  
**Goal:** Complete game as per GDD

### Scope

- Complete Act II (all regions, all mentors)
- Complete Act III (The Crucible)
- Epilogue system
- All synthesis crises
- Complete legacy system
- All advanced features
- Full narrative arc
- Production polish

### Implementation

This phase will be planned in detail after Phase 5 completion, based on:
- Player feedback from Phase 5
- Technical learnings
- Resource availability
- Market validation

---

## Cross-Phase Considerations

### Architecture

**Maintainability:**
- Keep code modular and well-documented
- Follow established patterns
- Regular code reviews
- Refactoring as needed

**Scalability:**
- Design systems to handle growth
- Optimize database queries
- Implement caching strategies
- Monitor performance

**Extensibility:**
- Design APIs for future features
- Keep data models flexible
- Abstract complex logic
- Document extension points

### Content Pipeline

**Content Creation Process:**
1. Design content (narrative, dialogue, choices)
2. Create data files (JSON/YAML)
3. Implement in game
4. Test and refine
5. Document

**Content Management:**
- Version control for content files
- Content review process
- LLM prompt refinement
- Quality assurance

### Testing Strategy

**Continuous Testing:**
- Unit tests for each phase
- Integration tests for new features
- User testing at phase completion
- Performance testing
- Security testing

**Test Coverage Goals:**
- Phase 1: 60% coverage
- Phase 2: 65% coverage
- Phase 3: 70% coverage
- Phase 4: 75% coverage
- Phase 5: 80% coverage

### Documentation

**Living Documentation:**
- Update architecture docs each phase
- Document API changes
- Maintain setup guides
- Keep design decisions log
- Update user documentation

### Performance Targets

**Phase 1:**
- API response: < 500ms
- LLM response: < 10s
- Page load: < 3s

**Phase 2-3:**
- API response: < 300ms
- LLM response: < 8s
- Page load: < 2s

**Phase 4-5:**
- API response: < 200ms
- LLM response: < 5s
- Page load: < 1.5s

---

## Risk Management

### Technical Risks

**Risk: LLM Response Quality**
- **Mitigation:** Extensive prompt engineering, response validation, fallback content
- **Contingency:** Hybrid system with handcrafted content

**Risk: LLM Cost Overruns**
- **Mitigation:** Aggressive caching, tiered model usage, cost monitoring
- **Contingency:** Optimize prompts, use cheaper models where appropriate

**Risk: Performance Issues**
- **Mitigation:** Regular performance testing, optimization, caching
- **Contingency:** Scale infrastructure, optimize queries

**Risk: Database Complexity**
- **Mitigation:** Careful schema design, regular optimization, indexing
- **Contingency:** Database migration, query optimization

### Content Risks

**Risk: Content Quality**
- **Mitigation:** Content review process, LLM quality checks, user testing
- **Contingency:** Iterative refinement, content updates

**Risk: Narrative Coherence**
- **Mitigation:** Narrative design documents, content tracking, regular reviews
- **Contingency:** Narrative revisions, content restructuring

### Project Risks

**Risk: Scope Creep**
- **Mitigation:** Strict phase boundaries, feature freeze before testing
- **Contingency:** Defer features to next phase

**Risk: Timeline Delays**
- **Mitigation:** Realistic estimates, buffer time, regular check-ins
- **Contingency:** Adjust scope, extend timeline

**Risk: Resource Constraints**
- **Mitigation:** Prioritize core features, efficient development
- **Contingency:** Adjust phases, extend timeline

---

## Success Metrics

### Phase 1 Metrics

- **Technical:**
  - API response time < 500ms
  - LLM response time < 10s
  - Zero critical bugs
  - 60% test coverage

- **Content:**
  - Dialogue quality score > 4/5 (user rating)
  - LLM response appropriateness > 80%
  - Content completion rate > 90%

- **User Experience:**
  - User satisfaction > 4/5
  - Completion rate > 70%
  - Return rate > 50%

### Phase 2 Metrics

- **Technical:**
  - API response time < 300ms
  - LLM response time < 8s
  - Zero critical bugs
  - 65% test coverage

- **Content:**
  - Mentor distinctiveness score > 4/5
  - Relationship progression satisfaction > 4/5
  - Content completion rate > 85%

- **User Experience:**
  - User satisfaction > 4/5
  - Average session length > 30 minutes
  - Return rate > 60%

### Phase 3 Metrics

- **Technical:**
  - API response time < 300ms
  - World state update time < 1s
  - Zero critical bugs
  - 70% test coverage

- **Content:**
  - Region distinctiveness > 4/5
  - Consequence meaningfulness > 4/5
  - Time management engagement > 4/5

- **User Experience:**
  - User satisfaction > 4.5/5
  - Average session length > 45 minutes
  - Return rate > 70%

### Phase 4 Metrics

- **Technical:**
  - Insight generation time < 5s
  - Reasoning analysis accuracy > 75%
  - Zero critical bugs
  - 75% test coverage

- **Content:**
  - Journal usefulness > 4/5
  - Insight meaningfulness > 4/5
  - Synthesis crisis engagement > 4.5/5

- **User Experience:**
  - User satisfaction > 4.5/5
  - Reflection depth rating > 4/5
  - Return rate > 75%

### Phase 5 Metrics

- **Technical:**
  - API response time < 200ms
  - LLM response time < 5s
  - Zero critical bugs
  - 80% test coverage

- **Content:**
  - Act I completion rate > 80%
  - Overall content quality > 4.5/5
  - Legacy system engagement > 4/5

- **User Experience:**
  - User satisfaction > 4.5/5
  - Average playtime > 15 hours
  - Return rate > 80%
  - Recommendation rate > 70%

---

## Conclusion

This phased implementation plan provides:

1. **Clear milestones** with deliverable value at each phase
2. **Manageable scope** for each development cycle
3. **Early validation** of core gameplay mechanics
4. **Iterative improvement** based on user feedback
5. **Risk mitigation** through incremental development
6. **Flexible timeline** with buffer for unexpected issues

Each phase builds on the previous one while remaining playable and testable. This approach maximizes learning, minimizes risk, and ensures the final product meets player expectations.

**Next Steps:**
1. Review and approve this plan
2. Set up development environment
3. Begin Phase 1 implementation
4. Establish regular review cycles
5. Plan user testing sessions

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Next Review:** After Phase 1 completion

