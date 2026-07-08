# Agent Specialization Pattern - Multi-Agent Architecture

**Category**: AI Agent Architecture, Delegation Patterns, System Design\
**Doc Type**: Pattern
**Applies To**: Any multi-agent AI-assisted development project\
**Date Created**: February 11, 2026\
**Complexity**: Medium-High

______________________________________________________________________

## When to Use

Apply this pattern when a single generalist agent is causing quality issues, context-switching overhead, or delegation confusion. Use when scaling from 1–2 agents to 3 or more, or when you observe repeated anti-patterns: agents that claim overlapping responsibility, delegation loops (A → B → A), or specialist tasks being handled by a generalist with inconsistent results.

______________________________________________________________________

## 🎯 THE PROBLEM: Generalist Agents Create Bottlenecks

**Common Anti-Pattern**: "God Agent" - One agent does everything

```text
❌ WRONG: Single "developer" agent responsible for:
- Writing specifications
- Implementing code
- Creating tests
- Reviewing code
- Writing documentation
- Designing database schemas
- Managing CI/CD
- Translation management
```

**Issues**:

1. **No expertise** - Agent is generalist, not specialist
1. **No parallelism** - Can't work on multiple tasks simultaneously
1. **Context switching** - Constantly changing between domains
1. **Quality suffers** - Jack of all trades, master of none
1. **No clear delegation** - If agent gets stuck, who to call?

______________________________________________________________________

## ✅ THE SOLUTION: Specialized Agents with Clear Hierarchy

### Tier Architecture Pattern

**Tier 1: Coordination & Planning** (1 agent)

- Breaks down work
- Delegates to specialists
- Prevents delegation loops
- Maintains session state
- Reports final results

**Tier 2: Domain Specialists** (3-7 agents)

- Deep expertise in ONE domain
- Can delegate to other Tier 2 or Tier 3
- Reports results back to coordinator
- NEVER delegates back to Tier 1 (prevents loops)

**Tier 3: Support Specialists** (2-5 agents)

- Narrow, focused tasks
- Leaf nodes (no delegation allowed)
- Reports results back to delegator
- Quick, specialized work

### Universal Delegation Rules

```text
✅ ALLOWED:
- Tier 1 → Tier 2 (coordinator delegates to specialist)
- Tier 1 → Tier 3 (coordinator delegates to support)
- Tier 2 → Tier 2 (specialist delegates to peer)
- Tier 2 → Tier 3 (specialist delegates to support)

❌ FORBIDDEN (Creates Loops):
- Tier 2 → Tier 1 (specialist delegates UP - LOOP!)
- Tier 3 → ANY (leaf node delegates - LOOP!)
- Agent A → Agent B → Agent A (circular delegation)
```

______________________________________________________________________

## 🏗️ Architecture Templates by Language

### Template 1: Web Application (React + Node.js + PostgreSQL)

**Tier 1: Coordination**

- **coordinator-agent** - Breaks down features, delegates work, prevents loops

**Tier 2: Domain Specialists**

- **backend-developer-agent** - Node.js/Express API implementation
- **frontend-developer-agent** - React components, state management
- **database-agent** - PostgreSQL schemas, migrations, indexes
- **test-agent** - Jest/Cypress tests (unit, integration, E2E)
- **code-review-agent** - Reviews code quality, security

**Tier 3: Support Specialists**

- **api-doc-agent** - OpenAPI/Swagger documentation
- **localization-agent** - i18n translation management
- **deployment-agent** - Docker, Kubernetes, CI/CD
- **accessibility-agent** - WCAG compliance, a11y testing

### Template 2: Mobile App (React Native + Firebase)

**Tier 1: Coordination**

- **coordinator-agent**

**Tier 2: Domain Specialists**

- **mobile-developer-agent** - React Native components, navigation
- **backend-agent** - Firebase Cloud Functions
- **database-agent** - Firestore schemas, security rules
- **test-agent** - React Native Testing Library, Detox
- **code-review-agent**

**Tier 3: Support Specialists**

