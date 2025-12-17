// --- 1. Configuration ---
const API_BASE_URL = "http://127.0.0.1:8000";
let groupCounter = 0;

// --- 2. Event Listeners ---
document.addEventListener('DOMContentLoaded', () => {
    addGroup();

    document.getElementById('btn-add-group').addEventListener('click', addGroup);
    document.getElementById('btn-search').addEventListener('click', performSearch);
    document.getElementById('btn-report').addEventListener('click', generateReport);

    document.getElementById('results-wrapper').addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('btn-view')) {
            const id = e.target.getAttribute('data-id');
            fetchDetails(id);
        }
    });
});

// --- 3. UI Logic: Groups (Unchanged) ---
function addGroup() {
    groupCounter++;
    const container = document.getElementById('groups-container');
    const groupCard = document.createElement('div');
    groupCard.className = 'group-card';
    groupCard.setAttribute('data-group-id', `group-${groupCounter}`);
    
    const header = document.createElement('div');
    header.className = 'group-header';
    header.innerHTML = `
        <span class="group-title">Group ${groupCounter}</span>
        <button class="btn-add-text" onclick="addInputToGroup(this)">+ Text</button>
    `;
    
    const inputsContainer = document.createElement('div');
    inputsContainer.className = 'group-inputs';
    inputsContainer.appendChild(createInputDiv());

    groupCard.appendChild(header);
    groupCard.appendChild(inputsContainer);
    container.appendChild(groupCard);
}

function addInputToGroup(btn) {
    const groupCard = btn.closest('.group-card');
    const inputsContainer = groupCard.querySelector('.group-inputs');
    inputsContainer.appendChild(createInputDiv());
}

function createInputDiv() {
    const div = document.createElement('div');
    div.className = 'input-wrapper';
    const textarea = document.createElement('textarea');
    textarea.className = 'search-term';
    textarea.placeholder = 'Enter description...';
    div.appendChild(textarea);
    return div;
}

// --- 4. Search Logic (Unchanged) ---
async function performSearch() {
    const groupCards = document.querySelectorAll('.group-card');
    const payload = [];

    groupCards.forEach(card => {
        const groupId = card.getAttribute('data-group-id');
        const inputs = card.querySelectorAll('textarea.search-term');
        const terms = Array.from(inputs).map(i => i.value).filter(v => v.trim() !== "");
        if (terms.length > 0) payload.push({ groupId: groupId, terms: terms });
    });

    if(payload.length === 0) {
        alert("Please enter details in at least one group.");
        return;
    }

    const wrapper = document.getElementById('results-wrapper');
    wrapper.innerHTML = `<p class="empty-state">Loading results...</p>`;

    try {
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ groups: payload })
        });
        if (!response.ok) throw new Error(`Server error: ${response.status}`);
        const data = await response.json();
        renderResultTables(data);
    } catch (error) {
        console.error("Search failed:", error);
        wrapper.innerHTML = `<p style="color:red;">Error connecting to server.</p>`;
    }
}

// --- 5. Rendering Tables (Unchanged) ---
function renderResultTables(groupsData) {
    const wrapper = document.getElementById('results-wrapper');
    wrapper.innerHTML = ''; 

    if (groupsData.length === 0) {
        wrapper.innerHTML = `<p class="empty-state">No results found.</p>`;
        return;
    }

    groupsData.forEach(group => {
        const card = document.createElement('div');
        card.className = 'result-table-card';
        const title = group.groupId.replace('-', ' ').toUpperCase();

        const html = `
            <div class="table-title-row">
                <span style="font-weight:bold; color:#333;">${title}</span>
                <span style="font-weight:bold; color:green; background:#e8f5e9; padding:4px 8px; border-radius:4px;">
                    Total Score: ${group.groupScore}
                </span>
            </div>
            <div class="table-scroll-area">
                <table>
                    <thead>
                        <tr>
                            <th>Score</th>
                            <th>Title</th>
                            <th>Stage</th>
                            <th>Funder</th>
                            <th>Actions</th>
                            <th style="text-align:center;">Include</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${group.results.map(item => `
                            <tr>
                                <td>${item.score}</td>
                                <td><strong>${item.title}</strong></td>
                                <td>${item.stage}</td>
                                <td>${item.funder}</td>
                                <td><button class="btn-view" data-id="${item.id}">View</button></td>
                                <td style="text-align:center;">
                                    <input type="checkbox" class="report-check" value="${item.id}">
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
        card.innerHTML = html;
        wrapper.appendChild(card);
    });
}

