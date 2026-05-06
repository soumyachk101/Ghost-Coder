# Ghost-Coder — AI Instructions

**Version:** 1.0.0  
**Classification:** Internal AI Engineering  
**Last Updated:** 2026-05-06  
**Scope:** All AI agents, models, and prompting strategies within Ghost-Coder

---

## Table of Contents

1. [AI Architecture Overview](#1-ai-architecture-overview)
2. [Agent Roles & Responsibilities](#2-agent-roles--responsibilities)
3. [The Embedding Agent](#3-the-embedding-agent)
4. [The Vision Agent (moondream)](#4-the-vision-agent-moondream)
5. [The Transcription Agent (Whisper)](#5-the-transcription-agent-whisper)
6. [The Fix-It Agent (deepseek-coder-v2)](#6-the-fix-it-agent-deepseek-coder-v2)
7. [The Search & Ranking Agent](#7-the-search--ranking-agent)
8. [The Explainability Agent](#8-the-explainability-agent)
9. [Prompt Engineering Guidelines](#9-prompt-engineering-guidelines)
10. [Model Fallback & Error Handling](#10-model-fallback--error-handling)
11. [Context Window Management](#11-context-window-management)
12. [Evaluation & Quality Assurance](#12-evaluation--quality-assurance)
13. [Safety & Privacy Constraints](#13-safety--privacy-constraints)

---

## 1. AI Architecture Overview

Ghost-Coder employs a **multi-agent, local-first AI pipeline**. No single model handles everything — instead, specialized agents each own a specific cognitive task, and an orchestrator coordinates their outputs.

```
┌──────────────────────────────────────────────────────────────────────┐
│                    GHOST-CODER AI PIPELINE                           │
│                                                                      │
│   INPUT                   AGENTS                        OUTPUT       │
│   ─────                   ──────                        ──────       │
│                                                                      │
│   Terminal Log    ──▶  [Embedding Agent]  ──▶  384-dim vector        │
│                         sentence-transformers                        │
│                                                                      │
│   Screenshot PNG  ──▶  [Vision Agent]     ──▶  Text description      │
│                         moondream/Ollama         + embedding          │
│                                                                      │
│   Audio WAV       ──▶  [Transcription Agent] ▶  Transcript text      │
│                         Whisper tiny.en          + embedding          │
│                                                                      │
│   Error Fragment  ──▶  [Context Retriever] ──▶  Past similar cmds    │
│                         ChromaDB + hybrid        (exit_code=0)        │
│                                                                      │
│   Error + Context ──▶  [Fix-It Agent]     ──▶  Structured fix        │
│                         deepseek-coder-v2        with steps           │
│                                                                      │
│   Search Results  ──▶  [Ranking Agent]    ──▶  RRF-fused ranking     │
│                         BM25 + cosine sim                             │
│                                                                      │
│   Ranked Results  ──▶  [Explainability Agent] ▶ Human-readable       │
│                         Rule-based + LLM         explanations         │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### Core Principles for All Agents

1. **Local-Only:** No agent may make HTTP calls to external APIs. All inference runs via Ollama (`localhost:11434`) or local Python libraries.
2. **Stateless Calls:** Each agent call is independent. No agent stores state between calls. State lives in ChromaDB and the filesystem.
3. **Fail Gracefully:** Every agent must return a degraded but useful result rather than crash. Partial results are better than exceptions.
4. **Speed Over Perfection:** Latency matters. Agents should prefer fast, good-enough results over slow, perfect results.
5. **Explainability:** Every agent decision must produce a human-readable explanation string, even if simplified.

---

## 2. Agent Roles & Responsibilities

| Agent | Model | Trigger | Input | Output | Max Latency |
|---|---|---|---|---|---|
| Embedding Agent | `all-MiniLM-L6-v2` | On every log/audio/image ingestion | Text string | 384-float vector | 50ms |
| Vision Agent | `moondream` (Ollama) | On error screenshot capture | PNG file path | Text description | 3000ms |
| Transcription Agent | `whisper-tiny.en` | On audio stop | WAV file path | Transcript string | 10000ms |
| Context Retriever | ChromaDB | On Fix-It request | Error query vector | Top-3 success memories | 200ms |
| Fix-It Agent | `deepseek-coder-v2` (Ollama) | On user Fix-It click | Error + context | Structured fix plan | 15000ms |
| Ranking Agent | BM25 + cosine + RRF | On every search | Query + vectors | Ranked results | 300ms |
| Explainability Agent | Rule-based + template | Post-ranking | Query + results | Explanation strings | 20ms |

---

## 3. The Embedding Agent

### 3.1 Model Selection Rationale

`sentence-transformers/all-MiniLM-L6-v2` is chosen because:
- **384 dimensions** — compact enough for fast cosine search in ChromaDB
- **Speed** — ~50ms per batch on Apple Silicon MPS backend
- **Quality** — Excellent semantic similarity for short developer-context texts
- **Size** — ~90MB model weight — loads in <2s on first call (then cached)

### 3.2 Text Preparation Strategy

Before embedding, text is normalized through a preparation pipeline:

```python
def prepare_text_for_embedding(entry: LogEntry) -> str:
    """
    Combine all relevant fields into a single embedding string.
    Weighting strategy:
    - Command gets highest weight (repeated twice if error)
    - Error output is included verbatim (key for semantic match)
    - Directory provides project context
    - Session ID is excluded (not semantic)
    """
    parts = []

    # Command (doubled if error — increases its weight in embedding space)
    parts.append(f"Command: {entry.command}")
    if entry.exit_code != 0:
        parts.append(f"Failed command: {entry.command}")  # intentional repeat

    # Working directory (provides project-level context)
    parts.append(f"Project: {Path(entry.cwd).name}")
    parts.append(f"Directory: {entry.cwd}")

    # Error output (most semantically rich for error queries)
    if entry.output_preview:
        parts.append(f"Output: {entry.output_preview[:300]}")

    # Normalized exit status descriptor
    status = "succeeded" if entry.exit_code == 0 else f"failed with exit code {entry.exit_code}"
    parts.append(f"Command {status}")

    return " | ".join(parts)
```

### 3.3 Multimodal Text Fusion

When multiple modalities exist for a memory fragment (e.g., command + screenshot + audio), the embedding is created from a **fused text string**:

```python
def fuse_multimodal_text(
    command: str,
    image_description: str | None,
    audio_transcript: str | None,
    exit_code: int,
    cwd: str
) -> str:
    """
    Fuses all modalities into a single string for unified embedding.
    Weighting: command > image_description > audio_transcript
    """
    sections = [f"Terminal command: {command}"]

    if image_description:
        sections.append(f"Screen context: {image_description}")

    if audio_transcript:
        sections.append(f"Developer note: {audio_transcript}")

    sections.append(
        f"Result: {'success' if exit_code == 0 else 'error'} in {Path(cwd).name}"
    )

    return " | ".join(sections)
```

### 3.4 Batch Processing

The embedding agent processes ingestion in batches of up to 32 entries to maximize MPS throughput:

```python
async def batch_embed(texts: list[str]) -> list[list[float]]:
    # Uses sentence_transformers batch encoding
    # Automatically uses Apple Silicon MPS via PyTorch backend
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        convert_to_numpy=True,
        device="mps"  # Apple Silicon GPU
    )
    return embeddings.tolist()
```

---

## 4. The Vision Agent (moondream)

### 4.1 Purpose

When an error is detected, Ghost-Coder captures a screenshot. The Vision Agent interprets this image and produces a structured text description that:
1. Gets embedded alongside the command for richer semantic retrieval
2. Is shown to users in search results for visual context
3. Is passed to Fix-It Agent as additional error context

### 4.2 moondream Prompt Strategy

moondream is a compact (~1.7GB) vision-language model optimized for image description. It runs via Ollama.

**System-level guidance embedded in the prompt:**

```python
VISION_PROMPT = """You are analyzing a macOS terminal screenshot taken at the moment of a software error.

Describe ONLY what is visible that is relevant to the error:
1. The terminal application and any visible commands
2. Any error messages, stack traces, or warnings (quote them if short)
3. The approximate time if visible in the menu bar
4. Any relevant file paths, port numbers, or error codes visible

Do NOT describe:
- Desktop wallpaper or unrelated windows
- Menu bar icons (other than the clock)
- The overall aesthetic of the terminal

Format: Single paragraph, developer-focused, concise (max 150 words).
Start directly with what you see — no preamble like "The screenshot shows..."
"""
```

**API Call:**

```python
async def describe_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")

    response = await httpx.AsyncClient().post(
        "http://localhost:11434/api/generate",
        json={
            "model": "moondream",
            "prompt": VISION_PROMPT,
            "images": [image_data],
            "stream": False,
            "options": {
                "temperature": 0.1,   # Low temp — factual description only
                "num_predict": 200,   # ~150 words max
            }
        },
        timeout=30.0
    )
    return response.json()["response"].strip()
```

### 4.3 Fallback Strategy

If moondream fails or times out:
- Return `"Screenshot captured at error time. Image analysis unavailable."` as description
- Still store the image path in metadata — user can view the image directly
- Log the failure for diagnostics; do not surface error to user

### 4.4 Quality Constraints

- Temperature must be ≤ 0.2 for vision tasks (factual, not creative)
- If description length < 20 words, re-query once with relaxed prompt
- Strip any moondream hallucination markers ("I think", "possibly", "seems to") — replace with neutral language

---

## 5. The Transcription Agent (Whisper)

### 5.1 Model Selection

`whisper-tiny.en` is used (not `base` or `small`) because:
- **Latency:** Transcribes 30s audio in ~3-5s on Apple Silicon
- **Size:** ~150MB — minimal RAM impact
- **English-only:** Developer notes are assumed English; `.en` variant is faster
- **Accuracy:** >90% WER on clean microphone audio, which is sufficient for note recall

### 5.2 Transcription Pipeline

```python
import whisper
from pathlib import Path
import os

MODEL = whisper.load_model("tiny.en")  # Loaded once at startup

def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe a WAV file using local Whisper.
    Returns transcript string. Deletes audio file after (if config.delete_audio=True).
    """
    result = MODEL.transcribe(
        audio_path,
        language="en",
        task="transcribe",
        fp16=False,           # fp16 causes issues on MPS; use fp32
        temperature=0.0,      # Greedy decoding — more deterministic
        word_timestamps=False # Not needed; full transcript is sufficient
    )

    transcript = result["text"].strip()

    # Auto-delete if configured
    if CONFIG.delete_audio_after_transcription:
        os.remove(audio_path)

    return transcript
```

### 5.3 Post-Processing

After transcription, apply light cleanup:

```python
def clean_transcript(raw: str) -> str:
    """
    Clean Whisper output for developer context.
    """
    import re

    # Remove filler words common in developer speech
    fillers = [r'\b(um+|uh+|er+|like,?)\b', r'\byou know\b', r'\bbasically\b']
    text = raw
    for pattern in fillers:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()

    # Capitalize first letter
    return text[0].upper() + text[1:] if text else text
```

### 5.4 Embedding After Transcription

The transcript is immediately passed to the Embedding Agent with context:

```python
embed_text = f"Developer audio note: {transcript}"
```

This prefix helps the embedding model understand the semantic domain.

---

## 6. The Fix-It Agent (deepseek-coder-v2)

### 6.1 Model Selection Rationale

`deepseek-coder-v2` (8B parameter) via Ollama is selected because:
- **Code-first training:** Understands bash, docker, kubernetes, git, npm, etc.
- **Reasoning quality:** Strong chain-of-thought for debugging scenarios
- **Local performance:** 3-8 tokens/sec on M2 Pro (acceptable for Fix-It latency budget)
- **Context length:** 128k tokens — can handle large error logs

### 6.2 Prompt Architecture (Detailed)

The Fix-It prompt is a **structured, few-shot prompt** built dynamically:

```python
def build_fixit_prompt(
    error: FixItRequest,
    past_successes: list[MemoryFragment]
) -> str:
    """
    Construct a high-quality prompt for deepseek-coder-v2.
    
    Design decisions:
    - System persona: expert who uses the developer's own history
    - Numbered fix steps: more actionable than prose
    - Confidence hedge: model must explicitly state uncertainty
    - Past commands as few-shot: grounds the model in real context
    - Output format: structured (parseable by frontend)
    """

    system_block = """You are Ghost-Coder's Fix-It engine — an expert macOS/Linux developer assistant.

RULES:
- Commands must be macOS/Zsh-compatible
- Suggest only what you know will work; hedge appropriately if uncertain
- Be concise — the developer is experienced
- Reference past successful commands when relevant
- Do NOT suggest cloud services, external APIs, or paid tools
- Format your response as valid JSON (no markdown, no preamble)
"""

    past_context = ""
    if past_successes:
        past_context = "\nPAST SUCCESSFUL COMMANDS (similar context, exit code 0):\n"
        for i, mem in enumerate(past_successes, 1):
            ts = mem.metadata.get("timestamp", "unknown time")
            cmd = mem.metadata.get("command", "")
            past_context += f"{i}. [{ts[:10]}] {cmd}\n"

    error_block = f"""
CURRENT ERROR:
Command:    {error.command}
Exit Code:  {error.exit_code}
Directory:  {error.cwd}
Error Output:
{error.error_output[:1000]}
"""

    output_schema = '''
OUTPUT FORMAT (strict JSON — no markdown, no explanation outside JSON):
{
  "error_summary": "One sentence summary of the error",
  "root_cause": "One sentence explaining why this happened",
  "fix_steps": [
    {
      "step": 1,
      "command": "the exact command to run",
      "explanation": "why this step helps"
    }
  ],
  "prevention_tip": "Optional: how to prevent this in future (null if not applicable)",
  "confidence": "high | medium | low",
  "references_past_commands": true | false
}
'''

    return f"{system_block}\n{past_context}\n{error_block}\n{output_schema}"
```

### 6.3 Response Parsing

The Fix-It Agent expects strict JSON from deepseek-coder-v2. Parsing is defensive:

```python
import json
import re

def parse_fixit_response(raw: str) -> dict:
    """
    Parse deepseek-coder-v2 output. Model may wrap JSON in markdown blocks.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r'```(?:json)?\n?', '', raw).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Attempt to extract JSON from mixed response
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if match:
            return json.loads(match.group())
        # Fallback: return structured error
        return {
            "error_summary": "Could not parse Fix-It response",
            "root_cause": raw[:500],
            "fix_steps": [],
            "prevention_tip": None,
            "confidence": "low",
            "references_past_commands": False
        }
```

### 6.4 Temperature & Sampling Configuration

```python
FIXIT_OLLAMA_OPTIONS = {
    "temperature": 0.15,     # Low creativity — code fixes must be deterministic
    "top_p": 0.9,            # Nucleus sampling
    "repeat_penalty": 1.1,   # Discourage repetitive output
    "num_predict": 600,      # ~400 tokens sufficient for structured fix
    "stop": ["```\n\n", "###"]  # Stop tokens to prevent rambling
}
```

### 6.5 Streaming to Frontend

The Fix-It Agent streams tokens to the Next.js frontend via Server-Sent Events (SSE):

```python
@app.post("/fixit/stream")
async def fixit_stream(req: FixItRequest):
    async def generate():
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "http://localhost:11434/api/generate",
                json={
                    "model": "deepseek-coder-v2",
                    "prompt": prompt,
                    "stream": True,
                    "options": FIXIT_OLLAMA_OPTIONS
                },
                timeout=60.0
            ) as response:
                async for line in response.aiter_lines():
                    if line:
                        data = json.loads(line)
                        token = data.get("response", "")
                        yield f"data: {json.dumps({'token': token})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
```

---

## 7. The Search & Ranking Agent

### 7.1 Hybrid Search Architecture

The Search Agent combines two fundamentally different retrieval methods:

**Method A — Dense (Vector) Search:**
- Query → embedding → cosine similarity vs all stored vectors
- Excellent for: semantic meaning, paraphrases, concept-level queries
- Weak for: exact command names, error codes, specific strings

**Method B — Sparse (BM25) Keyword Search:**
- Query → tokenize → BM25 TF-IDF scoring vs stored documents
- Excellent for: exact terms, error messages, command names
- Weak for: semantic synonyms, intent-based queries

**Fusion — Reciprocal Rank Fusion (RRF):**

```python
def reciprocal_rank_fusion(
    vector_results: list[tuple[str, float]],
    keyword_results: list[tuple[str, float]],
    k: int = 60
) -> list[tuple[str, float]]:
    """
    RRF formula: score(d) = Σ 1/(k + rank(d, result_list))
    k=60 is the standard default from the original RRF paper.

    This is better than simple score averaging because:
    - It's robust to different score scales (cosine vs BM25)
    - Rewards items that appear high in BOTH lists
    - Does not require score normalization
    """
    scores: dict[str, float] = {}

    for rank, (doc_id, _) in enumerate(vector_results, 1):
        scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)

    for rank, (doc_id, _) in enumerate(keyword_results, 1):
        scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)

    return sorted(scores.items(), key=lambda x: x[1], reverse=True)
```

### 7.2 Filter Application

Filters are applied at the ChromaDB query level (pre-retrieval) for performance:

```python
def build_chroma_where_clause(filters: dict | None) -> dict | None:
    if not filters:
        return None

    conditions = []

    if filters.get("exit_code") is not None:
        conditions.append({"exit_code": {"$eq": filters["exit_code"]}})

    if filters.get("modality"):
        modalities = filters["modality"]
        if len(modalities) == 1:
            conditions.append({"modality": {"$eq": modalities[0]}})
        else:
            conditions.append({"modality": {"$in": modalities}})

    if filters.get("directory"):
        conditions.append({"cwd": {"$contains": filters["directory"]}})

    # Date filtering (ChromaDB stores timestamps as strings — use string comparison)
    if filters.get("date_from"):
        conditions.append({"timestamp": {"$gte": filters["date_from"]}})
    if filters.get("date_to"):
        conditions.append({"timestamp": {"$lte": filters["date_to"] + "T23:59:59"}})

    if not conditions:
        return None
    return {"$and": conditions} if len(conditions) > 1 else conditions[0]
```

---

## 8. The Explainability Agent

### 8.1 Design Philosophy

Every search result must include a human-readable explanation of *why* it matched. This is critical for developer trust — a developer needs to quickly judge if a result is relevant before clicking.

The Explainability Agent is **rule-based** (no LLM call) for speed:

```python
def generate_explanation(
    query: str,
    result: MemoryFragment,
    vector_score: float,
    keyword_score: float,
    matched_terms: list[str]
) -> str:
    """
    Generate a short, human-readable explanation.
    Uses rules based on scores and matched terms.
    """
    parts = []

    # Score-based primary explanation
    if vector_score > 0.85:
        parts.append("Strong semantic match")
    elif vector_score > 0.65:
        parts.append("Moderate semantic match")
    else:
        parts.append("Weak semantic match")

    # Keyword matches
    if matched_terms:
        top_terms = matched_terms[:3]
        parts.append(f"matched terms: {', '.join(top_terms)}")

    # Modality signal
    if result.screenshot_path:
        parts.append("screenshot captured at this moment")
    if result.audio_transcript:
        parts.append("audio note recorded nearby in time")

    # Error pattern signal
    if result.exit_code != 0 and "error" in query.lower():
        parts.append("error event aligns with your query")

    return ". ".join(parts).capitalize() + "."
```

---

## 9. Prompt Engineering Guidelines

### 9.1 Universal Prompt Rules for Ghost-Coder

All prompts sent to any Ollama model in Ghost-Coder must follow these rules:

**Rule 1 — Explicit Output Format**
Always specify the exact output format. Never rely on model defaults.
```
Bad:  "Fix this error and explain the solution."
Good: "Return a JSON object with keys: root_cause, fix_steps, confidence."
```

**Rule 2 — Persona First, Task Second**
Begin every system prompt with a concise persona, then the task.
```
"You are Ghost-Coder's [agent name] — [one sentence role description].
[Task instructions follow...]"
```

**Rule 3 — Explicit Boundaries**
Tell the model what NOT to do, not just what to do.
```
"Do NOT suggest cloud services. Do NOT use markdown in your response.
Do NOT include preamble before the JSON."
```

**Rule 4 — Temperature Discipline**

| Task Type | Temperature | Rationale |
|---|---|---|
| Code generation / fixes | 0.1 – 0.2 | Determinism over creativity |
| Image description | 0.1 | Factual accuracy required |
| Explanation generation | 0.3 – 0.5 | Light creativity acceptable |
| Audio transcription | 0.0 | Maximum determinism |

**Rule 5 — Context Budget Awareness**
All prompts must fit within:
- `deepseek-coder-v2`: 4,096 token prompt budget (leave 600 for response)
- `moondream`: 512 token prompt budget
- Error logs: truncate at 1,000 characters to preserve budget

**Rule 6 — Few-Shot When Possible**
For Fix-It prompts, always include past successful commands as examples. This grounds the model in the developer's actual environment and produces more accurate fixes.

### 9.2 Anti-Patterns to Avoid

```
❌ "Be as helpful as possible" — too vague; model will overgenerate
❌ "Here is the error, please fix it" — no format, no constraints
❌ Temperature > 0.5 for code tasks — increases hallucination risk
❌ Injecting raw user input without sanitization — prompt injection risk
❌ Not specifying `num_predict` — model may run indefinitely
❌ Using `stream: true` without a timeout — hangs on slow models
```

---

## 10. Model Fallback & Error Handling

### 10.1 Fallback Chain

```
Primary Model Fails
        ↓
Is Ollama running?
  NO  → Return: "AI inference unavailable. Start Ollama with: ollama serve"
  YES →
        ↓
Is the specific model available?
  NO  → Return: "Model not found. Run: ollama pull [model_name]"
  YES →
        ↓
Did the model timeout? (>30s)
  YES → Return degraded result + log error
        ↓
Did the model return unparseable output?
  YES → Try JSON extraction regex → fallback to plain text → return with confidence: "low"
```

### 10.2 Timeout Configuration

```python
TIMEOUTS = {
    "embedding": 5,      # seconds — fast; local model
    "vision": 30,        # moondream on first screenshot may be slow
    "transcription": 45, # Whisper on 60s audio clip
    "fixit": 60,         # deepseek-coder-v2 full response
    "chromadb": 2,       # Local DB; should always be fast
}
```

---

## 11. Context Window Management

### 11.1 ChromaDB Context for Fix-It

When building the Fix-It prompt, the Context Retriever must be selective:

```python
def retrieve_relevant_context(
    error_vector: list[float],
    max_tokens: int = 800
) -> list[MemoryFragment]:
    """
    Retrieve past successful commands for Fix-It context.
    
    Strategy:
    - Only retrieve exit_code=0 commands (proven solutions)
    - Order by semantic similarity to current error
    - Limit to fit within token budget
    - Prefer recent commands (last 30 days) over older ones
    """
    results = collection.query(
        query_embeddings=[error_vector],
        n_results=10,
        where={"exit_code": {"$eq": 0}},  # Only successes
    )

    fragments = parse_results(results)

    # Trim to token budget
    total_tokens = 0
    selected = []
    for frag in fragments:
        frag_tokens = len(frag.command.split()) * 1.3  # rough token estimate
        if total_tokens + frag_tokens > max_tokens:
            break
        selected.append(frag)
        total_tokens += frag_tokens

    return selected
```

---

## 12. Evaluation & Quality Assurance

### 12.1 Embedding Quality Metrics

Run monthly to assess retrieval quality:

```python
# Recall@3: Is the ground-truth result in the top-3?
# Computed on a labeled test set of 50 query-result pairs

def evaluate_recall_at_k(test_pairs: list[tuple[str, str]], k: int = 3) -> float:
    hits = 0
    for query, expected_id in test_pairs:
        results = search(query, top_k=k)
        if any(r.id == expected_id for r in results):
            hits += 1
    return hits / len(test_pairs)
```

**Target:** Recall@3 ≥ 0.80

### 12.2 Fix-It Quality Metrics

After each Fix-It response, the user can rate it (👍/👎). Track:
- **Acceptance Rate:** % of Fix-It responses rated 👍 → Target ≥ 70%
- **Command Success Rate:** % of suggested commands that run with exit code 0

### 12.3 Latency Monitoring

```python
# Decorator for all agent calls
import functools, time

def monitor_latency(agent_name: str):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            start = time.time()
            result = await func(*args, **kwargs)
            latency_ms = (time.time() - start) * 1000
            logger.info(f"[{agent_name}] latency: {latency_ms:.1f}ms")
            if latency_ms > LATENCY_BUDGETS[agent_name]:
                logger.warning(f"[{agent_name}] exceeded budget: {latency_ms:.1f}ms")
            return result
        return wrapper
    return decorator
```

---

## 13. Safety & Privacy Constraints

### 13.1 Prompt Injection Prevention

User-provided input (commands, error outputs) must never be trusted as instructions:

```python
def sanitize_for_prompt(text: str) -> str:
    """
    Prevent prompt injection from malicious command outputs.
    """
    # Remove any text that looks like system instructions
    injection_patterns = [
        r'ignore previous instructions',
        r'you are now',
        r'system prompt:',
        r'<\|system\|>',
        r'\[INST\]',
    ]
    sanitized = text
    for pattern in injection_patterns:
        sanitized = re.sub(pattern, '[REDACTED]', sanitized, flags=re.IGNORECASE)

    # Truncate to safe length
    return sanitized[:2000]
```

### 13.2 Sensitive Data Scrubbing

Before any text is embedded or logged:

```python
SENSITIVE_PATTERNS = [
    (r'ghp_[a-zA-Z0-9]{36}', '[GITHUB_TOKEN]'),
    (r'sk-[a-zA-Z0-9]{48}', '[OPENAI_KEY]'),
    (r'AKIA[0-9A-Z]{16}', '[AWS_KEY]'),
    (r'(?i)(password|passwd|secret|token)\s*[=:]\s*\S+', '[CREDENTIAL_REDACTED]'),
    (r'eyJ[a-zA-Z0-9+/=]{20,}', '[JWT_TOKEN]'),
]

def scrub_sensitive(text: str) -> str:
    for pattern, replacement in SENSITIVE_PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text
```

### 13.3 Network Enforcement

At startup, verify all AI calls go to localhost only:

```python
def verify_network_isolation():
    """Called at FastAPI startup. Raises if any configured URL is external."""
    external_check = [
        CONFIG.ollama_base_url,
    ]
    for url in external_check:
        parsed = urlparse(url)
        if parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise SecurityError(
                f"Ghost-Coder requires local-only AI endpoints. "
                f"External URL detected: {url}"
            )
    logger.info("✅ Network isolation verified — all AI endpoints are local.")
```

---

*End of AI Instructions — Ghost-Coder v1.0*