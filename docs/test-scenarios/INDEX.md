# Test Scenarios Index

**Last Updated**: May 16, 2026  
**Purpose**: Centralized reference for all test documentation

---

## 📋 Active Test Scenarios

### Core Features

| Scenario | Feature | Status | Notes |
|----------|---------|--------|-------|
| [TEST_SCENARIO_REPOSITORY_INITIALIZATION.md](TEST_SCENARIO_REPOSITORY_INITIALIZATION.md) | Repository Initialization | Ready | Core initialization workflow |
| [TEST_SCENARIO_AL_INITIALIZATION.md](TEST_SCENARIO_AL_INITIALIZATION.md) | AL Language Initialization | Ready | AL-specific initialization |
| [TEST_SCENARIO_AL_TEMPLATE_UPDATE.md](TEST_SCENARIO_AL_TEMPLATE_UPDATE.md) | AL Template Updates | Ready | BC version updates |
| [TEST_SCENARIO_KNOWLEDGE_INTEGRATION.md](TEST_SCENARIO_KNOWLEDGE_INTEGRATION.md) | Knowledge Integration | Ready | KB article integration workflow |

### Workflow Tests

| Scenario | Feature | Status | Notes |
|----------|---------|--------|-------|
| [TEST_SCENARIO_WORKFLOW_PERMISSIONS_FIX.md](TEST_SCENARIO_WORKFLOW_PERMISSIONS_FIX.md) | Workflow Permissions | Ready | `workflows: write` permission pattern |
| [TEST_SCENARIO_ADD_AL_APP_WITH_INIT.md](TEST_SCENARIO_ADD_AL_APP_WITH_INIT.md) | Add AL App (with init) | Ready | Full workflow test |
| [TEST_SCENARIO_ADD_AL_APP_SKIP_INIT.md](TEST_SCENARIO_ADD_AL_APP_SKIP_INIT.md) | Add AL App (skip init) | Ready | Skip initialization variant |
| [TEST_SCENARIO_ADD_AL_APP_INITIALIZATION_CHECK.md](TEST_SCENARIO_ADD_AL_APP_INITIALIZATION_CHECK.md) | Add AL App (init check) | Ready | Initialization validation |
| [TEST_SCENARIO_ADD_AL_APP_TEMPLATE_DETECTION.md](TEST_SCENARIO_ADD_AL_APP_TEMPLATE_DETECTION.md) | Add AL App (template detect) | Ready | Template detection logic |
| [TEST_SCENARIO_INITIALIZE_ISSUE_AL_LANGUAGE.md](TEST_SCENARIO_INITIALIZE_ISSUE_AL_LANGUAGE.md) | Initialize Issue (AL) | Ready | AL language issue initialization |
| [TEST_SCENARIO_INITIALIZE_REPO_HEREDOC_FIX.md](TEST_SCENARIO_INITIALIZE_REPO_HEREDOC_FIX.md) | Initialize Repo (heredoc) | Ready | Heredoc handling fix |
| [TEST_SCENARIO_COPILOT_AL_GUIDE_DISCOVERY.md](TEST_SCENARIO_COPILOT_AL_GUIDE_DISCOVERY.md) | Copilot AL Guide Discovery | Ready | Guide file discovery |
| [TEST_SCENARIO_SCAN_COPILOT_INTEGRATION_GUIDE.md](TEST_SCENARIO_SCAN_COPILOT_INTEGRATION_GUIDE.md) | Scan Copilot Integration | Ready | Integration guide scanning |

### Templates & Guides

| File | Purpose |
|------|---------|
| [TEST_SCENARIO_TEMPLATE.md](TEST_SCENARIO_TEMPLATE.md) | Template for new test scenarios |
| [USER_MANUAL_TEMPLATE.md](USER_MANUAL_TEMPLATE.md) | Template for user manuals |
| [USER_MANUAL_PLAN_B_INITIALIZATION.md](USER_MANUAL_PLAN_B_INITIALIZATION.md) | Plan B initialization manual |
| [VERIFICATION_CHECKLIST.md](VERIFICATION_CHECKLIST.md) | General verification checklist |
| [README.md](README.md) | Directory documentation |

---

## 📦 Archived (Historical Bug Fixes)

Moved to `../archive/test-scenarios/` — these document one-time fixes and are preserved for reference:

- `TEST_SCENARIO_ADD_AL_APP_FIX.md` — ID range fix
- `TEST_SCENARIO_ADD_AL_APP_MERGE_CONFLICT_FIX.md` — Force-push merge fix
- `TEST_SCENARIO_ADD_AL_APP_PUSH_FIX.md` — Push remote handling
- `TEST_SCENARIO_ADD_AL_APP_TEMPLATE_DETECTION_FIX.md` — Detection fix
- `TEST_SCENARIO_PETER_EVANS_REMOVAL.md` — Migration from peter-evans action
- `SUMMARY_TEST_ENHANCEMENTS.md` — Enhancement summary
- `TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md` — Library reference
- `TEST_BRANCH_NAME_SANITIZATION.md` — Branch name fix
- `USER_MANUAL_ADD_AL_APP_PR_FIX.md` — PR fix manual
- `USER_MANUAL_INIT_REPO_FIX.md` — Init fix manual

---

## 🎯 How to Use This Index

### Finding a Test for a Feature
1. Look for your feature in the table above
2. Click the scenario name to open the test document
3. Follow the test steps

### Running Tests
Each test scenario includes:
- ✅ **Setup**: What to do before testing
- ✅ **Test Steps**: Numbered steps to follow
- ✅ **Success Criteria**: What should happen
- ✅ **Log Analysis**: Where to check results
- ✅ **Commands**: How to run automated tests if available

### Reporting Test Results
When you complete a test:
1. Note if it Passed ✅ or Failed ❌
2. Record any issues found
3. Update the status in this index
4. Attach logs if there were errors

---

## 🔗 Related Documentation

- **Implementation Summaries**: See `docs/archive/` directory
- **Feature Specifications**: See `docs/pending-updates/INDEX.md`
- **Project Status**: See project log (SESSION_LOG.md or equivalent)

---

## 📝 Adding New Test Scenarios

When creating a new test:
1. Create file using naming convention: `TEST_SCENARIO_[FEATURE_NAME].md`
2. Use template from `TEST_SCENARIO_TEMPLATE.md` (in this directory)
3. Add entry to this index
4. Link to related implementation/specification documents

---

**Location**: docs/test-scenarios/  
**Maintained By**: Development Team  
**Last Review**: January 23, 2026
