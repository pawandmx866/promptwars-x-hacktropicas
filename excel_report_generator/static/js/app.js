/**
 * AutoSheet Intelligence — Main App Controller (Multi-Organization Support)
 */

document.addEventListener('DOMContentLoaded', () => {
    let allPresets = [];
    let currentData = null;
    let tablePage = 1;
    const pageSize = 15;
    let filteredRecords = [];

    let timeChartInstance = null;
    let breakdownChartInstance = null;

    const presetCardsContainer = document.getElementById('presetCardsContainer');
    const categoryTabs = document.getElementById('categoryTabs');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const processingLoader = document.getElementById('processingLoader');
    const loaderText = document.getElementById('loaderText');
    const resultsContainer = document.getElementById('resultsContainer');

    const btnDownloadExcel = document.getElementById('btnDownloadExcel');
    const btnDownloadReport = document.getElementById('btnDownloadReport');

    const btnToggleAuditDrawer = document.getElementById('btnToggleAuditDrawer');
    const auditDrawer = document.getElementById('auditDrawer');
    const btnCloseAuditDrawer = document.getElementById('btnCloseAuditDrawer');
    const auditTimeline = document.getElementById('auditTimeline');
    const auditCountBadge = document.getElementById('auditCountBadge');

    const btnSchedule = document.getElementById('btnSchedule');
    const scheduleModal = document.getElementById('scheduleModal');
    const btnCloseScheduleModal = document.getElementById('btnCloseScheduleModal');
    const btnCancelSchedule = document.getElementById('btnCancelSchedule');
    const btnSaveSchedule = document.getElementById('btnSaveSchedule');
    const scheduleAlert = document.getElementById('scheduleAlert');

    const tableSearchInput = document.getElementById('tableSearchInput');
    const tableHead = document.getElementById('tableHead');
    const tableBody = document.getElementById('tableBody');
    const paginationInfo = document.getElementById('paginationInfo');
    const btnPrevPage = document.getElementById('btnPrevPage');
    const btnNextPage = document.getElementById('btnNextPage');

    lucide.createIcons();

    // 1. Fetch Presets
    fetchPresets();

    function fetchPresets() {
        fetch('/api/presets')
            .then(res => res.json())
            .then(data => {
                allPresets = data.presets || [];
                renderPresets(allPresets);
            })
            .catch(err => console.error("Error fetching presets:", err));
    }

    function renderPresets(presets) {
        presetCardsContainer.innerHTML = '';
        if (presets.length === 0) {
            presetCardsContainer.innerHTML = '<div style="font-size:12px; color:#64748b; padding:10px;">No sample presets match this category filter.</div>';
            return;
        }

        presets.forEach(p => {
            const card = document.createElement('div');
            card.className = 'preset-card';
            card.innerHTML = `
                <div class="preset-icon"><i data-lucide="${p.icon || 'building'}"></i></div>
                <div class="preset-info">
                    <strong>${p.title}</strong>
                    <span>${p.description}</span>
                </div>
            `;
            card.addEventListener('click', () => loadPreset(p.id));
            presetCardsContainer.appendChild(card);
        });
        lucide.createIcons();
    }

    // Category Tabs Filter Handler
    categoryTabs.addEventListener('click', (e) => {
        if (e.target.classList.contains('cat-tab')) {
            document.querySelectorAll('.cat-tab').forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');

            const cat = e.target.dataset.cat;
            if (cat === 'ALL') {
                renderPresets(allPresets);
            } else {
                const filtered = allPresets.filter(p => p.category === cat);
                renderPresets(filtered);
            }
        }
    });

    // 2. Drag & Drop Handlers
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
    });

    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('dragover');
    });

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            uploadFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files && fileInput.files.length > 0) {
            uploadFile(fileInput.files[0]);
        }
    });

    // 3. API Actions
    function loadPreset(presetId) {
        showLoader(`Ingesting '${presetId}'... Standardizing date formats, imputing missing data, and calculating domain KPIs.`);
        fetch('/api/process_preset', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ preset_id: presetId })
        })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            if (data.error) {
                alert("Error: " + data.error);
            } else {
                handlePipelineSuccess(data);
            }
        })
        .catch(err => {
            hideLoader();
            alert("Failed to process dataset: " + err.message);
        });
    }

    function uploadFile(file) {
        showLoader(`Ingesting '${file.name}'... Running automated data cleaning and KPI synthesis engine.`);
        const formData = new FormData();
        formData.append('file', file);

        fetch('/api/process_upload', {
            method: 'POST',
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            if (data.error) {
                alert("Error: " + data.error);
            } else {
                handlePipelineSuccess(data);
            }
        })
        .catch(err => {
            hideLoader();
            alert("Upload processing failed: " + err.message);
        });
    }

    function showLoader(msg) {
        loaderText.textContent = msg;
        processingLoader.classList.remove('hidden');
    }

    function hideLoader() {
        processingLoader.classList.add('hidden');
    }

    // 4. Handle Pipeline Output & Render UI
    function handlePipelineSuccess(payload) {
        currentData = payload;
        resultsContainer.classList.remove('hidden');

        document.querySelectorAll('.step').forEach(s => s.classList.add('step-active'));

        btnDownloadExcel.disabled = false;
        btnDownloadReport.disabled = false;

        document.getElementById('activeFileName').textContent = payload.filename;
        document.getElementById('activeFileMeta').textContent = 
            `Organization Domain: ${payload.kpi_data.domain} | ${payload.kpi_data.row_count} Clean Records | Processed at ${payload.timestamp}`;

        document.getElementById('orgCategoryBadge').innerHTML = `<i data-lucide="building-2"></i> ${payload.kpi_data.domain}`;
        auditCountBadge.textContent = payload.audit_log.length;

        renderInsights(payload.insights);
        renderKPICards(payload.kpi_data.summary_cards);
        renderCharts(payload.kpi_data);
        renderTable(payload.columns, payload.data_preview);
        renderAuditTimeline(payload.audit_log);

        lucide.createIcons();
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
    }

    function renderInsights(insights) {
        document.getElementById('execSummaryParagraph').textContent = insights.executive_summary || '';

        const highlightsList = document.getElementById('highlightsList');
        highlightsList.innerHTML = (insights.highlights || []).map(h => `<li>${h}</li>`).join('');

        const riskAlertsList = document.getElementById('riskAlertsList');
        riskAlertsList.innerHTML = (insights.risk_alerts || []).map(r => `<li>${r}</li>`).join('');

        const recommendationsList = document.getElementById('recommendationsList');
        recommendationsList.innerHTML = (insights.recommendations || []).map(rec => `<li>${rec}</li>`).join('');
    }

    function renderKPICards(cards) {
        const kpiGrid = document.getElementById('kpiGrid');
        kpiGrid.innerHTML = '';

        cards.forEach(c => {
            const cardEl = document.createElement('div');
            cardEl.className = 'kpi-card';
            cardEl.innerHTML = `
                <div class="kpi-top">
                    <span class="kpi-label">${c.label}</span>
                    <span class="badge badge-${c.badge_type || 'primary'}">${c.badge}</span>
                </div>
                <div class="kpi-value">${c.value}</div>
            `;
            kpiGrid.appendChild(cardEl);
        });
    }

    function renderCharts(kpiData) {
        if (timeChartInstance) timeChartInstance.destroy();
        if (breakdownChartInstance) breakdownChartInstance.destroy();

        const tsData = kpiData.time_series || {};
        const ctxTS = document.getElementById('timeSeriesChart').getContext('2d');

        if (tsData.labels && tsData.labels.length > 0) {
            const gradient = ctxTS.createLinearGradient(0, 0, 0, 260);
            gradient.addColorStop(0, 'rgba(20, 184, 166, 0.4)');
            gradient.addColorStop(1, 'rgba(20, 184, 166, 0.0)');

            timeChartInstance = new Chart(ctxTS, {
                type: 'line',
                data: {
                    labels: tsData.labels,
                    datasets: [{
                        label: tsData.value_column ? tsData.value_column.replace('_', ' ').toUpperCase() : 'METRIC',
                        data: tsData.values,
                        borderColor: '#14b8a6',
                        borderWidth: 3,
                        backgroundColor: gradient,
                        fill: true,
                        tension: 0.3,
                        pointBackgroundColor: '#14b8a6',
                        pointRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } },
                        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } }
                    }
                }
            });
        }

        const breakdowns = kpiData.breakdowns || {};
        const firstDimKey = Object.keys(breakdowns)[0];
        const ctxBD = document.getElementById('breakdownChart').getContext('2d');

        if (firstDimKey && breakdowns[firstDimKey].items) {
            const items = breakdowns[firstDimKey].items;
            const labels = items.map(i => i.name);
            const vals = items.map(i => i.value);

            breakdownChartInstance = new Chart(ctxBD, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: breakdowns[firstDimKey].dimension,
                        data: vals,
                        backgroundColor: '#3b82f6',
                        borderRadius: 6
                    }]
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } },
                        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } }
                    }
                }
            });
        }
    }

    function renderTable(cols, records) {
        filteredRecords = [...records];
        tablePage = 1;
        tableHead.innerHTML = `<tr>${cols.map(c => `<th>${c.replace('_', ' ').toUpperCase()}</th>`).join('')}</tr>`;
        updateTablePage();
    }

    function updateTablePage() {
        if (!currentData) return;
        const total = filteredRecords.length;
        const start = (tablePage - 1) * pageSize;
        const end = Math.min(start + pageSize, total);
        const pageData = filteredRecords.slice(start, end);

        tableBody.innerHTML = pageData.map(row => {
            const cells = currentData.columns.map(col => `<td>${row[col] !== undefined ? row[col] : ''}</td>`).join('');
            return `<tr>${cells}</tr>`;
        }).join('');

        paginationInfo.textContent = `Showing ${total > 0 ? start + 1 : 0}-${end} of ${total} records`;
        btnPrevPage.disabled = (tablePage === 1);
        btnNextPage.disabled = (end >= total);
    }

    tableSearchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        if (!currentData) return;

        if (!query) {
            filteredRecords = [...currentData.data_preview];
        } else {
            filteredRecords = currentData.data_preview.filter(row => {
                return Object.values(row).some(v => String(v).toLowerCase().includes(query));
            });
        }
        tablePage = 1;
        updateTablePage();
    });

    btnPrevPage.addEventListener('click', () => {
        if (tablePage > 1) {
            tablePage--;
            updateTablePage();
        }
    });

    btnNextPage.addEventListener('click', () => {
        if ((tablePage * pageSize) < filteredRecords.length) {
            tablePage++;
            updateTablePage();
        }
    });

    function renderAuditTimeline(logs) {
        auditTimeline.innerHTML = logs.map(l => `
            <div class="timeline-item ${l.severity}">
                <div class="timeline-time">${l.timestamp} • ${l.category}</div>
                <div class="timeline-title">${l.title}</div>
                <div class="timeline-desc">${l.description}</div>
            </div>
        `).join('');
    }

    btnToggleAuditDrawer.addEventListener('click', () => auditDrawer.classList.remove('hidden'));
    btnCloseAuditDrawer.addEventListener('click', () => auditDrawer.classList.add('hidden'));

    btnDownloadExcel.addEventListener('click', () => {
        window.location.href = '/api/download/excel';
    });

    btnDownloadReport.addEventListener('click', () => {
        window.open('/api/download/report', '_blank');
    });

    btnSchedule.addEventListener('click', () => scheduleModal.classList.remove('hidden'));
    btnCloseScheduleModal.addEventListener('click', () => scheduleModal.classList.add('hidden'));
    btnCancelSchedule.addEventListener('click', () => scheduleModal.classList.add('hidden'));

    btnSaveSchedule.addEventListener('click', () => {
        const freq = document.getElementById('scheduleFreq').value;
        const webhook = document.getElementById('scheduleWebhook').value;

        fetch('/api/schedule', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ frequency: freq, webhook_url: webhook })
        })
        .then(res => res.json())
        .then(data => {
            scheduleAlert.textContent = data.message;
            scheduleAlert.classList.remove('hidden');
            setTimeout(() => {
                scheduleModal.classList.add('hidden');
                scheduleAlert.classList.add('hidden');
            }, 2500);
        });
    });
});
