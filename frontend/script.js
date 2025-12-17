// --- 1. Configuration ---
const API_BASE_URL = "http://127.0.0.1:8000";

// --- 2. Event Listeners ---
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('btn-add').addEventListener('click', addNewInput);
    document.getElementById('btn-search').addEventListener('click', performSearch);

    // Event Delegation for table view buttons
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
    const div = document.createElement('div');
    div.className = 'input-group';
    
    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'search-term';
    input.placeholder = 'Enter keyword...';
    
    div.appendChild(input);
    container.appendChild(div);
}

async function performSearch() {
    // 1. Collect inputs
    const inputs = document.querySelectorAll('.search-term');
    const terms = Array.from(inputs).map(input => input.value).filter(val => val.trim() !== "");

    if(terms.length === 0) {
        alert("Please enter at least one search term.");
        return;
    }

    // 2. Show loading state
    const tbody = document.getElementById('results-body');
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;">Loading data from server...</td></tr>`;

    try {
        // 3. Send POST request to FastAPI
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ terms: terms })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        renderTable(data);

    } catch (error) {
        console.error("Search failed:", error);
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:red;">Error connecting to server. Is it running?</td></tr>`;
    }
}

function renderTable(data) {
    const tbody = document.getElementById('results-body');
    tbody.innerHTML = ''; 

    if (data.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;">No results found.</td></tr>`;
        return;
    }

    data.forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${item.score}</td>
            <td><strong>${item.title}</strong></td>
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
        // 1. Send GET request to FastAPI
        const response = await fetch(`${API_BASE_URL}/details/${id}`);

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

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
            <div class="detail-row"><span class="detail-label">Contract Value:</span> <span>${item.value}</span></div>
            <div class="detail-row"><span class="detail-label">Closing Date:</span> <span>${item.closingDate}</span></div>
            <div class="detail-row"><span class="detail-label">Department:</span> <span>${item.department}</span></div>
            <div class="detail-row"><span class="detail-label">Owner:</span> <span>${item.owner}</span></div>
            <div class="detail-row"><span class="detail-label">Full Description:</span> <p>${item.description}</p></div>
        </div>
    `;
}