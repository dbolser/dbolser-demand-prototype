// --- 1. Configuration ---
const API_BASE_URL = "http://127.0.0.1:8000";

// --- 2. Event Listeners ---
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('btn-add').addEventListener('click', addNewInput);
    document.getElementById('btn-search').addEventListener('click', performSearch);

    document.getElementById('results-body').addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('btn-view')) {
            const id = e.target.getAttribute('data-id');
            fetchDetails(id);
        }
    });
});

// --- 3. Logic Functions ---

function addNewInput() {
    const container = document.getElementById('input-container');
    const currentCount = container.querySelectorAll('.input-group').length + 1;

    const div = document.createElement('div');
    div.className = 'input-group';
    
    const label = document.createElement('label');
    label.className = 'input-label';
    label.textContent = `Summary ${currentCount}`;
    
    const textarea = document.createElement('textarea');
    textarea.className = 'search-term';
    textarea.placeholder = 'Enter description details...';
    
    div.appendChild(label);
    div.appendChild(textarea);
    container.appendChild(div);
}

async function performSearch() {
    const inputs = document.querySelectorAll('textarea.search-term');
    const terms = Array.from(inputs).map(input => input.value).filter(val => val.trim() !== "");

    if(terms.length === 0) {
        alert("Please enter at least one description.");
        return;
    }

    const tbody = document.getElementById('results-body');
    // Note: Updated colspan to 7 to match new column count
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;">Loading data from server...</td></tr>`;

    try {
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ terms: terms })
        });

        if (!response.ok) throw new Error(`Server error: ${response.status}`);

        const data = await response.json();
        renderTable(data);

    } catch (error) {
        console.error("Search failed:", error);
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:red;">Error connecting to server. Is it running?</td></tr>`;
    }
}

function renderTable(data) {
    const tbody = document.getElementById('results-body');
    tbody.innerHTML = ''; 

    if (data.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;">No results found.</td></tr>`;
        return;
    }

    data.forEach(item => {
        const tr = document.createElement('tr');
        // UPDATED: Added columns for Stage and Funder
        tr.innerHTML = `
            <td>${item.score}</td>
            <td><strong>${item.title}</strong></td>
            <td>${item.stage}</td>
            <td>${item.funder}</td>
            <td>${item.closingDate}</td>
            <td>${item.value}</td>
            <td>
                <button class="btn-view" data-id="${item.id}">View Details</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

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
    // UPDATED: Added Stage and Funder to details view as well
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