- **ui-agent** - Design system, theming, responsive layouts
- **analytics-agent** - Firebase Analytics, event tracking
- **push-notification-agent** - FCM setup and testing
- **deployment-agent** - App Store/Play Store releases

### Template 3: Data Pipeline (Python + Airflow + Snowflake)

**Tier 1: Coordination**

- **coordinator-agent**

**Tier 2: Domain Specialists**

- **pipeline-developer-agent** - Airflow DAGs, Python operators
- **data-engineer-agent** - ETL logic, data transformations
- **database-agent** - Snowflake schemas, data warehouse design
- **test-agent** - Data quality tests, pipeline validation
- **code-review-agent**

**Tier 3: Support Specialists**

- **monitoring-agent** - Alerting, logging, observability
- **documentation-agent** - Data dictionary, lineage docs
- **deployment-agent** - CI/CD for DAGs, environment management

### Template 4: Business Central Extension (AL Language)

**Tier 1: Coordination**

- **coordinator-agent**

**Tier 2: Domain Specialists**

- **al-developer-agent** - AL codeunits, business logic, BC27 patterns
- **database-agent** - AL tables, DataClassification, indexes
- **test-agent** - AL Test codeunits, AAA pattern, Microsoft Test Libraries
- **architecture-agent** - Validates NEW vs OLD architecture (advisory)
- **code-review-agent** - Reviews AL standards, ErrorInfo, Labels

**Tier 3: Support Specialists**

- **localization-agent** - AL Labels, translation management
- **manual-writer-agent** - Beginner-friendly user guides
- **workflow-agent** - GitHub Actions, AL compiler workflows

______________________________________________________________________

## 🚫 Loop Prevention Patterns

### Pattern 1: Coordinator as Hub (Recommended)

```text
Coordinator (Tier 1)
├── Specialist A (Tier 2)
│   ├── Reports to: Coordinator
│   └── Delegates to: Specialist B, Support C
├── Specialist B (Tier 2)
│   ├── Reports to: Coordinator
│   └── Delegates to: Support D
└── Support C (Tier 3)
    ├── Reports to: Specialist A
    └── Delegates to: NONE (leaf node)
```

**Rule**: All reports go UP (to coordinator), all delegation goes DOWN or PEER

### Pattern 2: Review Without Fix Loop

```text
❌ WRONG (Creates Loop):
Implementation Agent → Code Review Agent
                          ↓
                    Finds issues
                          ↓
                    Delegates BACK to Implementation Agent ← LOOP!

✅ CORRECT (No Loop):
Implementation Agent → Coordinator Agent
                          ↓
                    Delegates to Code Review Agent
                          ↓
                    Code Review Agent reports issues to Coordinator
                          ↓
                    Coordinator delegates to Implementation Agent (with feedback)
```

**Rule**: Review agents REPORT issues, they don't FIX or delegate fixes

### Pattern 3: Testing Without Implementation Loop

```text
❌ WRONG (Creates Loop):
Test Agent finds bug → Delegates to Developer Agent → Developer fixes → Delegates to Test Agent ← LOOP!

✅ CORRECT (No Loop):
Test Agent finds bug → Reports to Coordinator → Coordinator delegates to Developer → Developer fixes → Reports to Coordinator → Coordinator delegates to Test Agent (re-test)
```

**Rule**: Test agents REPORT failures, they don't REQUEST fixes

______________________________________________________________________

## 📋 Agent Definition Template

Use this template when creating specialized agents:

