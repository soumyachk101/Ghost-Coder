// Ghost-Coder Dashboard Logic
const API_BASE = window.location.origin;

// State
let currentView = "timeline";
let memoriesById = {};
let fixitBuffer = "";

// DOM Elements
const views = {
    timeline: document.getElementById("view-timeline"),
    search: document.getElementById("view-search"),
    settings: document.getElementById("view-settings"),
};

const navItems = document.querySelectorAll(".nav-links li");
const viewTitle = document.getElementById("view-title");
const timelineList = document.getElementById("timeline-list");
const searchInput = document.getElementById("search-input");
const searchResultsList = document.getElementById("search-results-list");
const fixitModal = document.getElementById("modal-fixit");
const fixitResponseEl = document.getElementById("fixit-response");
const fixitLoaderEl = document.getElementById("fixit-loader");

// Initialize
document.addEventListener("DOMContentLoaded", () => {
    setupNavigation();
    setupSearch();
    setupSettings();
    setupModal();
    setupKeybinds();
    fetchTimeline();
    refreshHealth();

    setInterval(fetchTimeline, 5000);
    setInterval(refreshHealth, 7000);
});

// Navigation
function setupNavigation() {
    navItems.forEach((item) => {
        item.addEventListener("click", () => {
            const view = item.getAttribute("data-view");
            switchView(view);
            navItems.forEach((n) => n.classList.remove("active"));
            item.classList.add("active");
        });
    });
}

function switchView(viewName) {
    currentView = viewName;
    Object.keys(views).forEach((v) => views[v].classList.add("hidden"));
    views[viewName].classList.remove("hidden");
    const titles = {
        timeline: "Terminal Timeline",
        search: "Semantic Search",
        settings: "System Settings",
    };
    viewTitle.textContent = titles[viewName];
    if (viewName === "search") {
        setTimeout(() => searchInput.focus(), 50);
    }
}

function setupKeybinds() {
    document.addEventListener("keydown", (e) => {
        const cmdK = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k";
        if (cmdK) {
            e.preventDefault();
            switchView("search");
            navItems.forEach((n) => n.classList.toggle("active", n.dataset.view === "search"));
        }
        if (e.key === "Escape") {
            if (!fixitModal.classList.contains("hidden")) {
                fixitModal.classList.add("hidden");
            } else if (currentView === "search") {
                switchView("timeline");
                navItems.forEach((n) => n.classList.toggle("active", n.dataset.view === "timeline"));
            }
        }
    });
}

// Health polling
async function refreshHealth() {
    const apiDot = document.querySelector(".system-status .status-item:nth-child(1) .status-dot");
    const llmDot = document.querySelector(".system-status .status-item:nth-child(2) .status-dot");
    const apiLabel = document.querySelector(".system-status .status-item:nth-child(1) .status-label");
    const llmLabel = document.querySelector(".system-status .status-item:nth-child(2) .status-label");
    try {
        const res = await fetch(`${API_BASE}/health`);
        const data = await res.json();
        const apiOk = data.status === "healthy" && data.chroma_loaded;
        const llmOk = data.embedder_loaded;
        apiDot.classList.toggle("green", apiOk);
        apiDot.classList.toggle("red", !apiOk);
        apiLabel.textContent = `API: ${apiOk ? "Online" : "Down"} (${data.memories || 0})`;
        llmDot.classList.toggle("green", llmOk);
        llmDot.classList.toggle("red", !llmOk);
        llmLabel.textContent = `LLM: ${llmOk ? "Ready" : "Loading"}`;
    } catch {
        apiDot.classList.remove("green");
        apiDot.classList.add("red");
        apiLabel.textContent = "API: Offline";
    }
}

// Timeline
async function fetchTimeline() {
    try {
        const response = await fetch(`${API_BASE}/memories?limit=100`);
        if (!response.ok) throw new Error("API offline");
        const data = await response.json();
        const items = data.results || [];
        memoriesById = {};
        items.forEach((it) => (memoriesById[it.id] = it));
        renderTimeline(items);
    } catch (err) {
        console.error("Fetch error:", err);
    }
}

