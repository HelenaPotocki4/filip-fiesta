# Multi-Agent Invocation Patterns

**Doc Type**: Pattern

**Reusable Pattern for AI Multi-Agent Systems with Multiple Invocation Methods**

## 🎯 Purpose

Prevent confusion when an AI agent system has:

1. **Agent definitions** (markdown files, config files)
1. **Task tool** (limited set of invocable agent types)
1. **Manual invocation** (user can call any agent directly)

**The Problem**: Agent file names ≠ Task tool types, causing confusion about which agents are available and how to invoke them.

**Applies To**: Any multi-agent AI system with multiple invocation methods

______________________________________________________________________

## When to Use

Apply when an agent receives an "agent not found" error after a task tool invocation, or when you need to understand which agents are available via the task tool vs manual invocation — and how to route correctly between them.

______________________________________________________________________

## 🚨 The Problem

### Symptom

Agent tries to delegate to "spec-writer-agent" via task tool → Error: "agent not found"

### Pattern

1. Agent definition exists: `.github/agents/spec-writer-agent.md` ✅
1. Agent tries: `task(agent_type='spec-writer-agent', ...)` ❌
1. Error: "ENOENT: no such file or directory"
1. Confusion: File exists, why can't I call it?
1. Discovery: Task tool has different agent type names!
1. Workaround: Use different agent with overlapping capability

### Why This Happens

- **Two invocation methods** (task tool vs manual) not clearly documented
- **Agent file names** don't match **task tool type names**
- **Limited task tool types** vs all available agent definitions
- **No mapping** between agent files and task tool types
- **Overlapping responsibilities** (multiple agents can do similar tasks)

______________________________________________________________________

## ✅ The Solution

### 1. Create Agent Invocation Matrix

Document the relationship between agent definitions and how they're invoked.

**Example Matrix** (Hypothetical - Illustrative Purpose):

> **Note**: This is a generic example showing the pattern. For this specific repository's agent mapping, see the "Repository-Specific Mapping" section below.

### Task Tool Available (AI agent can delegate)

| Agent Definition File   | Task Tool Type         | Primary Responsibility                            |
| ----------------------- | ---------------------- | ------------------------------------------------- |
| `code-review-agent.md`  | `'code-review'`        | Code quality review (secondary: can create specs) |
| `developer-agent.md`    | `'developer-agent'`    | General code implementation                       |
| `localization-agent.md` | `'localization-agent'` | Translation management                            |
| `workflow-agent.md`     | `'workflow-agent'`     | CI/CD workflows                                   |
| (built-in)              | `'explore'`            | Fast codebase exploration                         |
| (built-in)              | `'task'`               | Command execution with output                     |
| (built-in)              | `'general-purpose'`    | Full-capability agent                             |

### Manual Invocation Only (User calls directly)

| Agent Definition File   | Manual Invocation                      | Primary Responsibility          |
| ----------------------- | -------------------------------------- | ------------------------------- |
| `spec-writer-agent.md`  | `@workspace /agent:spec-writer-agent`  | Create specifications (primary) |
| `coordinator-agent.md`  | `@workspace /agent:coordinator-agent`  | Project coordination            |
| `architecture-agent.md` | `@workspace /agent:architecture-agent` | Architecture validation         |
| `database-agent.md`     | `@workspace /agent:database-agent`     | Database schema design          |
| `test-agent.md`         | `@workspace /agent:test-agent`         | Test creation                   |

______________________________________________________________________

### Repository-Specific Agent Mapping

**Actual agents in this repository** (`.github/agents/`):

### Task Tool Available

| Agent File              | Task Tool Type         | Primary Responsibility                   |
| ----------------------- | ---------------------- | ---------------------------------------- |
| `developer-agent.md`    | `'developer-agent'`    | Code implementation, feature development |
| `reviewer-agent.md`     | `'reviewer-agent'`     | Code review, specifications              |
| `localization-agent.md` | `'localization-agent'` | Translation management                   |
| `workflow-agent.md`     | `'workflow-agent'`     | GitHub Actions workflows                 |
| (built-in)              | `'explore'`            | Fast codebase exploration                |
| (built-in)              | `'task'`               | Command execution                        |
| (built-in)              | `'general-purpose'`    | Full-capability agent                    |

