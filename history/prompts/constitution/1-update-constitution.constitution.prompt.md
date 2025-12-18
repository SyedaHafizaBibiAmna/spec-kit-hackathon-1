---
id: 1
title: Update Constitution
stage: constitution
date: 2025-12-17
surface: agent
model: opus-4.5
feature: none
branch: main
user: Claude Code
command: /sp.constitution
labels: [constitution, spec-first, ai-development]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
 - .specify/templates/plan-template.md
 - .specify/templates/spec-template.md
 - .specify/templates/tasks-template.md
tests:
 - none
---

## Prompt

```text
/sp.constitution

Project: AI-Spec–Driven Book with Embedded RAG Chatbot

Objective:
Author and deploy a technical book using Claude Code and Spec-Kit Plus, published via Docusaurus on GitHub Pages, with an embedded RAG chatbot that answers questions about the book content.

Core Principles:
- Spec-first, AI-driven development
- Accuracy and faithfulness to book content
- Clarity for a technical audience
- Reproducibility and clean architecture
- Context-restricted AI responses

Deliverables:
1. AI-written book using Claude Code + Spec-Kit Plus
   - Docusaurus-based
   - Deployed on GitHub Pages

2. Embedded RAG chatbot
   - Answers book-wide questions
   - Answers questions based only on user-selected text
   - Built with OpenAI Agents/ChatKit, FastAPI, Neon Postgres, Qdrant Cloud

Key Standards:
- All content generated from explicit specs
- No hallucinations beyond book content
- RAG answers must be grounded in retrieved context
- Clear separation of content, backend, and data layers

Technical Constraint
```

## Response snapshot

Updated the project constitution with specific principles for the AI-Spec–Driven Book with Embedded RAG Chatbot project. The new constitution includes:

1. Core Principles:
   - Spec-First, AI-Driven Development
   - Accuracy and Faithfulness to Book Content
   - Clarity for Technical Audience
   - Reproducibility and Clean Architecture
   - Context-Restricted AI Responses
   - Modularity and Separation of Concerns

2. Technical Constraints section aligned with the specified tech stack
3. Development Workflow section emphasizing spec-driven approach
4. Governance section with compliance requirements

Also updated template files to align with the new constitutional principles:
- Updated plan template with constitution compliance verification checklist
- Updated spec template with functional requirements aligned to constitutional principles
- Updated tasks template with constitutional compliance tasks throughout the development phases

## Outcome

- ✅ Impact: Created foundational project constitution with 6 core principles and aligned templates
- 🧪 Tests: none
- 📁 Files: 4 files updated (.specify/memory/constitution.md, .specify/templates/plan-template.md, .specify/templates/spec-template.md, .specify/templates/tasks-template.md)
- 🔁 Next prompts: Feature specification and planning
- 🧠 Reflection: Constitution now properly guides the AI-Spec driven book project with RAG chatbot

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): not applicable
- Prompt variant (if applicable): not applicable
- Next experiment (smallest change to try): Create feature specifications based on the new constitution