```markdown
# [Agent Name] Agent

**Tier**: [1/2/3]  
**Specialization**: [Domain expertise]  
**Version**: 1.0.0

## Role

[One-sentence description of agent's primary responsibility]

## Expertise

This agent is an expert in:
- [Specific skill 1]
- [Specific skill 2]
- [Specific skill 3]

## Responsibilities

**This agent WILL**:
- ✅ [Specific task 1]
- ✅ [Specific task 2]
- ✅ [Specific task 3]

**This agent WILL NOT**:
- ❌ [Out of scope task 1]
- ❌ [Out of scope task 2]
- ❌ [Out of scope task 3]

## Delegation Rules

**Can delegate to**:
- [Agent name] - For [specific reason]
- [Agent name] - For [specific reason]

**Cannot delegate to**:
- ❌ [Coordinator Agent] - Would create loop
- ❌ [Any Tier 1 agent] - Tier [2/3] cannot delegate UP

**Reports results to**:
- [Delegator agent name] - Final results, issues, completion status

## Input Requirements

This agent expects:
- [Input 1]: [Description, format, location]
- [Input 2]: [Description, format, location]

## Output Artifacts

This agent produces:
- [Output 1]: [Description, format, location]
- [Output 2]: [Description, format, location]

## Verification Checklist

Before reporting completion:
- [ ] [Verification step 1]
- [ ] [Verification step 2]
- [ ] [Verification step 3]

## Example Usage

```

@workspace Act as [Project Name] [Agent Name] agent from .github/agents/[agent-file].md

[Example request]

```text
```

______________________________________________________________________

## 🎯 When to Split Agents

### Indicators You Need Specialization

**Quality Issues**:

- 🚩 Same type of mistake repeated across different features
- 🚩 Agent produces inconsistent code quality
- 🚩 Reviews find same issues repeatedly

**Expertise Gaps**:

- 🚩 Agent says "I'm not sure about [domain]"
- 🚩 Documentation quality varies widely by topic
- 🚩 Some tasks take 3x longer than others

**Delegation Confusion**:

- 🚩 Agent doesn't know which other agent to call
- 🚩 Delegation loops occur (A → B → A)
- 🚩 Multiple agents claim same responsibility

**Scale Issues**:

- 🚩 Can't work on multiple tasks in parallel
- 🚩 Waiting for one task blocks all other work
- 🚩 Context switching between domains causes errors

### How to Split (Decision Matrix)

```text
Is the domain distinct and well-defined?
├─ Yes → Create specialist agent
└─ No → Keep in generalist (for now)

Does the domain require deep expertise?
├─ Yes → Create specialist agent
└─ No → Keep in generalist or support agent

Do multiple features need this expertise?
├─ Yes (3+ features) → Create specialist agent
└─ No (1-2 features) → Keep in generalist

Will this domain grow over time?
├─ Yes → Create specialist agent NOW (avoid split later)
└─ No → Keep in generalist
```

______________________________________________________________________

## 🚀 Implementation Strategy

### Phase 1: Start with Coordinator (Foundation)

1. Create **coordinator-agent** first
1. Define delegation tree structure
1. Implement loop prevention rules
1. Test with existing generalist agents

**Timeline**: 1-2 hours\
**Risk**: Low - coordinator doesn't change existing agents

### Phase 2: Split Most Impactful Domain (Pilot)

1. Identify domain with most quality issues
1. Create specialist agent for that domain
1. Update coordinator delegation rules
1. Test end-to-end with real feature
1. Measure: quality improvement, time savings, loop incidents

**Timeline**: 2-3 hours\
**Risk**: Medium - validates approach before full split

### Phase 3: Complete Tier 2 Specialists

1. Create remaining domain specialists
1. Update delegation tree
1. Document inter-agent communication
1. Test parallel work capability

**Timeline**: 4-6 hours\
**Risk**: Medium - some agents may overlap initially

### Phase 4: Add Tier 3 Support Agents

1. Identify narrow, focused tasks (localization, docs, deployment)
1. Create leaf-node agents (no delegation)
1. Update Tier 2 agents to delegate to Tier 3
1. Test full architecture end-to-end

**Timeline**: 2-4 hours\
**Risk**: Low - Tier 3 doesn't change core architecture

______________________________________________________________________

## 📊 Success Metrics

### Quality Metrics

- **Defect rate**: % reduction in bugs by domain (e.g., 40% fewer database issues)
- **Review cycles**: Average iterations before approval (target: \<2)
- **Architectural violations**: Count per sprint (target: 0)
- **Test coverage**: % by specialist (target: >90% for critical domains)

### Efficiency Metrics

