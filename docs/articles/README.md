# Project Knowledge Base

Welcome to the project knowledge base! This directory contains curated knowledge articles that capture patterns, workarounds, solutions, and best practices discovered during development.

---

## 📚 What is This?

The knowledge base is a **structured collection of reusable knowledge** that helps:

- **Developers** find solutions to common problems quickly
- **GitHub Copilot** provide context-aware assistance
- **Teams** preserve institutional knowledge
- **New contributors** learn project-specific patterns

Unlike session logs (which are chronological), knowledge articles are:
- ✅ **Organized by category** (patterns, workarounds, solutions, etc.)
- ✅ **Standardized format** (consistent structure across all articles)
- ✅ **Searchable** (by title, tags, keywords)
- ✅ **Maintained** (updated as needed, versioned)
- ✅ **Discoverable** (referenced in copilot instructions)

---

## 🚀 Quick Start

### Finding Knowledge

1. **Browse the index**: Open [INDEX.md](INDEX.md)
2. **Search by category**: Navigate to relevant section
3. **Use browser search**: Press Ctrl+F / Cmd+F to find keywords
4. **Ask Copilot**: Copilot can reference knowledge base automatically

### Creating New Knowledge (Simplified!)

**The easy way** - Just create files as you work, then let Copilot integrate them:

1. **Create file** in `docs/articles/` with any name (e.g., `my-pattern-notes.md`)
2. **Write quick notes** - Don't worry about format, just capture the knowledge
3. **Run Copilot command**: 
   ```
   @workspace Integrate knowledge files from docs/articles/
   ```
4. **Copilot will**:
   - Analyze your notes
   - Fill in the template structure
   - Update INDEX.md
   - Clean up temporary files
   - Create/modify files (you review and commit changes)
5. **After integrating**: Update `docs/CONTENT_MAP.md` — add the article to the relevant category table and update the "Last Updated" date

**Example quick note:**
```markdown
# Pattern: Using Interfaces for Multi-Phase Workflows

Problem: Need to let users customize different phases of a complex workflow

Solution: Create multiple interfaces (IValidator, IProcessor, IFinalizer) 
and have one strategy class implement all of them

Benefits:
- Single config point
- Each phase independently testable
- Easy to mock for testing
```

That's it! Copilot handles the rest.

---

## 📖 Knowledge Categories

### 🎯 Patterns

**Reusable design patterns** discovered in this project.

**Examples**:
- Interface composition pattern for multi-phase workflows
- Repository pattern with transaction management
- Observer pattern for event handling

**When to submit**:
- You discover a reusable code structure
- You implement a design pattern specific to this project
- You create an abstraction that others should use

### 🔧 Workarounds

**Solutions for known limitations** or issues in frameworks, tools, or dependencies.

**Examples**:
- BC AL compiler error workarounds
- Framework limitations and how to work around them
- Tool configuration issues and fixes

**When to submit**:
- You encounter a bug in a dependency
- You find a limitation in a framework
- You discover a tool configuration issue

### ✨ Solutions

**Problem-solving approaches** specific to this project.

### ⭐ Best Practices

**Recommended approaches** based on project experience.

### 🐛 Bug Fixes

**Solutions for specific bugs** encountered in the project.

### 📚 Other

**Miscellaneous knowledge** that doesn't fit other categories.

---

## 📖 Copilot Integration Command

To integrate knowledge files, use this command in Copilot Chat:

```
@workspace Integrate knowledge files from docs/articles/

Instructions:
1. Scan docs/articles/ (and subfolders like al/, agents/, tools/, python/, etc.) for new files not in INDEX.md
2. Analyze each file and determine category
3. Fill in template structure (_KNOWLEDGE_TEMPLATE.md)
4. Place articles in the correct subfolder:
   - Language-specific (AL, Python, C#, etc.) → language subfolder (e.g. al/)
   - Agent/multi-agent patterns → agents/
   - Tool setup guides (Serena, Ollama, etc.) → tools/
   - Universal patterns → root
5. Update INDEX.md with new entries (use relative paths for subfolder files)
6. Clean up any temporary/draft files
7. Show summary of integrated knowledge
```

### What Copilot Will Do

- **Scan**: Find new knowledge files not yet in INDEX.md
- **Analyze**: Understand the content and categorize it
- **Structure**: Convert notes to proper template format
- **Update**: Add entries to INDEX.md with proper categories
- **Clean**: Remove temporary files after integration
- **Report**: Show what was added