### Manual Invocation Only

| Agent File               | Manual Invocation                       | Primary Responsibility |
| ------------------------ | --------------------------------------- | ---------------------- |
| `spec-writer-agent.md`   | `@workspace /agent:spec-writer-agent`   | Create specifications  |
| `manual-writer-agent.md` | `@workspace /agent:manual-writer-agent` | User manual creation   |

**Note**: If you add custom agents, update this mapping to prevent invocation confusion.

______________________________________________________________________

### 2. Document Two Invocation Methods

**Method 1: Task Tool (AI Agent Delegation)**

```python
# Base agent delegates to specialist
task(
    agent_type='code-review',  # ← Must be task tool type
    description='Review code',
    prompt='...'
)
```

**Limitations**:

- ✅ Only certain agents available
- ✅ Agent types may not match file names
- ❌ Can't access all specialist agents

**Method 2: Manual Invocation (User Direct Call)**

```text
@workspace /agent:spec-writer-agent  [task description]
```

**Advantages**:

- ✅ Access to ALL agent definitions
- ✅ Explicit agent selection
- ✅ Primary specialist agents available
- ✅ No task tool limitations

### 3. Create Decision Guide

**When AI Agent Should Delegate** (Task Tool):

- ✅ Quick exploration needed (`agent_type='explore'`)
- ✅ Command execution (`agent_type='task'`)
- ✅ General code implementation (`agent_type='developer-agent'`)
- ✅ Code review (`agent_type='code-review'`)

**When User Should Invoke Manually**:

- ✅ Need primary specialist (spec-writer for specs, not code-review)
- ✅ Agent not in task tool types
- ✅ Explicit agent selection desired
- ✅ Complex multi-step workflow requiring specific expertise

### 4. Handle Agent Type Mismatches

**Pattern for AI Agent**:

```python
def delegate_to_specialist(task_type: str):
    """Delegate to specialist agent with fallback."""
    
    # Primary agent mapping
    primary_agents = {
        'create_spec': 'spec-writer-agent',  # File name
        'review_code': 'code-review-agent',
        'write_code': 'developer-agent',
    }
    
    # Task tool available types
    task_tool_types = {
        'spec-writer-agent': None,  # Not available!
        'code-review-agent': 'code-review',  # Available
        'developer-agent': 'developer-agent',  # Available
    }
    
    primary = primary_agents.get(task_type)
    task_type_name = task_tool_types.get(primary)
    
    if task_type_name:
        # Primary agent available via task tool
        return task(agent_type=task_type_name, ...)
    else:
        # Fallback: Use secondary agent OR tell user
        if task_type == 'create_spec':
            # Fallback: code-review can create specs (secondary)
            return task(agent_type='code-review', ...)
            # Also tell user:
            # "Or invoke @workspace /agent:spec-writer-agent for primary spec creation"
```

______________________________________________________________________

## 📊 Real-World Example

**From**: BE-terna Retail project (Feb 11, 2026)

### What Happened

**Task**: Create BC27 comprehensive modernization specification

**Attempt 1**:

```python
task(agent_type='spec-writer-agent', ...)
```

**Error**: "spec-writer-agent.md: ENOENT: no such file or directory"

**Problem**:

- Agent definition exists: `.github/agents/spec-writer-agent.md` ✅
- But task tool doesn't recognize `'spec-writer-agent'` as valid type ❌

**Attempt 2**:

```python
task(agent_type='code-review', ...)  # ✅ Works!
```

**Result**:

- Code Review agent created spec (secondary capability)
- Spec created successfully ✅
- But used secondary agent, not primary specialist

**Better Approach**:
User invokes: `@workspace /agent:spec-writer-agent Create BC27 spec...`

- Uses primary specialist ✅
- Direct, explicit, no task tool limitation ✅

______________________________________________________________________

## 🔍 Decision Matrix

### Creating Specifications

| Method    | Agent       | Primary/Secondary | Invocation                            |
| --------- | ----------- | ----------------- | ------------------------------------- |
| **Best**  | Spec Writer | Primary           | `@workspace /agent:spec-writer-agent` |
| **OK**    | Code Review | Secondary         | `task(agent_type='code-review', ...)` |
| **Wrong** | Developer   | Not responsible   | ❌                                    |

