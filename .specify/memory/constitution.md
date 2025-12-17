<!--
Sync Impact Report:
Version change: N/A -> 1.0.0
Added sections: All principles and sections for AI-Spec Driven Book with RAG Chatbot project
Removed sections: Template placeholders
Templates requiring updates: ✅ Updated
Follow-up TODOs: None
-->
# AI-Spec–Driven Book with Embedded RAG Chatbot Constitution

## Core Principles

### Spec-First, AI-Driven Development
All features and content must begin with a well-defined specification before implementation. Leverage AI tools (Claude Code, Spec-Kit Plus) as primary development instruments to generate content, code, and documentation from explicit specifications. Every change must be traceable back to a specification requirement.

### Accuracy and Faithfulness to Book Content
All generated content must be factually accurate and faithful to the source material. No hallucinations or fabricated information beyond what exists in the book content. All claims must be verifiable against the original source material.

### Clarity for Technical Audience
All content, code, and documentation must be clear, precise, and accessible to a technical audience. Complex concepts should be explained with appropriate examples, diagrams, and progressive disclosure of detail.

### Reproducibility and Clean Architecture
All development processes must be reproducible by others. Maintain clean, modular architecture with clear separation of concerns between content layer, backend services, and data storage. Ensure deployment processes are automated and repeatable.

### Context-Restricted AI Responses
RAG chatbot responses must be grounded solely in retrieved context from the book content. AI responses must not generate content beyond the provided context. Implement strict retrieval-augmented generation boundaries to ensure factual accuracy.

### Modularity and Separation of Concerns
Maintain clear separation between content management (Docusaurus), backend services (FastAPI), and data storage (Neon Postgres, Qdrant Cloud). Each component should be independently deployable and testable with well-defined interfaces.

## Technical Constraints
All technology choices must align with the specified stack: Docusaurus for documentation, GitHub Pages for hosting, OpenAI Agents/ChatKit for AI functionality, FastAPI for backend, Neon Postgres for relational data, and Qdrant Cloud for vector storage. Any deviations must be justified and approved.

## Development Workflow
Specifications drive all development activities. Each feature must have a corresponding spec document before implementation begins. Code reviews must verify compliance with constitutional principles. All changes must be tested and validated against specification requirements.

## Governance
This constitution governs all development activities for the AI-Spec–Driven Book with Embedded RAG Chatbot project. All team members must comply with these principles. Amendments require formal documentation and approval process with clear justification for changes. All pull requests must verify constitutional compliance.

**Version**: 1.0.0 | **Ratified**: 2025-12-17 | **Last Amended**: 2025-12-17