// --- 6. UPDATED: Report Generation Logic ---

async function generateReport() {
    // 1. Find all checked boxes
    const checkedBoxes = document.querySelectorAll('.report-check:checked');

    
    if (checkedBoxes.length === 0) {
        alert("No items selected. Please check the 'Include' box for items you want in the report.");
        return;
    }

    // 2. Gather IDs and convert to Integers
    const selectedIds = Array.from(checkedBoxes).map(box => parseInt(box.value));
    
    // 3. Update Details View to show Loading
    const detailsContainer = document.getElementById('details-container');
    detailsContainer.innerHTML = '<p class="empty-state">Generating report...</p>';

    try {
        // 4. Send IDs to Backend
        const response = await fetch(`${API_BASE_URL}/report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ selectedIds: selectedIds })
        });

        if (!response.ok) throw new Error(`Server error: ${response.status}`);

        const reportData = await response.json();
        
        // 5. Render Report in Column 3
        renderReportView(reportData);

    } catch (error) {
        console.error("Report generation failed:", error);
        detailsContainer.innerHTML = `<p style="color:red;">Error generating report.</p>`;
    }
}

function renderReportView(data) {
    const container = document.getElementById('details-container');
    
    let html = `
        <div style="padding-bottom: 20px; border-bottom: 2px solid #eee; margin-bottom: 20px;">
            <h2 style="color: #17a2b8; margin-bottom:5px;">${data.reportTitle}</h2>
            <p><strong>Total Items:</strong> ${data.count}</p>
        </div>
    `;

    // Loop through report items and stack them
    data.items.forEach(item => {
        html += `
            <div class="report-item-card">
                <h4 style="margin:0 0 10px 0; color:#333;">${item.title}</h4>
                <div class="detail-row"><span class="detail-label">ID:</span> <span>${item.id}</span></div>
                <div class="detail-row"><span class="detail-label">Score:</span> <span>${item.score}</span></div>
                <div class="detail-row"><span class="detail-label">Value:</span> <span>${item.value}</span></div>
                <div class="detail-row"><span class="detail-label">Funder:</span> <span>${item.funder}</span></div>
                <div style="margin-top:10px; font-size:0.9rem; color:#666;">
                   ${item.description}
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// --- 7. Single Item Details Logic (Unchanged) ---

async function fetchDetails(id) {
    const container = document.getElementById('details-container');
    container.innerHTML = '<p class="empty-state">Loading details...</p>';

    try {
        const response = await fetch(`${API_BASE_URL}/details/${id}`);
        if (!response.ok) throw new Error(`Server error: ${response.status}`);
        const item = await response.json();
        renderDetails(item);
    } catch (error) {
        console.error("Details fetch failed:", error);
        container.innerHTML = `<p style="color:red;">Error fetching details.</p>`;
    }
}

function renderDetails(item) {
    const container = document.getElementById('details-container');
    container.innerHTML = `
        <div class="detail-card">
            <h3>${item.title}</h3>
            <hr>
            <div class="detail-row"><span class="detail-label">Project ID:</span> <span>${item.id}</span></div>
            <div class="detail-row"><span class="detail-label">Match Score:</span> <span style="color: green; font-weight:bold;">${item.score}</span></div>
            <div class="detail-row"><span class="detail-label">Stage:</span> <span>${item.stage}</span></div>
            <div class="detail-row"><span class="detail-label">Funder:</span> <span>${item.funder}</span></div>
            <div class="detail-row"><span class="detail-label">Contract Value:</span> <span>${item.value}</span></div>
            <div class="detail-row"><span class="detail-label">Closing Date:</span> <span>${item.closingDate}</span></div>
            <div class="detail-row"><span class="detail-label">Department:</span> <span>${item.department}</span></div>
            <div class="detail-row"><span class="detail-label">Owner:</span> <span>${item.owner}</span></div>
            <div class="detail-row"><span class="detail-label">Full Description:</span> <p>${item.description}</p></div>
        </div>
    `;
}