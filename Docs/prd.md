# Ghost-Coder — Product Requirements Document (PRD)

**Version:** 1.0.0  
**Status:** Draft  
**Author:** Ghost-Coder Team  
**Last Updated:** 2026-05-06  
**Classification:** Internal — Developer Tooling

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Goals & Non-Goals](#3-goals--non-goals)
4. [User Personas](#4-user-personas)
5. [User Stories](#5-user-stories)
6. [Functional Requirements](#6-functional-requirements)
7. [Non-Functional Requirements](#7-non-functional-requirements)
8. [Privacy & Security Requirements](#8-privacy--security-requirements)
9. [Release Milestones](#9-release-milestones)
10. [Success Metrics](#10-success-metrics)
11. [Risks & Mitigations](#11-risks--mitigations)
12. [Out of Scope](#12-out-of-scope)

---

## 1. Executive Summary

**Ghost-Coder** is a fully local, multimodal semantic retrieval system built for developers on macOS. It silently observes your development sessions — terminal commands, error outputs, screenshots, and audio notes — and converts them into a searchable, AI-powered knowledge base that lives entirely on your machine.

Unlike cloud-based tools (Copilot, Replit AI, Cursor), Ghost-Coder **never sends data outside your device**. It runs on Apple Silicon via Ollama, ChromaDB, and local Whisper transcription. Think of it as a photographic memory for your terminal — one that you can query in plain English.

> **Core Tagline:** *"Your terminal remembers. Ghost-Coder understands."*

---

## 2. Problem Statement

### 2.1 The Developer Memory Problem

Developers constantly re-solve problems they've already solved. Consider these scenarios:

- **"I fixed that Docker networking error last Tuesday — what was the command?"**
- **"There was a screenshot of that config that worked — where did I save it?"**
- **"I recorded a voice note explaining this workaround — I can't find it."**

Current developer tooling does not address this. Terminal history (`~/.zsh_history`) is a flat text file with no semantic understanding. Screenshots go to a Downloads folder. Audio notes are forgotten. There is no unified, queryable memory layer for a developer's working session.

### 2.2 The Cloud Privacy Barrier

Most AI-powered developer tools require sending code, errors, and context to cloud servers (OpenAI, Anthropic, GitHub). For developers working on:
- Proprietary codebases
- Security-sensitive infrastructure
- NDA-bound client projects

…this is unacceptable. A fully local alternative is needed.

### 2.3 The Fragmentation Problem

Developer context is fragmented across:

| Source | Tool | Searchable? | Semantic? |
|---|---|---|---|
| Terminal commands | `.zsh_history` | Partial | ❌ |
| Error outputs | Screen / logs | ❌ | ❌ |
| Visual context | Screenshots folder | ❌ | ❌ |
| Verbal thoughts | Voice memos | ❌ | ❌ |
| Documentation | Browser bookmarks | ❌ | ❌ |

Ghost-Coder unifies all of these into a single, semantically searchable memory store.

---

## 3. Goals & Non-Goals

### 3.1 Goals

| # | Goal | Priority |
|---|---|---|
| G1 | Capture terminal session data (commands, outputs, errors) automatically | P0 |
| G2 | Support screenshot capture triggered by error detection | P0 |
| G3 | Support audio note recording and transcription (local Whisper) | P0 |
| G4 | Generate semantic embeddings and store in local ChromaDB | P0 |
| G5 | Provide natural language search across all memory fragments | P0 |
| G6 | Surface a Spotlight-style search UI in Next.js | P1 |
| G7 | Show timeline of commands + screenshots side-by-side | P1 |
| G8 | Provide AI-powered "Fix-It" suggestions using past successful commands | P1 |
| G9 | All processing must remain 100% on-device | P0 |
| G10 | Optimize for Apple Silicon (M1/M2/M3/M4) | P1 |

### 3.2 Non-Goals

- Ghost-Coder will **not** proactively fix errors without user request
- Ghost-Coder will **not** support Windows or Linux in v1.0
- Ghost-Coder will **not** integrate with cloud AI providers (OpenAI API, Anthropic API)
- Ghost-Coder will **not** index files outside the watched scope by default
- Ghost-Coder will **not** provide real-time pair programming features in v1.0

---

## 4. User Personas

### Persona 1 — "The Privacy-First Senior Engineer"

> **Name:** Arjun, 34  
> **Role:** Senior Backend Engineer at a fintech startup  
> **OS:** macOS Ventura, M2 MacBook Pro  
> **Pain:** Works on PCI-DSS regulated systems. Cannot use cloud AI tools. Constantly re-investigates the same infra errors.  
> **Wants:** A local AI that knows his past debugging sessions without any data leaving his machine.

### Persona 2 — "The Context-Switching Freelancer"

> **Name:** Priya, 28  
> **Role:** Full-stack freelancer, 3 active clients  
> **OS:** macOS Sonoma, M3 MacBook Air  
> **Pain:** Switches between 3 codebases daily. Forgets solutions she found last week for Client A when working on Client B.  
> **Wants:** Project-scoped memory that she can query like a search engine.

### Persona 3 — "The Terminal-Heavy DevOps Engineer"

> **Name:** Marcus, 41  
> **Role:** DevOps Lead at a SaaS company  
> **OS:** macOS Sequoia, Mac Studio M2 Ultra  
> **Pain:** Writes complex bash/kubectl/terraform commands. Re-types from memory constantly. Wants instant recall.  
> **Wants:** Semantic command history that understands intent, not just text matching.

---

## 5. User Stories

### 5.1 Ingestion

| ID | Story | Priority |
|---|---|---|
| US-01 | As a developer, I want my Zsh commands to be logged automatically so I don't have to do anything manually. | P0 |
| US-02 | As a developer, I want a screenshot to be auto-captured when an error occurs so I can visually reference what happened. | P0 |
| US-03 | As a developer, I want to record a quick audio note from the terminal so I can narrate my thought process. | P1 |
| US-04 | As a developer, I want hyperlinks I've visited during a session to optionally be indexed. | P2 |

### 5.2 Search

| ID | Story | Priority |
|---|---|---|
| US-05 | As a developer, I want to type "that docker error from last Tuesday" and get relevant results. | P0 |
| US-06 | As a developer, I want search results to include the terminal command, a screenshot thumbnail, and any audio transcript. | P0 |
| US-07 | As a developer, I want to see a relevance explanation for each result so I understand why it matched. | P1 |
| US-08 | As a developer, I want to filter results by date, directory, or modality (text/image/audio). | P2 |

### 5.3 Fix-It

| ID | Story | Priority |
|---|---|---|
| US-09 | As a developer, I want a "Fix-It" button that sends an error to the local LLM and gets a suggested solution. | P1 |
| US-10 | As a developer, I want the Fix-It suggestion to reference past successful commands that are semantically related. | P1 |
| US-11 | As a developer, I want to copy the suggested fix directly to my clipboard. | P1 |

### 5.4 Privacy

| ID | Story | Priority |
|---|---|---|
| US-12 | As a developer, I want to verify that no network requests are being made to external servers. | P0 |
| US-13 | As a developer, I want to exclude specific directories or command patterns from being logged. | P1 |
| US-14 | As a developer, I want to delete all stored memories at any time. | P0 |

---

## 6. Functional Requirements

### 6.1 The Ingestor Module

**FR-ING-01:** A Zsh function shall be provided for `.zshrc` that logs every command with timestamp, exit code, working directory, and output (up to 500 lines).

**FR-ING-02:** The log watcher shall detect error patterns (exit codes ≠ 0, keywords: `error`, `failed`, `exception`, `segfault`, `ECONNREFUSED`) within 2 seconds.

**FR-ING-03:** Upon error detection, the system shall trigger `screencapture` (macOS native) to save a timestamped PNG to `~/.ghost_logs/screenshots/`.

**FR-ING-04:** A terminal command `ghost record` shall start a local audio recording (`.wav`) saved to `~/.ghost_logs/audio/` and stop on `ghost stop`.

**FR-ING-05:** The ingestor shall support a configurable exclusion list (e.g., commands containing `password`, `secret`, `token`, directories matching `~/.ssh/`).

### 6.2 The Embedding Pipeline

**FR-EMB-01:** The FastAPI backend shall accept log entries and convert them to vector embeddings using `sentence-transformers` (`all-MiniLM-L6-v2` as default).

**FR-EMB-02:** Screenshot images shall be processed by `moondream` via Ollama to extract a text description, which is then embedded alongside the image path.

**FR-EMB-03:** Audio `.wav` files shall be transcribed using `openai-whisper` (`tiny.en` model) locally, and the transcript shall be embedded.

**FR-EMB-04:** Each vector stored in ChromaDB shall carry metadata: `{ timestamp, directory, command, exit_code, modality, session_id, source_path }`.

**FR-EMB-05:** The pipeline shall batch-process log entries to avoid blocking and support a queue for real-time ingestion.

### 6.3 The Semantic Search API

**FR-SRCH-01:** A `POST /search` endpoint shall accept `{ query: string, top_k: int, filters: object }` and return ranked results.

**FR-SRCH-02:** Search shall use cosine similarity against ChromaDB embeddings and return top-k results (default: 3).

**FR-SRCH-03:** Each result shall include: `{ text_snippet, screenshot_path, audio_transcript, similarity_score, metadata, explanation }`.

**FR-SRCH-04:** Hybrid search shall combine vector similarity with BM25 keyword scoring, merged via Reciprocal Rank Fusion (RRF).

**FR-SRCH-05:** The API shall support filter params: `date_from`, `date_to`, `modality`, `exit_code`, `directory`.

### 6.4 The Fix-It Engine

**FR-FIX-01:** A `POST /fixit` endpoint shall accept an error log fragment and return an AI-generated solution.

**FR-FIX-02:** The Fix-It engine shall first retrieve semantically similar past successful commands (exit code = 0) from ChromaDB.

**FR-FIX-03:** These past commands shall be injected as few-shot examples into the Ollama (`deepseek-coder-v2`) prompt.

**FR-FIX-04:** The response shall include: `{ suggested_fix, explanation, referenced_memories, confidence_score }`.

### 6.5 The Next.js Dashboard

**FR-UI-01:** A Spotlight-style command bar shall open on `⌘ + Space` (configurable) and accept natural language queries.

**FR-UI-02:** Results shall render as cards showing: command text, timestamp, directory, similarity score, screenshot thumbnail, and audio transcript (if available).

**FR-UI-03:** A timeline view shall show commands chronologically with screenshots inline.

**FR-UI-04:** A "Fix-It" button on each error result card shall trigger the Fix-It engine and display the response in a modal.

**FR-UI-05:** A settings page shall expose: exclusion rules, ChromaDB stats, model selection, and a "Purge All Memories" action.

---

## 7. Non-Functional Requirements

### 7.1 Performance

| Requirement | Target |
|---|---|
| Search latency (p95) | < 500ms |
| Embedding ingestion lag | < 3 seconds after log write |
| Screenshot capture trigger | < 2 seconds after error detection |
| Audio transcription (30s clip) | < 10 seconds (Whisper tiny.en) |
| UI initial load | < 1 second |
| ChromaDB query (10k vectors) | < 200ms |

### 7.2 Scalability

- ChromaDB shall handle up to **500,000 vectors** on local storage without performance degradation.
- The system shall function with 8GB RAM minimum; optimized for 16GB+ Apple Silicon.
- Log ingestion shall handle bursts of up to 1,000 commands/minute.

### 7.3 Reliability

- The ingestor shall continue logging even if the FastAPI backend is down (write to queue file).
- ChromaDB data shall survive application restarts without data loss.
- Ollama model availability shall be checked at startup with a graceful fallback message.

### 7.4 Accessibility

- UI contrast ratio: minimum WCAG AA (4.5:1)
- All interactive elements keyboard-navigable
- Search results announce via ARIA live regions for screen readers

---

## 8. Privacy & Security Requirements

**PR-01:** Zero network egress — all AI inference, embedding, and storage occurs locally. This shall be verifiable via a built-in network monitor in the settings panel.

**PR-02:** All stored data (`~/.ghost_logs/`) shall be owned `700` by the current user. No world-readable files.

**PR-03:** The exclusion list shall support regex patterns to prevent logging of sensitive commands (e.g., any command containing environment variable assignment with `SECRET`, `TOKEN`, `PASSWORD`, `KEY`).

**PR-04:** Audio recordings shall be auto-deleted after transcription by default (configurable to retain).

**PR-05:** ChromaDB shall be stored at `~/.ghost_coder/chroma/` with no remote sync enabled.

**PR-06:** The system shall provide a one-command wipe: `ghost purge --all` which deletes logs, screenshots, audio, and the ChromaDB store.

---

## 9. Release Milestones

### Phase 1 — Foundation (Weeks 1–2)

- [ ] Zsh logging function in `.zshrc`
- [ ] Basic log watcher (Python)
- [ ] FastAPI skeleton with ChromaDB integration
- [ ] Text embedding pipeline (`sentence-transformers`)
- [ ] Basic `/search` endpoint

### Phase 2 — Multimodal (Weeks 3–4)

- [ ] Screenshot trigger on error detection
- [ ] `moondream` image-to-text integration via Ollama
- [ ] Whisper audio transcription pipeline
- [ ] Audio recording utility (`ghost record` / `ghost stop`)
- [ ] Multimodal vector storage with metadata

### Phase 3 — Intelligence (Weeks 5–6)

- [ ] Hybrid search (vector + BM25 + RRF)
- [ ] Fix-It engine with `deepseek-coder-v2`
- [ ] Few-shot prompting from past successful commands
- [ ] Confidence scoring and explainability

### Phase 4 — Dashboard (Weeks 7–8)

- [ ] Next.js dashboard scaffold
- [ ] Spotlight-style search UI
- [ ] Timeline view with screenshots
- [ ] Fix-It modal
- [ ] Settings panel with purge functionality

### Phase 5 — Polish & Ship (Weeks 9–10)

- [ ] Performance tuning (Apple Silicon optimizations)
- [ ] Exclusion list UI
- [ ] Network monitor panel
- [ ] Documentation and onboarding script
- [ ] `brew install ghost-coder` packaging (target)

---

## 10. Success Metrics

| Metric | Definition | Target |
|---|---|---|
| **Recall Rate** | % of queries where the correct memory is in top-3 results | ≥ 80% |
| **Search Latency** | p95 time from query submission to results rendered | < 500ms |
| **Ingestion Coverage** | % of terminal commands successfully indexed | ≥ 99% |
| **Fix-It Accuracy** | % of Fix-It suggestions rated "helpful" by user (thumbs up) | ≥ 70% |
| **Privacy Score** | Network requests to external IPs during normal operation | 0 |
| **Crash-Free Sessions** | % of sessions without application crash | ≥ 99.5% |

---

## 11. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Ollama model download fails (no internet) | Medium | High | Bundle model download script; check on startup |
| ChromaDB corruption on unclean shutdown | Low | High | WAL mode enabled; daily snapshot to `~/.ghost_backups/` |
| High RAM usage on M1 (8GB) | High | Medium | Use `tiny.en` Whisper; lazy-load models; swap to `all-MiniLM-L6-v2` (small) |
| Sensitive data accidentally logged | Medium | High | Default exclusion regex for common secret patterns |
| Moondream hallucination on screenshots | Medium | Low | Show raw image alongside AI description; user can flag |
| Zsh function breaks on non-standard configs | Low | Medium | Provide Oh-My-Zsh compatible and vanilla Zsh variants |

---

## 12. Out of Scope

The following are explicitly **not** included in Ghost-Coder v1.0:

- Linux / Windows support
- Cloud sync or backup
- Team / shared knowledge base features
- IDE plugin (VSCode extension)
- Git commit history indexing
- Browser history indexing (beyond explicit hyperlink mode)
- Real-time collaborative sessions
- Fine-tuning of local models
- Mobile companion app

---

*End of PRD — Ghost-Coder v1.0*