function escapeHtml(s) {
    return String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function renderMarkdown(text) {
    const parts = text.split(/(```[\w]*\n?[\s\S]*?```)/g);
    return parts.map((part, i) => {
        if (i % 2 === 1) {
            const code = part.replace(/^```[\w]*\n?/, "").replace(/```$/, "");
            return `<pre><code>${escapeHtml(code)}</code></pre>`;
        }
        return escapeHtml(part)
            .replace(/`([^`\n]+)`/g, "<code>$1</code>")
            .replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>")
            .replace(/^#{1,3} (.+)$/gm, "<strong>$1</strong>")
            .replace(/\n/g, "<br>");
    }).join("");
}

function renderTimeline(items) {
    if (items.length === 0) {
        timelineList.innerHTML = `<div class="timeline-empty"><p>No memories recorded yet. Start typing in your terminal!</p></div>`;
        return;
    }

    timelineList.innerHTML = items
        .map((item) => {
            const md = item.metadata || {};
            const ts = md.timestamp ? new Date(md.timestamp).toLocaleString() : "—";
            const exit = md.exit_code;
            const failed = exit !== 0 && exit !== undefined && exit !== null;
            const modality = md.modality || "text";
            const screenshot = md.screenshot_path
                ? `<div class="item-meta"><span>📸 Screenshot captured</span></div>`
                : "";
            const transcript = md.audio_transcript
                ? `<div class="item-command mono">🎙 ${escapeHtml(md.audio_transcript)}</div>`
                : "";
            return `
        <div class="timeline-item" data-id="${item.id}">
            <div class="item-meta">
                <span>${escapeHtml(ts)}</span>
                <span>${escapeHtml(md.cwd || modality)}</span>
            </div>
            <div class="item-command mono">$ ${escapeHtml(md.command || item.command)}</div>
            ${transcript}
            ${screenshot}
            <div class="item-status">
                <span class="status-dot ${failed ? "red" : "green"}"></span>
                <span>${exit === undefined ? modality : `Exit ${exit}`}</span>
                ${failed ? `<button class="btn btn-primary btn-sm" data-fixit="${item.id}">⚡ Fix-It</button>` : ""}
            </div>
        </div>`;
        })
        .join("");

    timelineList.querySelectorAll("[data-fixit]").forEach((btn) => {
        btn.addEventListener("click", () => triggerFixIt(btn.dataset.fixit));
    });
}

// Search
function setupSearch() {
    searchInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            const q = searchInput.value.trim();
            if (q) performSearch(q);
        }
    });
    document.getElementById("btn-search-trigger").addEventListener("click", () => {
        switchView("search");
        navItems.forEach((n) => n.classList.toggle("active", n.dataset.view === "search"));
    });
}

async function performSearch(query) {
    searchResultsList.innerHTML = "<div class='mono'>Searching memories...</div>";
    try {
        const response = await fetch(`${API_BASE}/search`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, top_k: 5 }),
        });
        const data = await response.json();
        renderSearchResults(data.results, data.query_time_ms);
    } catch (err) {
        searchResultsList.innerHTML = `<div class='error'>Search failed: ${escapeHtml(err.message)}</div>`;
    }
}

function renderSearchResults(results, queryTimeMs) {
    if (!results || results.length === 0) {
        searchResultsList.innerHTML = "<div class='mono'>No results found.</div>";
        return;
    }
    const header = `<div class="item-meta"><span>${results.length} results · ${queryTimeMs ?? 0}ms</span></div>`;
    searchResultsList.innerHTML =
        header +
        results
            .map((res, index) => {
                const md = res.metadata || {};
                const ts = md.timestamp ? new Date(md.timestamp).toLocaleString() : "—";
                const exit = md.exit_code;
                const failed = exit !== 0 && exit !== undefined && exit !== null;
                memoriesById[res.id] = { id: res.id, command: res.command, metadata: md };
                return `
            <div class="result-card" style="animation-delay: ${index * 80}ms">
                <div class="item-meta">
                    <span>RRF: ${(res.score || 0).toFixed(4)}</span>
                    <span>${escapeHtml(ts)}</span>
                </div>
                <div class="item-command mono">$ ${escapeHtml(md.command || res.command)}</div>
                <div class="item-meta mt-2">
                    <span>${escapeHtml(md.cwd || "")}</span>
                    ${failed ? `<button class="btn btn-primary btn-sm" data-fixit="${res.id}">⚡ Fix-It</button>` : ""}
                </div>
            </div>`;
            })
            .join("");

    searchResultsList.querySelectorAll("[data-fixit]").forEach((btn) => {
        btn.addEventListener("click", () => triggerFixIt(btn.dataset.fixit));
    });
}

// Fix-It (SSE)
async function triggerFixIt(memId) {
    const mem = memoriesById[memId];
    if (!mem) {
        alert("Memory not loaded.");
        return;
    }
    const md = mem.metadata || {};
    fixitModal.classList.remove("hidden");
    fixitResponseEl.textContent = "";
    fixitBuffer = "";
    fixitLoaderEl.classList.remove("hidden");
    fixitLoaderEl.textContent = "Analyzing...";

    const payload = {
        command: md.command || mem.command,
        exit_code: md.exit_code ?? 1,
        error_output: md.image_description || md.audio_transcript || "",
        cwd: md.cwd || "",
    };

    try {
        const res = await fetch(`${API_BASE}/fixit/stream`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        if (!res.ok || !res.body) {
            fixitLoaderEl.classList.add("hidden");
            fixitResponseEl.textContent = `Fix-It failed: HTTP ${res.status}`;
            return;
        }
        fixitLoaderEl.classList.add("hidden");

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });
            const events = buffer.split("\n\n");
            buffer = events.pop() || "";
            for (const evt of events) {
                const line = evt.trim();
                if (!line.startsWith("data:")) continue;
                const json = line.slice(5).trim();
                try {
                    const obj = JSON.parse(json);
                    if (obj.token) {
                        fixitBuffer += obj.token;
                        fixitResponseEl.textContent = fixitBuffer;
                    }
                    if (obj.done) {
                        fixitResponseEl.innerHTML = renderMarkdown(fixitBuffer);
                        return;
                    }
                } catch {
                    // skip bad chunk
                }
            }
        }
    } catch (err) {
        fixitLoaderEl.classList.add("hidden");
        fixitResponseEl.textContent = `Fix-It error: ${err.message}`;
    }
}

// Settings
function setupSettings() {
    const purgeBtn = document.getElementById("btn-purge");
    if (!purgeBtn) return;
    purgeBtn.addEventListener("click", async () => {
        if (!confirm("Wipe ALL memories? This cannot be undone.")) return;
        try {
            const r = await fetch(`${API_BASE}/settings/purge`, { method: "DELETE" });
            const data = await r.json();
            alert(data.message || data.status || "Purged.");
            fetchTimeline();
        } catch (err) {
            alert(`Purge failed: ${err.message}`);
        }
    });
}

// Modal
function setupModal() {
    const closeBtn = document.querySelector(".modal-close");
    closeBtn.onclick = () => fixitModal.classList.add("hidden");
    fixitModal.addEventListener("click", (e) => {
        if (e.target === fixitModal) fixitModal.classList.add("hidden");
    });

    const copyBtn = document.createElement("button");
    copyBtn.className = "btn btn-sm";
    copyBtn.textContent = "Copy";
    copyBtn.style.cssText = "margin-left:8px;padding:4px 12px;";
    copyBtn.addEventListener("click", () => {
        navigator.clipboard.writeText(fixitBuffer).then(() => {
            copyBtn.textContent = "✓ Copied";
            setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
        });
    });
    closeBtn.parentNode.insertBefore(copyBtn, closeBtn.nextSibling);
}