### Code Implementation

| Method    | Agent                       | Primary/Secondary | Invocation                                |
| --------- | --------------------------- | ----------------- | ----------------------------------------- |
| **Best**  | Language-Specific Developer | Primary           | `@workspace /agent:al-developer-agent`    |
| **OK**    | General Developer           | Secondary         | `task(agent_type='developer-agent', ...)` |
| **Wrong** | Code Review                 | Not responsible   | ❌                                        |

### Project Coordination

| Method    | Agent       | Primary/Secondary | Invocation                               |
| --------- | ----------- | ----------------- | ---------------------------------------- |
| **Best**  | Coordinator | Primary           | `@workspace /agent:coordinator-agent`    |
| **OK**    | Base Agent  | Implicit          | (no delegation)                          |
| **Wrong** | Task tool   | Not available     | ❌ `task(agent_type='coordinator', ...)` |

______________________________________________________________________

## ⚠️ Common Mistakes

### Mistake #1: Assuming File Name = Task Tool Type

❌ **WRONG**:

```python
# File exists: spec-writer-agent.md
task(agent_type='spec-writer-agent', ...)  # Error!
```

✅ **CORRECT**:

```python
# Check task tool available types first!
available_types = ['code-review', 'developer-agent', 'explore', 'task', ...]

if 'spec-writer-agent' in available_types:
    task(agent_type='spec-writer-agent', ...)
else:
    # Fallback or tell user
    task(agent_type='code-review', ...)  # Secondary capability
    # Tell user: "Or @workspace /agent:spec-writer-agent for primary"
```

### Mistake #2: Not Documenting Invocation Methods

❌ **WRONG** (in agent documentation):

```markdown
## Spec Writer Agent
Creates feature specifications.
```

✅ **CORRECT**:

```markdown
## Spec Writer Agent

**Invocation**:
- **Manual**: `@workspace /agent:spec-writer-agent` (recommended)
- **Task Tool**: Not available (use `code-review` as fallback)

**Primary Responsibility**: Create specifications
**Secondary Options**: Code Review agent can also create specs
```

### Mistake #3: Silent Fallback Without Explanation

❌ **WRONG**:

```python
# User asked for spec-writer, but we silently use code-review
task(agent_type='code-review', prompt='Create spec...')
# User doesn't know we used different agent!
```

✅ **CORRECT**:

```python
# Explain the fallback
print("Spec Writer agent not available via task tool.")
print("Using Code Review agent (secondary spec capability).")
print("Alternative: @workspace /agent:spec-writer-agent")
task(agent_type='code-review', prompt='Create spec...')
```

______________________________________________________________________

## 🧪 Testing Pattern

### Test: Agent Invocation Matrix Accuracy

```python
def test_agent_invocation_matrix():
    """Verify agent definitions match task tool types."""
    
    # Get all agent definition files
    agent_files = glob('.github/agents/*-agent.md')
    
    # Get task tool available types
    task_tool_types = ['code-review', 'developer-agent', 'explore', ...]
    
    # Create mapping
    mapping = {}
    for agent_file in agent_files:
        agent_name = extract_name(agent_file)  # e.g., 'spec-writer-agent'
        
        # Check if available in task tool
        if agent_name in task_tool_types:
            mapping[agent_name] = 'task_tool'
        else:
            mapping[agent_name] = 'manual_only'
    
    # Document the mapping
    print("Task Tool Available:")
    for name, method in mapping.items():
        if method == 'task_tool':
            print(f"  ✅ {name}")
    
    print("\nManual Invocation Only:")
    for name, method in mapping.items():
        if method == 'manual_only':
            print(f"  ⚠️  {name}")
```

______________________________________________________________________

## 🤖 AI Agent Implementation

### Pattern: Check Before Delegating

