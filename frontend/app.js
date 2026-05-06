// Ghost-Coder Dashboard Logic
const API_BASE = window.location.origin;

// State
let currentView = "timeline";
let memories = [];

// DOM Elements
const views = {
    timeline: document.getElementById("view-timeline"),
    search: document.getElementById("view-search"),
    settings: document.getElementById("view-settings")
};

const navItems = document.querySelectorAll(".nav-links li");
const viewTitle = document.getElementById("view-title");
const timelineList = document.getElementById("timeline-list");
const searchInput = document.getElementById("search-input");
const searchResultsList = document.getElementById("search-results-list");

// Initialize
document.addEventListener("DOMContentLoaded", () => {
    setupNavigation();
    setupSearch();
    fetchTimeline();
    
    // Auto-refresh timeline every 5s
    setInterval(fetchTimeline, 5000);
});

// Navigation Handling
function setupNavigation() {
    navItems.forEach(item => {
        item.addEventListener("click", () => {
            const view = item.getAttribute("data-view");
            switchView(view);
            
            navItems.forEach(n => n.classList.remove("active"));
            item.classList.add("active");
        });
    });
}

function switchView(viewName) {
    currentView = viewName;
    Object.keys(views).forEach(v => {
        views[v].classList.add("hidden");
    });
    views[viewName].classList.remove("hidden");
    
    const titles = {
        timeline: "Terminal Timeline",
        search: "Semantic Search",
        settings: "System Settings"
    };
    viewTitle.textContent = titles[viewName];
}

// Data Fetching
async function fetchTimeline() {
    try {
        const response = await fetch(`${API_BASE}/memories`); // TODO: Implement this endpoint in main.py
        if (!response.ok) throw new Error("API Offline");
        const data = await response.json();
        renderTimeline(data.results || []);
    } catch (err) {
        console.error("Fetch error:", err);
    }
}

function renderTimeline(items) {
    if (items.length === 0) return;
    
    timelineList.innerHTML = items.map(item => `
        <div class="timeline-item">
            <div class="item-meta">
                <span>${new Date(item.metadata.timestamp).toLocaleString()}</span>
                <span>${item.metadata.cwd}</span>
            </div>
            <div class="item-command mono">
                $ ${item.command}
            </div>
            <div class="item-status">
                <span class="status-dot ${item.metadata.exit_code === 0 ? 'green' : 'red'}"></span>
                <span>Exit Code: ${item.metadata.exit_code}</span>
            </div>
            ${item.metadata.exit_code !== 0 ? `<button class="btn btn-primary btn-sm" onclick="triggerFixIt('${item.id}')">⚡ Fix-It</button>` : ''}
        </div>
    `).join('');
}

// Search Logic
function setupSearch() {
    searchInput.addEventListener("keypress", async (e) => {
        if (e.key === "Enter") {
            const query = searchInput.value.trim();
            if (!query) return;
            
            performSearch(query);
        }
    });

    document.getElementById("btn-search-trigger").addEventListener("click", () => {
        switchView("search");
        searchInput.focus();
    });
}

async function performSearch(query) {
    searchResultsList.innerHTML = "<div class='mono'>Searching memories...</div>";
    
    try {
        const response = await fetch(`${API_BASE}/search`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, top_k: 5 })
        });
        const data = await response.json();
        renderSearchResults(data.results);
    } catch (err) {
        searchResultsList.innerHTML = `<div class='error'>Search failed: ${err.message}</div>`;
    }
}

function renderSearchResults(results) {
    if (!results || results.length === 0) {
        searchResultsList.innerHTML = "<div class='mono'>No results found.</div>";
        return;
    }

    searchResultsList.innerHTML = results.map((res, index) => `
        <div class="result-card" style="animation-delay: ${index * 100}ms">
            <div class="item-meta">
                <span>Relevance: ${(res.score * 100).toFixed(1)}%</span>
                <span>${new Date(res.metadata.timestamp).toLocaleDateString()}</span>
            </div>
            <div class="item-command mono">
                $ ${res.command}
            </div>
            <div class="item-meta mt-2">
                <span>${res.metadata.cwd}</span>
            </div>
        </div>
    `).join('');
}

// Fix-It Integration (Placeholder)
function triggerFixIt(memId) {
    const modal = document.getElementById("modal-fixit");
    modal.classList.remove("hidden");
    // TODO: Connect to SSE /fixit/stream
    document.getElementById("fixit-response").textContent = "Ghost-Coder is analyzing your error...";
}

document.querySelector(".modal-close").onclick = () => {
    document.getElementById("modal-fixit").classList.add("hidden");
};
