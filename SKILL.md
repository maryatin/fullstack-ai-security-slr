---
name: fullstack-ai-security-audit
description: Audits and hardens AI-enabled full-stack web applications (Next.js/React, FastAPI/Python, PostgreSQL/pgvector, and GitHub Actions) against OWASP LLM Top 10 (LLM01-LLM08) using a 4-layer defense-in-depth architecture.
version: 1.0.0
author: Maryatin
repository: https://github.com
---

# Full-Stack AI Security & DevSecOps Audit Skill

Use this skill whenever the user asks to **audit, secure, harden, or review** an AI-, LLM-, RAG-, or MCP-enabled web application across frontend, backend API, vector database, or CI/CD layers.

## 4-Layer Audit & Remediation Protocol

### Layer 1: Frontend & Client UI (`Next.js` / `React` / `TypeScript`)
* **Threats:** OWASP LLM05 (Improper Output Handling / XSS) & LLM06 (Excessive Agency).
* **Remediation:** Wrap all streamed LLM HTML/Markdown outputs in `DOMPurify.sanitize()` with strict tag allowlists (`p`, `b`, `i`, `em`, `strong`, `code`, `pre`, `ul`, `ol`, `li`, `br`) and require explicit Human-in-the-Loop (HITL) approval before executing high-risk tool actions.

### Layer 2: Backend, API & Agent Proxy (`FastAPI` / `Python` / `MCP`)
* **Threats:** OWASP LLM01 (Direct & Indirect Prompt Injection), LLM02 (Sensitive Information Disclosure), & CWE-441 (Confused Deputy).
* **Remediation:** Enforce pre-inference guardrail middleware rejecting prompt-injection signatures (`403 Forbidden`), redacting PII/secrets (`[REDACTED_EMAIL]`, `[REDACTED_API_KEY]`), and scoping tool permissions.

### Layer 3: Data & Vector RAG Layer (`PostgreSQL` / `pgvector`)
* **Threats:** Cross-Tenant Vector Leakage (`LLM02`), Vector & Embedding Weaknesses (`LLM08`), & Data Poisoning.
* **Remediation:** Enforce database-level Row-Level Security (`FORCE ROW LEVEL SECURITY`) bound to `app.current_tenant_id` and filter untrusted external chunks by default.

### Layer 4: CI/CD & DevSecOps Pipeline (`GitHub Actions`)
* **Threats:** Guardrail Regression & Vulnerable AI-Generated Code (`LLM03`).
* **Remediation:** Run automated SAST (`bandit`) and adversarial prompt-injection/PII regression tests on every pull request.
