# Coding agent log

Tool: OpenAI Codex. The user supplied the complete project brief as pasted text and a Word attachment. The following records the agent's implementation steps derived from that brief, in order; these are summaries, not separate verbatim user messages.

1. **Review the supplied project brief and Word file.** Goal: identify required roles, rules and deliverables. Codex read both inputs and mapped requirements.
2. **Implement Campus Events with Django and a service layer.** Goal: separate HTTP, persistence and business rules. Codex created models, transactional services, authorization, forms and pages. Reviewed locking and ownership in the service code.
3. **Add automated coverage for R1–R7, permissions and concurrent registration.** Goal: verify behavior and prevent regressions. Codex added Django tests and a PostgreSQL GitHub Actions workflow. Execute the test command documented in README to verify.
4. **Prepare sample data and deployment instructions.** Goal: make the application reviewable. Codex added an idempotent demo seed command and a Render blueprint.
5. **Verify the implementation and record a local walkthrough.** The first dependency installation failed due to network timeouts. After installing Django 5.2, the agent ran the test suite and migration check successfully, and recorded the local application. The PostgreSQL CI workflow still needs a GitHub run.
