# Ghost-Coder — UI/UX Design Document

**Version:** 1.0.0  
**Status:** Draft  
**Author:** Ghost-Coder Design  
**Last Updated:** 2026-05-06

---

## Table of Contents

1. [Design Philosophy](#1-design-philosophy)
2. [Design System](#2-design-system)
3. [Information Architecture](#3-information-architecture)
4. [Screen Designs](#4-screen-designs)
5. [Component Library](#5-component-library)
6. [Interaction Patterns](#6-interaction-patterns)
7. [Accessibility](#7-accessibility)
8. [Motion Design](#8-motion-design)
9. [Responsive Behavior](#9-responsive-behavior)
10. [Error States & Edge Cases](#10-error-states--edge-cases)

---

## 1. Design Philosophy

### 1.1 Core Aesthetic — "Dark Terminal Intelligence"

Ghost-Coder is a tool *for* developers, designed to feel like it belongs in a developer's environment — not a marketing website. The visual language is rooted in the terminal: dark backgrounds, monospace type, precise grid, and subtle green-on-black signals that echo the Unix tradition.

At the same time, it is not a raw terminal. Ghost-Coder is an intelligent layer *above* the terminal, so the UI introduces modern micro-interactions, smooth transitions, and structured information hierarchy — the machine is smart, and it should *feel* smart.

**Design Pillars:**

| Pillar | Execution |
|---|---|
| **Dark & Dense** | Near-black backgrounds (`#0a0a0a`), information-dense layouts, no wasted whitespace |
| **Terminal DNA** | Monospace font throughout, `>` prompt symbols, color-coded exit codes |
| **Confident Precision** | Sharp corners, 1px borders, exact grid alignment — nothing is approximate |
| **Subtle Intelligence** | Animations communicate data processing, not decoration |
| **Privacy Signal** | Persistent "All Local" indicator reinforces zero-cloud guarantee |

### 1.2 Anti-Patterns (What We Avoid)

- No rounded "pill" buttons or bubbly card designs
- No white or light-mode default
- No sans-serif body text (monospace *is* the language here)
- No loading spinners — use skeleton screens + streaming text
- No purple gradient backgrounds (generic AI aesthetic)
- No popups or modals for primary flows

---

## 2. Design System

### 2.1 Color Palette

```
── PRIMARY SURFACES ────────────────────────────────────────────────
Background Base:      #0a0a0a    ← Near-black canvas
Surface Primary:      #111111    ← Cards, panels
Surface Secondary:    #1a1a1a    ← Hover states, inputs
Surface Tertiary:     #222222    ← Borders, dividers

── ACCENT COLORS ───────────────────────────────────────────────────
Emerald Primary:      #10b981    ← Primary accent (success, active)
Emerald Dim:          #059669    ← Secondary actions
Emerald Glow:         #10b98120  ← Background glow for active items

── SEMANTIC COLORS ─────────────────────────────────────────────────
Error Red:            #ef4444    ← Exit code ≠ 0, error states
Warning Amber:        #f59e0b    ← Low confidence, warnings
Success Green:        #22c55e    ← Exit code 0, success
Info Blue:            #3b82f6    ← Audio modality, info badges

── TEXT ────────────────────────────────────────────────────────────
Text Primary:         #f4f4f5    ← Main content
Text Secondary:       #a1a1aa    ← Metadata, labels
Text Tertiary:        #52525b    ← Timestamps, placeholders
Text Code:            #10b981    ← Commands, file paths (green)
Text Accent:          #10b981    ← Highlighted matches

── BORDERS ─────────────────────────────────────────────────────────
Border Default:       #27272a    ← Card borders
Border Focus:         #10b981    ← Input focus ring
Border Error:         #ef4444    ← Error card borders
```

### 2.2 Typography

```
── FONTS ───────────────────────────────────────────────────────────
Primary (All UI):     "JetBrains Mono" — weights 400, 500, 600, 700
  → Every element uses monospace. This is intentional.
  → Import: @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap')

Fallback Stack:       "Fira Code", "Cascadia Code", "Menlo", monospace

── TYPE SCALE ──────────────────────────────────────────────────────
xs:    11px / 16px line-height   ← Timestamps, badges
sm:    13px / 20px               ← Metadata, labels
base:  14px / 22px               ← Body text, commands
lg:    16px / 24px               ← Card titles, section headers
xl:    20px / 28px               ← Page titles
2xl:   28px / 36px               ← Hero text (search page)
3xl:   36px / 44px               ← App name

── SPECIAL STYLES ──────────────────────────────────────────────────
Command text:         font-size: 13px; color: #10b981; font-weight: 500
Exit code badge:      font-size: 11px; font-weight: 700; letter-spacing: 0.05em
Score meter:          font-size: 11px; color: #a1a1aa; font-variant-numeric: tabular-nums
```

### 2.3 Spacing System

Uses a strict 4px base grid:

```
2px   → Micro (icon gaps, badge padding)
4px   → XS (tight spacing)
8px   → SM (inner padding)
12px  → MD-SM
16px  → MD (standard padding, gaps)
24px  → LG (section gaps)
32px  → XL (major sections)
48px  → 2XL (page padding)
64px  → 3XL (hero sections)
```

### 2.4 Border Radius

Ghost-Coder uses minimal rounding — sharp edges signal precision:

```
0px   → Input fields, code blocks (terminal-faithful)
2px   → Badges, tags
4px   → Cards, panels
6px   → Buttons (only rounded slightly — not pill)
8px   → Modals, drawers
```

### 2.5 Iconography

- **Library:** Lucide React (consistent, clean, developer-friendly)
- **Style:** Outline, 1.5px stroke, 16×16 default, 20×20 for interactive
- **Key Icons Used:**

```
Ghost          → 👻 or custom SVG — App identity
Search         → lucide: Search
Terminal       → lucide: Terminal
Camera         → lucide: Camera
Mic            → lucide: Mic
Zap            → lucide: Zap (Fix-It)
Clock          → lucide: Clock (timeline)
Shield         → lucide: Shield (privacy indicator)
Trash2         → lucide: Trash2 (purge)
CheckCircle    → lucide: CheckCircle (success)
XCircle        → lucide: XCircle (error)
ChevronRight   → lucide: ChevronRight (expand)
Copy           → lucide: Copy (copy command)
```

---

## 3. Information Architecture

### 3.1 App Structure

```
Ghost-Coder
│
├── / (Timeline View)              ← Default landing
│   ├── Header (App name + stats)
│   ├── Search Bar (always present)
│   ├── Session Selector (tab bar)
│   └── Timeline Feed
│       ├── Session Group (date + session ID)
│       │   ├── Command Block
│       │   │   ├── [Success] Green border
│       │   │   └── [Error] Red border + Screenshot thumbnail
│       │   └── Audio Note Block (if any)
│       └── Repeat...
│
├── /search (Search Page)          ← Spotlight experience
│   ├── Large Search Input
│   ├── Query Examples (empty state)
│   ├── Search Results
│   │   └── ResultCard × N
│   │       ├── Relevance Score Bar
│   │       ├── Command Snippet
│   │       ├── Screenshot (if available)
│   │       ├── Audio Transcript (if available)
│   │       ├── Metadata row (time, dir, modality)
│   │       └── Fix-It Button (if exit_code ≠ 0)
│   └── Fix-It Modal (overlay)
│
└── /settings (Settings)           ← Config + privacy controls
    ├── System Status
    ├── Model Config
    ├── Exclusion Rules
    ├── Storage Stats
    └── Danger Zone (Purge)
```

### 3.2 Navigation

Navigation is minimal and persistent — a narrow sidebar at 56px width (icon-only with tooltips):

```
[Ghost Icon]     ← Home / Timeline
[Search Icon]    ← Search
[Settings Icon]  ← Settings (bottom, pinned)
[Shield Icon]    ← Privacy status dot (green = local, red = warning)
```

---

## 4. Screen Designs

### 4.1 Screen 1 — Timeline View (`/`)

```
┌────────────────────────────────────────────────────────────┐
│ 👻  ghost-coder                    [🛡 all local] [●] live  │
│     1,847 memories · 3 sessions today                      │
├────┬───────────────────────────────────────────────────────┤
│ 🔍 │  search your memory...                      ⌘K        │
│    │                                                        │
│    │  TODAY — SESSION abc123                                │
│    │  ─────────────────────────────────────────────────    │
│    │                                                        │
│    │  14:32  > docker-compose up --build           [✗ 1]   │
│    │  ┌─────────────────────────────────────────────────┐  │
│    │  │ Error response from daemon: network ghost_def..  │  │
│    │  │ [📸 screenshot]                    [⚡ Fix-It]   │  │
│    │  └─────────────────────────────────────────────────┘  │
│    │                                                        │
│    │  14:29  > docker network create ghost_default  [✓ 0]  │
│    │                                                        │
│    │  14:25  > npm run build                        [✓ 0]  │
│    │                                                        │
│    │  14:18  🎙 Audio note (0:42)  "the issue was..."      │
│    │                                                        │
│    │  YESTERDAY — SESSION def456                           │
│    │  ─────────────────────────────────────────────────    │
│    │  ...                                                   │
│ ⚙️  │                                                        │
└────┴───────────────────────────────────────────────────────┘
```

**Design Notes:**
- Exit codes displayed as colored badges: `[✓ 0]` green, `[✗ 1]` red
- Timestamps left-aligned in `#52525b`, 12px
- Commands right-side in `#10b981` (emerald)
- Error cards have `border-left: 2px solid #ef4444`
- Success commands have no card — just a single line (minimal noise)
- Audio notes shown as waveform icon + duration + transcript preview

### 4.2 Screen 2 — Search Page (`/search`)

```
┌────────────────────────────────────────────────────────────┐
│ 👻                                                          │
│                                                             │
│                                                             │
│   ╔═══════════════════════════════════════════════════╗    │
│   ║  🔍  that docker error from last tuesday_         ║    │
│   ╚═══════════════════════════════════════════════════╝    │
│        ↑ Full-width, large input, sharp borders            │
│                                                             │
│   Searched 1,847 memories in 187ms                         │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ #1  ████████████████████░░░░  92.1%  [📸] [🎙]     │  │
│   │                                                     │  │
│   │  > docker-compose up --build                        │  │
│   │    Error: network ghost_default not found           │  │
│   │                                                     │  │
│   │  📁 ~/projects/myapp    🕐 Apr 30, 09:14   [✗ 1]   │  │
│   │                                                     │  │
│   │  💡 High semantic match: Docker network errors...   │  │
│   │                                                     │  │
│   │  [📸 screenshot thumbnail]        [⚡ Fix-It]       │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ #2  ██████████████░░░░░░░░░░  71.3%                 │  │
│   │  > docker network ls                                │  │
│   │    ...                                              │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

**Design Notes:**
- Score bar: filled rectangle, emerald for high (>80%), amber for medium (50-80%), dim for low (<50%)
- Modality icons: `📸` = has screenshot, `🎙` = has audio, both shown in top-right of card
- `💡 Explanation` row in `#52525b`, italic, shows *why* the result matched
- Fix-It button: sharp border, emerald text, no fill (ghost button style) — fills on hover

### 4.3 Fix-It Modal

```
┌─────────────────────────────────────────────────────────────┐
│ ⚡ Fix-It — deepseek-coder-v2                           [✕] │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ERROR                                                      │
│  > docker-compose up --build  →  exit 1                    │
│  Error: network ghost_default not found                     │
│                                                             │
│  ─────────────────────────────────────────────────────     │
│                                                             │
│  ROOT CAUSE                                                 │
│  Docker Compose cannot find the external network            │
│  "ghost_default" which must be created before startup.      │
│                                                             │
│  FIX                                                        │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ $ docker network create ghost_default          [copy] │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ $ docker-compose up --build                   [copy]  │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  BASED ON YOUR PAST COMMANDS (Apr 28)                       │
│  > docker network create ghost_default  [✓ 0]              │
│                                                             │
│  PREVENTION                                                 │
│  Add network creation to your docker-compose.yml or a      │
│  Makefile target to avoid this on fresh environments.       │
│                                                             │
│  Confidence: HIGH  ·  Inference: 2.3s                      │
└─────────────────────────────────────────────────────────────┘
```

### 4.4 Settings Page (`/settings`)

```
┌────────────────────────────────────────────────────────────┐
│ ⚙ settings                                                  │
├────────────────────────────────────────────────────────────┤
│                                                             │
│  SYSTEM STATUS                                              │
│  FastAPI Backend    ● running (port 8000)                   │
│  ChromaDB          ● healthy (1,847 vectors, 42 MB)         │
│  Ollama            ● running (deepseek-coder-v2, moondream) │
│  Whisper           ● ready (tiny.en)                        │
│  Network Egress    ● zero external requests (verified)      │
│                                                             │
│  MODELS                                                     │
│  Embedding:  [all-MiniLM-L6-v2          ▾]                 │
│  Fix-It:     [deepseek-coder-v2         ▾]                 │
│  Vision:     [moondream                 ▾]                 │
│  Whisper:    [tiny.en                   ▾]                 │
│                                                             │
│  PRIVACY                                                    │
│  [✓] Auto-screenshot on error                               │
│  [✓] Delete audio after transcription                       │
│  [ ] Index browser hyperlinks                               │
│                                                             │
│  EXCLUSION PATTERNS                                         │
│  password, secret, token, api_key, export.*KEY  [+ add]    │
│                                                             │
│  STORAGE                                                    │
│  Location: ~/.ghost_coder/                                  │
│  Memories: 1,847   Size: 142 MB   Oldest: Apr 15, 2026     │
│                                                             │
│  ─────────────────────────────────────────────────────     │
│  DANGER ZONE                                                │
│                                                             │
│  [  Purge All Memories  ]   ← Red border, requires confirm  │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

---

## 5. Component Library

### 5.1 SearchBar

```
State: Empty
┌─────────────────────────────────────────────────────────────┐
│  🔍  search your memory...                         ⌘K       │
└─────────────────────────────────────────────────────────────┘
Border: 1px solid #27272a
Background: #111111

State: Focused
┌─────────────────────────────────────────────────────────────┐
│  🔍  _                                             ⌘K       │
└─────────────────────────────────────────────────────────────┘
Border: 1px solid #10b981 (emerald focus ring)
Background: #111111
Box-shadow: 0 0 0 3px #10b98115

State: Loading
┌─────────────────────────────────────────────────────────────┐
│  🔍  that docker error...                  [···searching]   │
└─────────────────────────────────────────────────────────────┘
Right: animated dots pulse in emerald
```

### 5.2 ResultCard

```
┌─────────────────────────────────────────────────────────────┐  ← border: 1px solid #27272a
│                                                             │     hover: border-color: #3f3f46
│  #1  ████████████████████░░░░░  92.1%  hybrid  📸 🎙       │  ← header row
│                                                             │
│  > docker-compose up --build                                │  ← command (emerald, mono)
│    Error: network ghost_default not found                   │  ← output (red-ish, mono)
│                                                             │
│  📁 ~/projects/myapp   🕐 Apr 30, 09:14   exit: 1          │  ← metadata row (zinc-500)
│                                                             │
│  💡 Matched via Docker + network keywords + vector sim      │  ← explanation (italic, zinc-600)
│                                                             │
│  [screenshot_thumb]                         [⚡ Fix-It]     │
└─────────────────────────────────────────────────────────────┘
```

**Exit code styling:**
- `exit: 0` → `color: #22c55e`
- `exit: 1+` → `color: #ef4444`

**Score bar:**
- Width: `score * 100%` of a fixed 120px track
- Color: `#10b981` if score > 0.8, `#f59e0b` if 0.5–0.8, `#52525b` below

### 5.3 CommandBlock (Timeline)

```
Success:
  14:29  > docker network create ghost_default          ✓ 0
          (single line, no card, green checkmark, minimal)

Error:
  14:32  > docker-compose up --build                    ✗ 1
  ┌── Error card ──────────────────────────────────────────┐
  │ border-left: 2px solid #ef4444                         │
  │ Error: network ghost_default not found                 │
  │ [📸] [⚡ Fix-It]                                       │
  └────────────────────────────────────────────────────────┘
```

### 5.4 AudioNoteBlock

```
  14:18  🎙  Audio Note  0:42                              ▶
  ┌────────────────────────────────────────────────────────┐
  │ "the issue was that moondream needs at least 4GB VRAM  │
  │  to run properly, so on M1 8GB you'll hit memory       │
  │  pressure — the fix was to use quantized q4..."        │
  └────────────────────────────────────────────────────────┘
```

### 5.5 Fix-It Button

```
Default:
┌──────────────────┐
│ ⚡ Fix-It         │   border: 1px solid #10b981, color: #10b981, bg: transparent
└──────────────────┘

Hover:
┌──────────────────┐
│ ⚡ Fix-It         │   bg: #10b98110, box-shadow: 0 0 8px #10b98120
└──────────────────┘

Loading:
┌──────────────────┐
│ ⚡ analyzing...   │   text pulses, border animates dash pattern
└──────────────────┘
```

### 5.6 Privacy Badge (Always Visible)

```
[🛡 all local]   ← Persistent in header
  color: #10b981
  font-size: 11px
  letter-spacing: 0.08em
  text-transform: uppercase
  border: 1px solid #10b98140
  padding: 2px 8px
  border-radius: 2px
```

---

## 6. Interaction Patterns

### 6.1 Global Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `⌘ + K` | Focus search bar (from anywhere) |
| `⌘ + /` | Open search page |
| `ESC` | Close modal / clear search |
| `↑ / ↓` | Navigate results |
| `Enter` | Open selected result detail |
| `⌘ + Enter` | Trigger Fix-It on selected error result |
| `⌘ + C` (on result) | Copy command to clipboard |

### 6.2 Search Behavior

- **Debounce:** 300ms after last keystroke before API call
- **Min length:** 3 characters before searching
- **Empty state:** Show 5 example queries (recent/contextual)
- **No results:** "No memories found. Try different terms."
- **Streaming:** Results stream in as they arrive (each card animates in)

### 6.3 Fix-It Flow

```
User clicks [⚡ Fix-It]
     ↓
Button shows "analyzing..." (pulse animation)
     ↓
Modal opens with shimmer skeleton (while LLM streams)
     ↓
Content streams in token by token (typewriter effect)
     ↓
"Copy" buttons appear after full response
     ↓
User copies command → button shows "✓ copied" for 2s
```

### 6.4 Screenshot Preview

- Thumbnails: 120×80px, rounded 2px
- Click to expand: full-screen overlay with `ESC` to close
- Overlay background: `rgba(0,0,0,0.9)` with blur
- Image bordered with `1px solid #27272a`

---

## 7. Accessibility

### 7.1 Color Contrast

| Element | Foreground | Background | Ratio | WCAG |
|---|---|---|---|---|
| Body text | `#f4f4f5` | `#0a0a0a` | 18.5:1 | AAA |
| Secondary text | `#a1a1aa` | `#0a0a0a` | 7.1:1 | AA |
| Emerald on dark | `#10b981` | `#0a0a0a` | 5.4:1 | AA |
| Error red | `#ef4444` | `#0a0a0a` | 4.7:1 | AA |

### 7.2 Keyboard Navigation

- All interactive elements in logical tab order
- Focus rings: `outline: 2px solid #10b981; outline-offset: 2px`
- Skip-to-content link for screen readers
- Modal traps focus within when open

### 7.3 Screen Reader Support

- `aria-live="polite"` on search results container
- `aria-label` on icon-only buttons
- `role="status"` on query time / memory count
- Screenshots have `alt` text from moondream description
- Audio notes have full transcript as `aria-description`

### 7.4 Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 8. Motion Design

### 8.1 Animation Principles

- **Purpose-first:** Animations communicate state changes, not decoration
- **Fast:** Most transitions 150–250ms
- **Easing:** `cubic-bezier(0.16, 1, 0.3, 1)` (spring-like, snappy)
- **Never blocking:** No animation delays initial content

### 8.2 Key Animations

**Search Results (Framer Motion):**
```typescript
const cardVariants = {
  hidden: { opacity: 0, y: 8, filter: "blur(4px)" },
  visible: (i: number) => ({
    opacity: 1, y: 0, filter: "blur(0px)",
    transition: { delay: i * 0.06, duration: 0.25, ease: [0.16, 1, 0.3, 1] }
  })
};
```

**Fix-It Streaming (typewriter):**
```typescript
// Characters appear one by one as LLM streams
// Cursor blinks at end of current text
// Code blocks appear as complete units (not char by char)
```

**Score Bar Fill:**
```css
.score-bar {
  width: 0%;
  transition: width 0.4s cubic-bezier(0.16, 1, 0.3, 1) 0.1s;
}
/* JS sets width after mount → animated fill */
```

**Modal Enter:**
```typescript
const modalVariants = {
  hidden: { opacity: 0, scale: 0.97, y: 4 },
  visible: { opacity: 1, scale: 1, y: 0, transition: { duration: 0.2 } }
};
```

**Privacy Badge Pulse (on hover):**
```css
.privacy-badge:hover {
  box-shadow: 0 0 12px #10b98130;
  transition: box-shadow 0.3s ease;
}
```

---

## 9. Responsive Behavior

Ghost-Coder is primarily a desktop tool (macOS). Responsive targets:

| Breakpoint | Target | Behavior |
|---|---|---|
| 1280px+ | Mac Studio / large display | Full layout, timeline + search split |
| 1024px | MacBook Pro 14" | Standard layout (default) |
| 768px | MacBook Air 13" | Compact, sidebar collapses to icons |
| <768px | Not a primary target | Basic functional layout, no timeline view |

### 9.1 Layout Shifts

- **Sidebar:** 56px icon-only (always) — no text labels collapse needed
- **Search bar:** Full width at all breakpoints
- **Result cards:** Single column always
- **Timeline:** Hidden on <768px; search-only interface shown

---

## 10. Error States & Edge Cases

### 10.1 Backend Offline

```
┌──────────────────────────────────────────────────────────────┐
│  ● Backend offline                                           │
│  Ghost-Coder API is not responding.                          │
│  Run: uvicorn backend.main:app --reload                      │
│                                       [retry connection]     │
└──────────────────────────────────────────────────────────────┘
```

### 10.2 Ollama Not Running

```
⚠ Fix-It unavailable — Ollama not detected
  Start with: ollama serve
  Then pull: ollama pull deepseek-coder-v2
```

### 10.3 No Memories Yet

```
        👻
  
  No memories yet.
  
  Your terminal activity will appear here
  once the logger is active.
  
  Check your .zshrc setup:
  > source ~/.ghost_coder/ghost_logger.zsh
  
  [open setup guide]
```

### 10.4 Fix-It Low Confidence

```
Confidence: LOW
──────────────────────────────────────────
⚠ This suggestion has low confidence.
  Ghost-Coder found limited relevant past context.
  Verify before running these commands.
```

---

*End of UI/UX Design Document — Ghost-Coder v1.0*