```python
class BaseAgent:
    """Base agent that delegates to specialists."""
    
    # Task tool available types (system-specific)
    TASK_TOOL_TYPES = [
        'explore', 'task', 'general-purpose', 
        'code-review', 'developer-agent', 
        'localization-agent', 'workflow-agent'
    ]
    
    # Primary agent for each task type
    PRIMARY_AGENTS = {
        'create_spec': 'spec-writer-agent',
        'review_code': 'code-review-agent',
        'write_code': 'developer-agent',
        'write_tests': 'test-agent',
        'design_db': 'database-agent',
    }
    
    # Fallback agents (secondary capabilities)
    FALLBACK_AGENTS = {
        'spec-writer-agent': 'code-review',  # code-review can create specs
        'test-agent': 'developer-agent',      # developer can write tests
    }
    
    def delegate_task(self, task_type: str, prompt: str):
        """Delegate to specialist with intelligent fallback."""
        
        # Get primary agent
        primary = self.PRIMARY_AGENTS.get(task_type)
        
        # Check if primary available via task tool
        if primary in self.TASK_TOOL_TYPES:
            # Direct delegation
            return self.task(agent_type=primary, prompt=prompt)
        
        # Check if fallback available
        fallback = self.FALLBACK_AGENTS.get(primary)
        if fallback and fallback in self.TASK_TOOL_TYPES:
            # Use fallback with explanation
            self.log(f"Primary agent '{primary}' not in task tool.")
            self.log(f"Using fallback: '{fallback}'")
            self.log(f"Alternative: User can invoke @workspace /agent:{primary}")
            return self.task(agent_type=fallback, prompt=prompt)
        
        # No task tool option - recommend manual invocation
        self.log(f"Agent '{primary}' only available via manual invocation:")
        self.log(f"  @workspace /agent:{primary} {prompt[:50]}...")
        return None
```

______________________________________________________________________

## 📚 Documentation Template

### Agent README.md Template

````markdown
# Agent System Overview

## Invocation Methods

### Method 1: Task Tool (AI Agent Delegation)
Used when base agent delegates to specialists.

**Available Types**:
- `explore` - Fast codebase exploration
- `task` - Command execution
- `code-review` - Code review (can create specs)
- `developer-agent` - General development

**Example**:
```python
task(agent_type='code-review', prompt='Review changes')
````

### Method 2: Manual Invocation (User Direct Call)

Gives access to ALL specialist agents.

**Syntax**: `@workspace /agent:agent-name [task]`

**Available Agents**:

- `spec-writer-agent` - Create specifications (primary)
- `coordinator-agent` - Project coordination
- `architecture-agent` - Architecture validation
- `database-agent` - Database design
- And all task tool agents above

## Agent Mapping

| Task Type   | Primary Agent                | Task Tool Type         | Manual Invocation                     |
| ----------- | ---------------------------- | ---------------------- | ------------------------------------- |
| Create Spec | spec-writer-agent            | ❌ Not available       | `@workspace /agent:spec-writer-agent` |
|             | code-review-agent (fallback) | ✅ `'code-review'`     | `@workspace /agent:code-review-agent` |
| Review Code | code-review-agent            | ✅ `'code-review'`     | `@workspace /agent:code-review-agent` |
| Write Code  | developer-agent              | ✅ `'developer-agent'` | `@workspace /agent:developer-agent`   |

______________________________________________________________________

## 🎓 Summary

**Problem**: Agent definition files don't match task tool types, causing invocation confusion.

**Solution**:

1. ✅ Create agent invocation matrix
1. ✅ Document task tool types vs manual invocation
1. ✅ Provide fallback agents for unavailable primaries
1. ✅ Always tell user about manual invocation option

**Pattern**:

```text

Agent Definition File → Task Tool Type → Invocation Method
===================== =============== =================
spec-writer-agent.md (none) @workspace /agent:spec-writer-agent
code-review-agent.md 'code-review' task(agent_type='code-review', ...)
developer-agent.md 'developer-agent' task(agent_type='developer-agent', ...)

```

**Remember**:

- ✅ Task tool = Limited set of agents
- ✅ Manual invocation = ALL agents
- ✅ Primary agent preferred over fallback
- ✅ Document the mapping clearly!

______________________________________________________________________

**Applies To**: GitHub Copilot multi-agent systems, custom AI agent frameworks, any system with multiple invocation methods\
**Created**: February 11, 2026\
**Source Project**: BE-terna Retail (Business Central AL)\
**License**: Reusable pattern for any multi-agent AI system
