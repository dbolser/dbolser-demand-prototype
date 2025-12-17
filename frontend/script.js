// --- 1. Configuration ---
const API_BASE_URL = "http://127.0.0.1:8000";
let groupCounter = 0;

// --- 2. Event Listeners ---
document.addEventListener('DOMContentLoaded', () => {
    // Add initial group
    addGroup();

    document.getElementById('btn-add-group').addEventListener('click', addGroup);
    document.getElementById('btn-search').addEventListener('click', performSearch);

    // Event Delegation for View Details (since tables are dynamic)
    document.getElementById('results-wrapper').addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('btn-view')) {
            const id = e.target.getAttribute('data-id');
            fetchDetails(id);
        }
    });
});

// --- 3. UI Logic: Groups ---

function addGroup() {
    groupCounter++;
    const container = document.getElementById('groups-container');
    
    // Create Group Card
    const groupCard = document.createElement('div');
    groupCard.className = 'group-card';
    groupCard.setAttribute('data-group-id', `group-${groupCounter}`);
    
    // Header (Title + Add Text Button)
    const header = document.createElement('div');
    header.className = 'group-header';
    header.innerHTML = `
        <span class="group-title">Group ${groupCounter}</span>
        <button class="btn-add-text" onclick="addInputToGroup(this)">+ Text</button>
    `;
    
    // Container for inputs
    const inputsContainer = document.createElement('div');
    inputsContainer.className = 'group-inputs';
    
    // Add first input automatically
    const firstInputDiv = createInputDiv();
    inputsContainer.appendChild(firstInputDiv);

    groupCard.appendChild(header);
    groupCard.appendChild(inputsContainer);
    container.appendChild(groupCard);
}

function addInputToGroup(btn) {
    // Find the inputs container within this group card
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

// --- 4. Search Logic ---

async function performSearch() {
    // 1. Collect Data grouped by Card
    const groupCards = document.querySelectorAll('.group-card');
    const payload = [];

    groupCards.forEach(card => {
        const groupId = card.getAttribute('data-group-id');
        const inputs = card.querySelectorAll('textarea.search-term');
        const terms = Array.from(inputs)
                           .map(input => input.value)
                           .filter(val => val.trim() !== "");
        
        // Only send groups that have at least one term
        if (terms.length > 0) {
            payload.push({
                groupId: groupId,
                terms: terms
            });
        }
    });

    if(payload.length === 0) {
        alert("Please enter details in at least one group.");
        return;
    }

    // 2. UI Loading State
    const wrapper = document.getElementById('results-wrapper');
    wrapper.innerHTML = `<p class="empty-state">Loading results...</p>`;

    try {
        // 3. API Call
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

// --- 5. Rendering Logic ---

function renderResultTables(groupsData) {
    const wrapper = document.getElementById('results-wrapper');
    wrapper.innerHTML = ''; // Clear loading

    if (groupsData.length === 0) {
        wrapper.innerHTML = `<p class="empty-state">No results found.</p>`;
        return;
    }

    // Loop through each group result and create a table card
    groupsData.forEach(group => {
        const card = document.createElement('div');
        card.className = 'result-table-card';

        // Find the friendly name (e.g., "Group 1") based on ID? 
        // For now, we just use the ID or construct a display title
        // Since we passed "group-1" as ID, we can format it nicely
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
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${group.results.map(item => `
                            <tr>
                                <td>${item.score}</td>
                                <td><strong>${item.title}</strong></td>
                                <td>${item.stage}</td>
                                <td>${item.funder}</td>
                                <td>
                                    <button class="btn-view" data-id="${item.id}">View</button>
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

// --- 6. Details Logic (Unchanged) ---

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