### Tips for Better Results

- ✅ Include problem statement in your notes
- ✅ Add code examples if relevant
- ✅ Mention when to use (and when NOT to use)
- ✅ Use clear headings in your draft
- ❌ Don't worry about perfect formatting
- ❌ Don't stress about template compliance

---

## 📁 File Organization

Knowledge articles are organized into **two levels**:

### Root level — universal patterns (all tech stacks)

```
docs/articles/
├── _KNOWLEDGE_TEMPLATE.md         # Template for reference
├── INDEX.md                       # Central catalog (all articles)
├── README.md                      # This file
├── GIT_*.md                       # Git workflow patterns
├── SESSION_LOG_*.md               # Session management patterns
├── TEST_*.md                      # Testing best practices
├── VALIDATION_*.md                # Validation patterns
└── *.md                           # Other universal articles
```

### Tech-stack subfolders — language-specific patterns

```
docs/articles/
├── al/                            # Business Central AL Language
│   ├── AL_CODEUNIT_*.md
│   ├── AL_ERROR_*.md
│   └── AL_*.md
├── python/                        # Python-specific (future)
│   └── PYTHON_*.md
├── csharp/                        # C#-specific (future)
│   └── CSHARP_*.md
└── typescript/                    # TypeScript-specific (future)
    └── TS_*.md
```

### Agent-architecture subfolder — multi-agent coordination patterns

```
docs/articles/
└── agents/                        # GitHub Copilot multi-agent patterns
    ├── AGENT_*.md                 # Agent architecture articles
    ├── COORDINATOR_*.md           # Coordinator patterns
    ├── COPILOT_*.md               # Copilot integration guides
    ├── DELEGATION_*.md            # Delegation patterns
    ├── MULTI_AGENT_*.md           # Multi-agent invocation
    ├── PARALLEL_TASK_*.md         # Parallel delegation
    └── EXAMPLE_*.md               # Example conversations
```

### Tool subfolders — specific dev tool guides

```
docs/articles/
└── tools/                         # Specific development tools
    ├── SERENA_*.md                # Serena MCP server guides
    └── OLLAMA_*.md                # Ollama local LLM guides
```

**Rule**: Place articles that only apply to a specific language in its subfolder.
Place agent-architecture patterns in `agents/`.
Place setup/usage guides for a specific tool (Serena, Ollama, etc.) in `tools/`.
Articles that apply broadly (testing philosophy, git basics, architecture principles) stay at root.

**Benefit**: During project initialization, entire subfolders can be deleted in one command:
- Non-AL project: `rm -rf docs/articles/al/`
- Not using Serena/Ollama: `rm -rf docs/articles/tools/`
- Not using multi-agent Copilot patterns: `rm -rf docs/articles/agents/`

**Note**: You can create files with any name initially. Copilot will rename and place them
in the correct subfolder when integrating.

---

**Note**: The `INDEX.md` catalog covers all articles regardless of subfolder. Links use
relative paths such as `[AL_ERROR_COLLECTION_PATTERN.md](al/AL_ERROR_COLLECTION_PATTERN.md)`.

---

## 📝 Example Workflow

**Step 1**: Create quick note (any filename)
```bash
# Create: docs/articles/my-workflow-pattern.md

# Multi-Phase Workflow Pattern

Problem: Need extensible workflow with custom validation, processing, finalization

Solution: Use interface composition - one class implements IValidator, IProcessor, IFinalizer

Code:
[quick example]

Works great for partner customization!
```

**Step 2**: Run Copilot command
```
@workspace Integrate knowledge files from docs/articles/
```

**Step 3**: Copilot outputs:
```
✅ Integrated 1 knowledge article:

1. PATTERN_INTERFACE_COMPOSITION_MULTI_PHASE_WORKFLOWS.md
   - Category: Pattern
   - Title: Interface Composition for Multi-Phase Workflows
   - Added to INDEX.md under Patterns section
   - Original file: my-workflow-pattern.md (archived)

Ready to commit!
```

---

## 🔗 Integration with Copilot Instructions

GitHub Copilot references this knowledge base in `.github/copilot-instructions.md`:

- Checks INDEX.md when solving problems
- Suggests relevant articles automatically
- Applies patterns from knowledge base
- Learns from documented solutions

---

**Version**: 2.0 (Simplified)  
**Last Updated**: 2026-02-05
