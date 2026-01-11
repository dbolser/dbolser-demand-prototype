// --- 1. Configuration ---
const API_BASE_URL = "http://127.0.0.1:8000/api";
//const API_BASE_URL = "/api";
let groupCounter = 0;
let searchType = 'patent'; // Default to patent

// --- 2. Event Listeners ---
document.addEventListener('DOMContentLoaded', () => {
    addGroup();
    fetchDatasources();

    document.getElementById('btn-add-group').addEventListener('click', addGroup);
    document.getElementById('btn-search').addEventListener('click', performSearch);
    document.getElementById('btn-report').addEventListener('click', generateReport);

    // Search type selector event listeners
    document.getElementById('btn-type-patent').addEventListener('click', function() {
        setSearchType('patent');
    });
    document.getElementById('btn-type-invention').addEventListener('click', function() {
        setSearchType('invention');
    });

    document.getElementById('results-wrapper').addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('btn-view')) {
            const id = e.target.getAttribute('data-id');
            const table = e.target.getAttribute('data-table');
            fetchDetails(id, table);
        }
    });
});

function setSearchType(type) {
    searchType = type;
    document.querySelectorAll('.btn-type').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-type="${type}"]`).classList.add('active');
}

// --- 3. UI Logic: Groups ---
function addGroup() {
    groupCounter++;
    const container = document.getElementById('groups-container');
    const groupCard = document.createElement('div');
    groupCard.className = 'group-card';
    groupCard.setAttribute('data-group-id', `invention-${groupCounter}`);

    const header = document.createElement('div');
    header.className = 'group-header';
    header.innerHTML = `
        <span class="group-title">Invention ${groupCounter}</span>
    `;

    const inputsContainer = document.createElement('div');
    inputsContainer.className = 'group-inputs';
    inputsContainer.appendChild(createInputDiv());

    groupCard.appendChild(header);
    groupCard.appendChild(inputsContainer);
    container.appendChild(groupCard);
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
    const groupCards = document.querySelectorAll('.group-card');
    const payload = [];

    groupCards.forEach(card => {
        const groupId = card.getAttribute('data-group-id');
        const textarea = card.querySelector('textarea.search-term');
        const text = textarea.value.trim();
        if (text !== "") payload.push({ groupId: groupId, text: text });
    });

    if(payload.length === 0) {
        alert("Please enter details in at least one group.");
        return;
    }

    // Collect selected datasources
    const selectedDatasources = getSelectedDatasources();

    const wrapper = document.getElementById('results-wrapper');
    wrapper.innerHTML = `<p class="empty-state">Loading results...</p>`;

    try {
        const response = await fetch(`${API_BASE_URL}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                groups: payload,
                searchType: searchType,
                datasources: selectedDatasources
            })
        });
        if (!response.ok) throw new Error(`Server error: ${response.status}`);
        const data = await response.json();
        renderResultTables(data);
    } catch (error) {
        console.error("Search failed:", error);
        wrapper.innerHTML = `<p style="color:red;">Error connecting to server.</p>`;
    }
}

function getSelectedDatasources() {
    const checkboxes = document.querySelectorAll('.datasource-checkbox:checked');
    return Array.from(checkboxes).map(cb => cb.value);
}

// --- 5. Rendering Tables ---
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
        const title = group.groupId.replace('-', ' ').toUpperCase() + " : " + group.groupTitle;
        const abstract = group.groupAbstract;

        // Group results by datasource (tablecode)
        const resultsByDatasource = {};
        group.results.forEach(item => {
            if (!resultsByDatasource[item.tablename]) {
                resultsByDatasource[item.tablename] = [];
            }
            resultsByDatasource[item.tablename].push(item);
        });

        // Build table rows with datasource headings
        let tableRows = '';
        Object.keys(resultsByDatasource).forEach(datasource => {
            // Add datasource heading row
            tableRows += `
                <tr class="datasource-heading">
                    <td colspan="8" style="background:#f5f5f5; font-weight:bold; padding:12px 8px; color:#555; border-top:2px solid #ddd;">
                        ${datasource}
                    </td>
                </tr>
            `;
            // Add data rows for this datasource
            resultsByDatasource[datasource].forEach(item => {
                tableRows += `
                    <tr>
                        <td>${item.score.toFixed(2)}</td>
                        <td><strong>${item.title}</strong></td>
                        <td>${item.stage}</td>
                        <td>${item.funder}</td>
                        <td>${item.value}</td>
                        <td>${item.closingDate}</td>
                        <td><button class="btn-view" data-id="${item.id}" data-table="${item.table}">View</button></td>
                        <td style="text-align:center;">
                            <input type="checkbox" class="report-check" value="${item.id}" data-table="${item.table}">
                        </td>
                    </tr>
                `;
            });
        });

        const html = `
            <div class="table-title-row">
                <span style="font-weight:bold; color:#333;">${title}</span>
                <span style="font-weight:bold; color:green; background:#e8f5e9; padding:4px 8px; border-radius:4px;">
                    Total Score: ${group.groupScore.toFixed(2)}
                </span>
            </div>
            <div class="table-title-row">
            <span style="color:#333;">${abstract}</span>
            </div>
            <div class="table-scroll-area">
                <table>
                    <thead>
                        <tr>
                            <th>Score</th>
                            <th>Title</th>
                            <th>Stage</th>
                            <th>Funder</th>
                            <th>Contract Value</th>
                            <th>Closing Date</th>
                            <th>Actions</th>
                            <th style="text-align:center;">Include</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${tableRows}
                    </tbody>
                </table>
            </div>
        `;
        card.innerHTML = html;
        wrapper.appendChild(card);
    });
}