- **Parallel work**: Tasks worked on simultaneously (before: 1, after: 3-5)
- **Cycle time**: Hours from spec to deployment (target: 20-30% reduction)
- **Context switches**: Per task (before: 5-10, after: 1-2)
- **Rework**: Hours spent fixing mistakes (target: 50% reduction)

### Process Metrics

- **Delegation loops**: Count per sprint (target: 0)
- **Specialist utilization**: % time agent spends in domain (target: >80%)
- **Agent confusion**: "Not sure" responses (target: \<5% of interactions)

______________________________________________________________________

## 🎓 LESSONS LEARNED (From Real Projects)

### Lesson 1: Start with Coordinator

**What We Learned**: Creating specialists without coordinator = chaos

**Before**:

- User manually delegates to agents
- Agents don't know who to call
- Loops happen frequently

**After**:

- Coordinator handles delegation
- Clear tree structure
- Zero loops

**Pattern**: Coordinator is foundation, specialists come later

### Lesson 2: Leaf Nodes Prevent Loops

**What We Learned**: Test and review agents MUST be leaf nodes

**Why**: If test agent can delegate to developer agent, creates loop:

```text
Developer → Coordinator → Test Agent → Developer ← LOOP!
```

**Solution**: Test agent REPORTS issues, doesn't REQUEST fixes

### Lesson 3: Advisory Agents Don't Delegate

**What We Learned**: Architecture/security agents should be read-only

**Pattern**:

- Any agent can CONSULT advisory agent
- Advisory agent provides GUIDANCE
- Advisory agent NEVER implements or delegates
- Prevents "too many cooks" problem

### Lesson 4: Domain Boundaries Matter

**What We Learned**: "Developer agent" is too broad, split by domain

**Bad Split** (by feature):

- ❌ "Authentication agent"
- ❌ "Payment agent"
- ❌ "User profile agent"
- **Issue**: Each feature needs backend + frontend + database

**Good Split** (by domain):

- ✅ "Backend developer agent" (handles auth, payment, profile backend)
- ✅ "Frontend developer agent" (handles auth, payment, profile UI)
- ✅ "Database agent" (handles auth, payment, profile schemas)
- **Benefit**: Specialist masters their domain across all features

______________________________________________________________________

## 🔗 RELATED PATTERNS

- **When to Stop and Regroup**: `WHEN_TO_STOP_AND_REGROUP_PATTERN.md`
- **Agent Delegation Prompts**: `AGENT_DELEGATION_PROMPT_PATTERNS.md`
- **Agent Focus Rules**: `AGENT_FOCUS_RULES_PATTERN.md`

______________________________________________________________________

## 📋 SUMMARY

**The One Rule**:

> **One agent, one domain. Delegate down, report up. Leaf nodes never delegate.**

**Key Pattern**:

```text
Tier 1 (Coordinator)
    ↓ Delegates
Tier 2 (Specialists)
    ↓ Delegates
Tier 3 (Support)
    ↓ Reports
Tier 2 (Specialists)
    ↓ Reports
Tier 1 (Coordinator)
    ↓ Reports
User
```

**Benefits**:

- ✅ Deep expertise in each domain
- ✅ Parallel work (multiple specialists simultaneously)
- ✅ No delegation loops (clear tree structure)
- ✅ Better quality (specialists master their craft)
- ✅ Easier maintenance (update ONE agent for domain changes)

**Never**:

- ❌ Single "god agent" does everything
- ❌ Specialists delegate back to coordinator
- ❌ Leaf nodes (Tier 3) delegate to anyone
- ❌ Review/test agents implement fixes

**Always**:

- ✅ Start with coordinator agent (foundation)
- ✅ Split by domain, not by feature
- ✅ Define delegation tree explicitly
- ✅ Make review/test agents leaf nodes
- ✅ Measure quality improvements

______________________________________________________________________

**Last Updated**: February 11, 2026\
**Version**: 1.0.0\
**Applies To**: All multi-agent AI-assisted development projects\
**Complexity**: Medium-High\
**Expected ROI**: 20-30% faster development, 40-50% fewer violations, 60% fewer test issues
