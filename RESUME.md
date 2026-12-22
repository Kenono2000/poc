# KEN WONG
**Principal / Staff AI Platform & AI Security Engineer | Agentic Control Planes & Zero-Trust RAG**

Greater Chicago Area, IL | 630-770-6464 | [KENONO2000@gmail.com](mailto:KENONO2000@gmail.com)

*AI Data & Control Planes (MCP / LangGraph / CrewAI) | Zero-Trust IAM & In-DB RBAC | Policy-as-Code & Runtime Guardrails (Python, C#/.NET, TypeScript)*

## EXECUTIVE SUMMARY
Hands-on Principal Systems & AI Platform Architect with 20+ years of experience building high-throughput distributed backends, Zero-Trust IAM perimeters, and governed AI data and control planes. Proven track record shipping production multi-tenant platforms and open-source reference architectures across Python (FastAPI, asyncpg, Pydantic v2), C# / .NET, and Node.js / TypeScript, uniting fail-closed in-database RBAC (pgvector halfvec + hybrid RRF), hardened FastMCP gateways (OAuth 2.0 PKCE, RFC 9728/8707), and policy-as-code CI/runtime guardrails (quality-gate). Translates regulatory and security frameworks (SOC-2 Type II, HIPAA, NIST AI RMF, ISO/IEC 42001, EU AI Act, OWASP LLM Top 10) into deterministic invariants, signed provenance, and auditable agentic systems.

## CORE TECHNICAL COMPETENCIES
- **AI Security, Governance & Policy-as-Code:** Fail-Closed In-Database RBAC (`allowed_roles ?|` GIN pre-filtering), Multi-Tenant RLS, Runtime Policy Enforcement Points (`RuntimeToolPEP`: SSRF/egress relay blocking, workspace path jails, CBAC tool scoping), AST & Supply-Chain CVE Scanning (SARIF 2.1.0, `--prove` attestations), HMAC-SHA256 Single-Use HITL Approvals, Hash-Chained Audit Telemetry, NIST AI RMF, ISO/IEC 42001, EU AI Act, OWASP LLM Top 10 / ASI01-ASI10, SOC-2 Type II, HIPAA.
- **Agentic Runtimes, Gateways & Evaluation:** Model Context Protocol (MCP 2025-03-26 Streamable HTTP, RFC 9728/8707), FastMCP, LangGraph (`PostgresCheckpointSaver`), CrewAI, Per-Request/Per-Issue Token Circuit Breakers, Sliding-Window Rate Limiters, Deterministic RAG Triad Evaluation, Replay Eval Suites, OpenTelemetry (OTLP gRPC / Jaeger / Azure App Insights).
- **Vector Retrieval & Distributed Data Planes:** PostgreSQL 18 / pgvector (`halfvec(1536)` quantization, iterative HNSW scans, Hybrid CTE RRF, contextual chunking), Multi-Cloud Vector Adapters (Azure AI Search, Vertex AI ScaNN, Databricks Mosaic AI), SQL Server, MongoDB, Cloud Firestore, RabbitMQ Event Sourcing, Kubernetes, AWS (RDS/S3), GCP, Azure.
- **Polyglot Production Engineering:** Python (FastAPI, asyncpg, Pydantic v2 `extra="forbid"`, `pytest`), C# / .NET (.NET Core through .NET 8/10, ASP.NET Web API), Node.js / TypeScript (Express, Eventarc, React, Next.js), OAuth 2.0 PKCE, JWKS RS256, Auth0, Okta.

## POLYGLOT PRODUCTION ENGINEERING — STACK RATIONALE

Each item below is what the **Polyglot Production Engineering** line refers to, and why it ships in production rather than as a sandbox stack.

### Python — FastAPI, asyncpg, Pydantic v2 `extra="forbid"`, pytest
- **FastAPI:** Async Python web framework on Starlette/Pydantic with automatic OpenAPI docs and dependency injection. Used for API gateways, agentic RAG backends, and hardened MCP gateways.
- **asyncpg:** Native PostgreSQL async driver over the binary wire protocol; keeps DB I/O off the event loop in high-concurrency services.
- **Pydantic v2 `extra="forbid"`:** Runtime schema validation that rejects undeclared fields (fail-closed contract). Blocks mass-assignment and unexpected-payload bugs at the API boundary.
- **pytest:** Unit, integration, and contract test runner (e.g., 400+ tests and 30-case replay suites in `quality-gate`).

### C# / .NET — .NET Core through .NET 8/10, ASP.NET Web API
- **.NET Core / .NET 8–10:** Cross-platform, high-performance runtime with LTS releases, ahead-of-time compilation, and minimal APIs for production stability.
- **ASP.NET Web API:** Mature REST/JSON framework with middleware, authorization, and OpenAPI generation. Powers enterprise microservices such as encrypted healthcare backends and investment-portal services.

### Node.js / TypeScript — Express, Eventarc, React, Next.js
- **Express:** Minimal Node.js web framework for REST APIs and middleware chains (matchmaking engines, Auth0 Action pipelines).
- **Eventarc:** GCP event routing connecting producers (Firestore, Cloud Storage, Pub/Sub) to consumers (Cloud Run, GKE) for decoupled, serverless data sync.
- **React / Next.js:** TypeScript front-end stack; React for component UIs, Next.js for SSR/SSG, API routes, and shared end-to-end type safety with backend SDKs.

### Identity & Auth — OAuth 2.0 PKCE, JWKS RS256, Auth0, Okta
- **OAuth 2.0 PKCE:** Proof Key for Code Exchange secures public clients (SPAs, mobile) without client secrets; required for browser/native auth flows.
- **JWKS RS256:** JSON Web Key Set exposing RSA public keys; RS256 asymmetric signing lets services verify JWTs offline by fetching `/.well-known/jwks.json` — stateless validation, zero shared secrets.
- **Auth0 / Okta:** Enterprise IdPs for SSO, MFA, user lifecycle, and SCIM provisioning. Auth0 Actions extend login pipelines with custom Node.js logic; Okta covers workforce identity and federation.

Production principle: every tool above targets a specific failure domain (async I/O, strong typing, event-driven scale, or standards-based identity) and is backed by tests, observability, and fail-closed validation.

## PROFESSIONAL EXPERIENCE
### INSPIRA FINANCIAL | Senior Solutions Architect (Identity & Platform) | Oak Brook, IL | 04/2022 - 08/2026
- **Enterprise IAM & Polyglot Production Systems (.NET, Node.js, React):** Architected high-concurrency C# / .NET Core microservices for the Investment Portal, dynamic JWT claim pipelines via Node.js Auth0 Actions, and React/TypeScript onboarding workflows serving 10+ enterprise tenants.
- **Zero-Trust Data Plane & Event Integrity:** Combined PostgreSQL Row-Level Security (RLS), MongoDB distributed locking, and RabbitMQ event sourcing to eliminate transaction race conditions across high-volume financial workflows.
- **Internal AI Knowledge & SDLC Governance:** Standardized internal RAG and agentic engineering patterns using FastAPI, PostgreSQL/pgvector in-database RBAC (`?|`), LangGraph stateful workflows, and OpenTelemetry tracing under strict AST and security invariants.
- **Executive Architecture & Compliance Leadership:** Served as architectural liaison across engineering, legal, and SOC-2 Type II auditors; authored Architecture Decision Records (ADRs) for Zero-Trust IAM, build-vs-buy evaluations, and enterprise AI coding governance.

### ABYSSIUM STUDIO | Principal AI & Security Architect (Open-Source R&D) | Remote | 01/2025 - Present
- **Zero-Trust Enterprise RAG & Multi-Cloud Control Plane (`enterprise-rag-pgvector-rbac`):** Architected an asynchronous FastAPI + PostgreSQL 18 / pgvector RAG platform enforcing fail-closed SQL `allowed_roles ?|` GIN pre-filtering and multi-tenant RLS before vector ranking. Reduced vector RAM by ~50-75% via `halfvec(1536)` quantization, eliminated narrow-role recall starvation with iterative HNSW scans, and added contextual chunk headers with RAG Triad grounding evaluation across quad-mode adapters (pgvector, Azure, GCP, Databricks).
- **Policy-as-Code & Runtime AI Guardrails (`quality-gate`):** Built a centralized pre-commit/CI (SARIF 2.1.0, diff-hunk scoping, `--prove` attestations) and runtime `RuntimeToolPEP` toolkit blocking Python AST and JS static-analysis sinks, vulnerable dependencies, SSRF/egress relays, and path-jail escapes. Implemented CBAC phase tool scoping, HMAC-SHA256 single-use HITL `ApprovalTokens`, and SHA-256 hash-chained `AuditLogger` evidence mapped to NIST AI RMF, ISO/IEC 42001, EU AI Act, and EU CRA.
- **Hardened FastMCP Gateway & Stateless Identity:** Deployed a Streamable HTTP FastMCP gateway (MCP 2025-03-26, RFC 9728/8707) with stateless OAuth 2.0 PKCE + JWKS RS256 (zero Redis), strict Pydantic v2 (`extra="forbid"`) contracts, 60 req/min rate limits, and 8K/50K token circuit breakers.
- **Governed SDLC & Incident Investigator Agents:** Built a tri-paradigm SDLC workflow (LangGraph `PostgresCheckpointSaver`, CrewAI, Hermes) and a read-only MCP Incident Investigator (`ReasonActLoop`, 12-step cap, parallel analysts, oncall-lead approval gate) verified by 400 passing pytest tests, a 30-case replay suite (1.000 pass rate), deterministic RAG Triad gating, and an 86/100 (Level 4) AMM score.

### DT HEART & SOUL (DTHS) | Lead Cloud & Full-Stack Architect (Concurrent Advisory) | Remote | 01/2025 - 01/2026
- **Node.js / TypeScript Architecture:** Shipped a high-throughput matchmaking engine in Node.js/TypeScript, authoring a shared client SDK across 3 web and mobile applications.
- **Real-Time Data Sync & Storage:** Engineered a dual-database sync engine streaming Firestore mutations into Kubernetes-hosted MongoDB clusters, paired with GCP Cloud Storage for media lifecycle management.
- **Product Leadership:** Partnered with non-technical founders and product leads to map user safety and matching objectives to scalable GCP/Kubernetes infrastructure.

### IDMWORKS | Senior IAM & .NET Core Engineer | Chicago, IL | 10/2020 - 02/2022
- **Enterprise Identity & Cloud Backends:** Led Okta SSO/lifecycle provisioning with Salesforce alongside HR stakeholders; built encrypted C# / ASP.NET Core microservices backed by AWS RDS PostgreSQL and AWS S3.

### MAESTRO HEALTH | Senior .NET Core & Python Software Engineer | Chicago Area | 03/2019 - 10/2020
- **Python & .NET Healthcare Systems:** Architected HIPAA-compliant Python (Django) billing engines and C# / .NET Core GraphQL APIs on AWS, collaborating directly with clinical operations and healthcare compliance teams to isolate Protected Health Information (PHI) across relational and document stores.

## EARLY CAREER SUMMARY (1997 - 2019)
- **United Airlines (Senior .NET Consultant, 2018-2019):** Refactored core C# / .NET seat-map booking logic across cross-functional release teams.
- **3D Results (Full Stack Developer, 2016-2018):** Built Node.js REST APIs, Python analytics pipelines, and SAML 2.0 SSO on AWS (EC2, RDS, S3).
- **Vision Integrated Graphics / SPR / Yield Technologies (.NET Architect & Senior Consultant, 2011-2015):** Led ASP.NET MVC migrations, high-concurrency async/await IIS tuning, OAuth 2.0 REST APIs, Java Solr integration, and MSMQ pipelines.
- **CDW (Lead E-Commerce Developer, 2005-2011):** Directed an offshore team of 10 developers and engineered .NET web services connecting e-commerce backends to legacy IBM iSeries mainframes.
- **Fidelity | DealerSource | Moveline | Warrior Insurance (Application Specialist, 1997-2005):** Architected Fidelity initial ASP.NET/SQL Server Title Image Retrieval system.

## OPEN-SOURCE REPOSITORIES & HOSTED ARTIFACTS
- **Zero-Trust RAG & SDLC Reference:** GitHub: [Kenono2000/enterprise-rag-pgvector-rbac](https://github.com/Kenono2000/enterprise-rag-pgvector-rbac)
- **AI Guardrails & Policy-as-Code Toolkit:** GitHub: [Kenono2000/quality-gate](https://github.com/Kenono2000/quality-gate)
- **Live Hosted Artifacts:** [Portfolio](https://abyssium-studio.onrender.com/), [Hosted MCP Gateway](http://enterprise-rag-mcp.fastmcp.app/mcp), [Interactive RBAC UI](https://enterprise-rag-pgvector-rbac.streamlit.app/), and [OpenAPI Docs](http://enterprise-rag-api-ksez.onrender.com/docs)

## EDUCATION & CERTIFICATIONS
- **B.S., Information and Decision Science (IT):** University of Illinois Chicago
- **Microsoft Certified: Azure AI Fundamentals:** Credential Verified
- **Okta Certified Developer: Workforce Identity:** Credly Verified
- **Certified SAFe 5 Agile Software Engineer:** Scaled Agile