// --- 6. Report Generation Logic ---

async function generateReport() {
    const checkedBoxes = document.querySelectorAll('.report-check:checked');

    if (checkedBoxes.length === 0) {
        alert("No items selected.");
        return;
    }

    const selectedItems = Array.from(checkedBoxes).map(box => ({
        id: parseInt(box.value),
        table: box.getAttribute('data-table')
    }));

    const detailsContainer = document.getElementById('details-container');
    detailsContainer.innerHTML = '<p class="empty-state">Generating report...</p>';

    try {
        const response = await fetch(`${API_BASE_URL}/report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ selectedItems: selectedItems })
        });

        if (!response.ok) throw new Error(`Server error: ${response.status}`);

        const reportData = await response.json();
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
            <h2 style="margin-bottom:5px;">${data.reportTitle}</h2>
            <p><strong>Total Items Selected:</strong> ${data.count}</p>
        </div>

        <div class="report-list-container">
            <h4 style="color:#555; margin-bottom:10px;">Selected Items:</h4>
            <ul style="list-style-type: none; padding: 0;">
    `;

    // Loop through items and list them
    data.items.forEach(item => {
        html += `
            <li style="padding: 8px; border-bottom: 1px solid #eee; font-family: monospace; font-size: 1.1rem;">
                ID: <strong>${item.id}</strong> | Table: <strong>${item.table}</strong>
            </li>
        `;
    });

    html += `
            </ul>
        </div>
    `;

    container.innerHTML = html;
}

// --- 7. Details Logic ---
async function fetchDetails(id, table) {
    const container = document.getElementById('details-container');
    container.innerHTML = '<p class="empty-state">Loading details...</p>';

    try {
        const response = await fetch(`${API_BASE_URL}/details/${id}/${table}`);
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
            <div class="detail-row"><span class="detail-label">Record UUID:</span> <span>${item.uuid}</span></div>
            <div class="detail-row"><span class="detail-label">Stage:</span> <span>${item.stage}</span></div>
            <div class="detail-row"><span class="detail-label">Funder:</span> <span>${item.funder}</span></div>
            <div class="detail-row"><span class="detail-label">Contract Value:</span> <span>${item.value}</span></div>
            <div class="detail-row"><span class="detail-label">Closing Date:</span> <span>${item.closingdate}</span></div>
            <div class="detail-row"><span class="detail-label">Link:</span> <span>${item.link}</span></div>
            <div class="detail-row"><span class="detail-label">Contact:</span> <span>${item.contact}</span></div>
            <div class="detail-row"><span class="detail-label">Email:</span> <span>${item.email}</span></div>
            <div class="detail-row"><span class="detail-label">Phone:</span> <span>${item.phone}</span></div>
            <div class="detail-row"><span class="detail-label">Full Description:</span> <p>${item.description}</p></div>
        </div>
    `;
}

// --- 8. Datasources Logic ---
async function fetchDatasources() {
    const container = document.getElementById('datasource-checkboxes');

    try {
        const response = await fetch(`${API_BASE_URL}/datasources`);
        if (!response.ok) throw new Error(`Server error: ${response.status}`);
        const datasources = await response.json();
        renderDatasources(datasources);
    } catch (error) {
        console.error("Failed to fetch datasources:", error);
        container.innerHTML = `<p style="color:red;">Error loading datasources.</p>`;
    }
}

function renderDatasources(datasources) {
    const container = document.getElementById('datasource-checkboxes');
    container.innerHTML = '';

    datasources.forEach(source => {
        const checkboxWrapper = document.createElement('div');
        checkboxWrapper.className = 'datasource-item';

        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.id = `datasource-${source.id}`;
        checkbox.value = source.id;
        checkbox.checked = source.enabled;
        checkbox.className = 'datasource-checkbox';

        const label = document.createElement('label');
        label.htmlFor = `datasource-${source.id}`;
        label.textContent = source.name;

        checkboxWrapper.appendChild(checkbox);
        checkboxWrapper.appendChild(label);
        container.appendChild(checkboxWrapper);
    });
}