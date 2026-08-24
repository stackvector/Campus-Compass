/* =========================================================
   CAMPUS COMPASS - Admin Map Editor Controller
   ========================================================= */

(function () {
    'use strict';

    let map = null;
    let currentMode = null; // 'point', 'polygon', 'path', null
    let activeDrawLayer = null;
    let allLocations = [];
    let allPaths = [];

    // Layer Groups
    const drawnItems = new L.FeatureGroup();

    // DOM Elements
    const drawPointBtn = document.getElementById('drawPointBtn');
    const drawPolygonBtn = document.getElementById('drawPolygonBtn');
    const drawPathBtn = document.getElementById('drawPathBtn');
    const cancelDrawBtn = document.getElementById('cancelDrawBtn');
    const modeHelperBanner = document.getElementById('modeHelperBanner');
    const modeHelperText = document.getElementById('modeHelperText');
    const locationModal = document.getElementById('locationModal');
    const pathModal = document.getElementById('pathModal');
    const closeModalBtn = document.getElementById('closeModalBtn');
    const cancelModalBtn = document.getElementById('cancelModalBtn');
    const closePathModalBtn = document.getElementById('closePathModalBtn');
    const cancelPathModalBtn = document.getElementById('cancelPathModalBtn');
    const locationForm = document.getElementById('locationForm');
    const pathForm = document.getElementById('pathForm');
    const inspectorList = document.getElementById('inspectorList');
    const pathsInspectorList = document.getElementById('pathsInspectorList');
    const inspectorSearch = document.getElementById('inspectorSearch');
    const inspectorCategoryFilter = document.getElementById('inspectorCategoryFilter');
    const totalFeatureCount = document.getElementById('totalFeatureCount');
    const resetDataBtn = document.getElementById('resetDataBtn');
    const tabButtons = document.querySelectorAll('.tab-btn');

    // ================= 1. INITIALIZE EDITOR MAP =================
    function initEditorMap() {
        const config = window.CAMPUS_CONFIG || { center: [12.8231, 80.0425], defaultZoom: 17 };

        map = L.map('editorMap', {
            center: config.center,
            zoom: config.defaultZoom,
            minZoom: 15,
            maxZoom: 19
        });

        // Tiles
        L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; CARTO &copy; OpenStreetMap',
            maxZoom: 19,
            subdomains: 'abcd'
        }).addTo(map);

        map.addLayer(drawnItems);

        // Map Click Listener for Drop Point
        map.on('click', handleMapClick);

        // Load existing features
        loadEditorData();
    }

    // ================= 2. DATA LOADING & RENDERING =================
    async function loadEditorData() {
        try {
            const [locRes, pathRes] = await Promise.all([
                fetch('/api/locations'),
                fetch('/api/paths')
            ]);
            const locData = await locRes.json();
            const pathData = await pathRes.json();

            if (locData.status === 'success') {
                allLocations = locData.locations;
                totalFeatureCount.innerText = allLocations.length + (pathData.paths ? pathData.paths.length : 0);
                renderInspectorList();
            }

            if (pathData.status === 'success') {
                allPaths = pathData.paths;
                renderPathsInspectorList();
            }

            renderMapFeatures();
        } catch (err) {
            console.error("Error loading editor data:", err);
        }
    }

    function renderMapFeatures() {
        drawnItems.clearLayers();
        const categories = window.CAMPUS_CONFIG.categories || {};

        // Render Locations
        allLocations.forEach(loc => {
            const cat = categories[loc.category] || categories['Other'] || { color: '#2563EB', fill_color: '#3B82F6' };
            let layer;

            if (loc.geom_type === 'Polygon') {
                layer = L.polygon(loc.coordinates, {
                    color: cat.border_color || cat.color,
                    weight: 2.5,
                    fillColor: cat.fill_color || cat.color,
                    fillOpacity: 0.5
                });
            } else {
                layer = L.circleMarker(loc.coordinates, {
                    radius: 7,
                    color: '#FFFFFF',
                    weight: 2,
                    fillColor: cat.color,
                    fillOpacity: 0.9
                });
            }

            layer.bindTooltip(`<b>${loc.name}</b> (${loc.category})`, { sticky: true });
            layer.on('click', (e) => {
                L.DomEvent.stopPropagation(e);
                openEditLocationModal(loc);
            });

            drawnItems.addLayer(layer);
        });

        // Render Paths
        allPaths.forEach(path => {
            const polyline = L.polyline(path.coordinates, {
                color: '#10B981',
                weight: 4,
                opacity: 0.8,
                dashArray: '6, 8'
            });
            polyline.bindTooltip(`<b>${path.name}</b> (${Math.round(path.distance_meters)} m)`, { sticky: true });
            drawnItems.addLayer(polyline);
        });
    }

    // ================= 3. DRAWING MODES =================
    drawPointBtn.addEventListener('click', () => setDrawMode('point'));
    drawPolygonBtn.addEventListener('click', () => setDrawMode('polygon'));
    drawPathBtn.addEventListener('click', () => setDrawMode('path'));
    cancelDrawBtn.addEventListener('click', () => setDrawMode(null));

    function setDrawMode(mode) {
        currentMode = mode;

        // Reset UI buttons
        drawPointBtn.classList.remove('active');
        drawPolygonBtn.classList.remove('active');
        drawPathBtn.classList.remove('active');
        cancelDrawBtn.style.display = mode ? 'inline-flex' : 'none';

        if (activeDrawLayer) {
            map.removeLayer(activeDrawLayer);
            activeDrawLayer = null;
        }

        if (mode === 'point') {
            drawPointBtn.classList.add('active');
            map.getContainer().style.cursor = 'crosshair';
            showHelperBanner("Click anywhere on the map to place a Point POI.");
        } else if (mode === 'polygon') {
            drawPolygonBtn.classList.add('active');
            map.getContainer().style.cursor = 'crosshair';
            showHelperBanner("Click to trace building corners. Double-click to complete polygon.");
            startPolygonDraw();
        } else if (mode === 'path') {
            drawPathBtn.classList.add('active');
            map.getContainer().style.cursor = 'crosshair';
            showHelperBanner("Click along pathway waypoints. Double-click to finish.");
            startPolylineDraw();
        } else {
            map.getContainer().style.cursor = '';
            modeHelperBanner.style.display = 'none';
        }
    }

    function showHelperBanner(text) {
        modeHelperText.innerText = text;
        modeHelperBanner.style.display = 'flex';
    }

    function handleMapClick(e) {
        if (currentMode !== 'point') return;

        const lat = parseFloat(e.latlng.lat.toFixed(6));
        const lng = parseFloat(e.latlng.lng.toFixed(6));

        // Open create point modal
        openCreateModal('Point', [lat, lng]);
        setDrawMode(null);
    }

    // Leaflet Polygon Drawer
    let polygonPoints = [];
    let polygonGuideLayer = null;

    function startPolygonDraw() {
        polygonPoints = [];
        if (polygonGuideLayer) map.removeLayer(polygonGuideLayer);
        polygonGuideLayer = L.featureGroup().addTo(map);

        const clickHandler = (e) => {
            if (currentMode !== 'polygon') {
                map.off('click', clickHandler);
                map.off('dblclick', dblClickHandler);
                return;
            }
            const pt = [parseFloat(e.latlng.lat.toFixed(6)), parseFloat(e.latlng.lng.toFixed(6))];
            polygonPoints.push(pt);

            // Draw vertex marker & temp polyline
            L.circleMarker(pt, { radius: 4, color: '#2563EB', fillColor: '#fff', fillOpacity: 1 }).addTo(polygonGuideLayer);
            if (polygonPoints.length > 1) {
                L.polyline(polygonPoints, { color: '#2563EB', weight: 2 }).addTo(polygonGuideLayer);
            }
        };

        const dblClickHandler = (e) => {
            L.DomEvent.stopPropagation(e);
            if (currentMode !== 'polygon') return;
            map.off('click', clickHandler);
            map.off('dblclick', dblClickHandler);

            if (polygonPoints.length >= 3) {
                const coords = [...polygonPoints];
                if (polygonGuideLayer) map.removeLayer(polygonGuideLayer);
                openCreateModal('Polygon', coords);
            } else {
                alert("A polygon requires at least 3 corner points.");
                if (polygonGuideLayer) map.removeLayer(polygonGuideLayer);
            }
            setDrawMode(null);
        };

        map.on('click', clickHandler);
        map.on('dblclick', dblClickHandler);
    }

    // Leaflet Polyline Drawer
    let pathPoints = [];
    let pathGuideLayer = null;

    function startPolylineDraw() {
        pathPoints = [];
        if (pathGuideLayer) map.removeLayer(pathGuideLayer);
        pathGuideLayer = L.featureGroup().addTo(map);

        const clickHandler = (e) => {
            if (currentMode !== 'path') {
                map.off('click', clickHandler);
                map.off('dblclick', dblClickHandler);
                return;
            }
            const pt = [parseFloat(e.latlng.lat.toFixed(6)), parseFloat(e.latlng.lng.toFixed(6))];
            pathPoints.push(pt);

            L.circleMarker(pt, { radius: 4, color: '#10B981', fillColor: '#fff', fillOpacity: 1 }).addTo(pathGuideLayer);
            if (pathPoints.length > 1) {
                L.polyline(pathPoints, { color: '#10B981', weight: 3 }).addTo(pathGuideLayer);
            }
        };

        const dblClickHandler = (e) => {
            L.DomEvent.stopPropagation(e);
            if (currentMode !== 'path') return;
            map.off('click', clickHandler);
            map.off('dblclick', dblClickHandler);

            if (pathPoints.length >= 2) {
                const coords = [...pathPoints];
                if (pathGuideLayer) map.removeLayer(pathGuideLayer);
                openPathModal(coords);
            } else {
                alert("A pathway requires at least 2 points.");
                if (pathGuideLayer) map.removeLayer(pathGuideLayer);
            }
            setDrawMode(null);
        };

        map.on('click', clickHandler);
        map.on('dblclick', dblClickHandler);
    }

    // ================= 4. LOCATION MODAL (CREATE / EDIT) =================
    function openCreateModal(geomType, coords) {
        document.getElementById('modalTitle').innerText = `Add New ${geomType === 'Polygon' ? 'Building / Area' : 'Point POI'}`;
        document.getElementById('locId').value = '';
        document.getElementById('geomType').value = geomType;
        document.getElementById('locCoordinates').value = JSON.stringify(coords);
        document.getElementById('locName').value = '';
        document.getElementById('locCategory').value = 'Academic';
        document.getElementById('locFloor').value = '';
        document.getElementById('locTags').value = '';
        document.getElementById('locDescription').value = '';
        document.getElementById('coordsSummaryText').innerText = JSON.stringify(coords);

        locationModal.style.display = 'flex';
    }

    function openEditLocationModal(loc) {
        document.getElementById('modalTitle').innerText = `Edit: ${loc.name}`;
        document.getElementById('locId').value = loc.id;
        document.getElementById('geomType').value = loc.geom_type;
        document.getElementById('locCoordinates').value = JSON.stringify(loc.coordinates);
        document.getElementById('locName').value = loc.name;
        document.getElementById('locCategory').value = loc.category;
        document.getElementById('locFloor').value = loc.floor_info || '';
        document.getElementById('locTags').value = loc.tags || '';
        document.getElementById('locDescription').value = loc.description || '';
        document.getElementById('coordsSummaryText').innerText = JSON.stringify(loc.coordinates);

        locationModal.style.display = 'flex';
    }

    function closeLocationModal() {
        locationModal.style.display = 'none';
    }

    closeModalBtn.addEventListener('click', closeLocationModal);
    cancelModalBtn.addEventListener('click', closeLocationModal);

    locationForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const locId = document.getElementById('locId').value;
        const payload = {
            name: document.getElementById('locName').value.trim(),
            category: document.getElementById('locCategory').value,
            geom_type: document.getElementById('geomType').value,
            coordinates: JSON.parse(document.getElementById('locCoordinates').value),
            floor_info: document.getElementById('locFloor').value.trim(),
            tags: document.getElementById('locTags').value.trim(),
            description: document.getElementById('locDescription').value.trim()
        };

        try {
            const url = locId ? `/api/locations/${locId}` : '/api/locations';
            const method = locId ? 'PUT' : 'POST';

            const res = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (data.status === 'success') {
                closeLocationModal();
                loadEditorData();
            } else {
                alert("Error saving location: " + data.message);
            }
        } catch (err) {
            console.error("Save error:", err);
            alert("Failed to save location.");
        }
    });

    // ================= 5. PATH MODAL (CREATE) =================
    function openPathModal(coords) {
        document.getElementById('pathCoordinates').value = JSON.stringify(coords);
        document.getElementById('pathName').value = '';
        document.getElementById('pathType').value = 'Pedestrian Walkway';
        document.getElementById('pathDistanceText').innerText = `${coords.length} waypoints selected`;

        pathModal.style.display = 'flex';
    }

    function closePathModal() {
        pathModal.style.display = 'none';
    }

    closePathModalBtn.addEventListener('click', closePathModal);
    cancelPathModalBtn.addEventListener('click', closePathModal);

    pathForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const payload = {
            name: document.getElementById('pathName').value.trim(),
            path_type: document.getElementById('pathType').value,
            coordinates: JSON.parse(document.getElementById('pathCoordinates').value)
        };

        try {
            const res = await fetch('/api/paths', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (data.status === 'success') {
                closePathModal();
                loadEditorData();
            } else {
                alert("Error saving pathway: " + data.message);
            }
        } catch (err) {
            console.error("Path save error:", err);
            alert("Failed to save pathway.");
        }
    });

    // ================= 6. SIDEBAR INSPECTOR =================
    function renderInspectorList() {
        const query = inspectorSearch.value.trim().toLowerCase();
        const catFilter = inspectorCategoryFilter.value;
        const categories = window.CAMPUS_CONFIG.categories || {};

        const filtered = allLocations.filter(loc => {
            const matchesSearch = !query || loc.name.toLowerCase().includes(query) || (loc.tags && loc.tags.toLowerCase().includes(query));
            const matchesCat = catFilter === 'All' || loc.category === catFilter;
            return matchesSearch && matchesCat;
        });

        if (filtered.length === 0) {
            inspectorList.innerHTML = '<div style="color:#94a3b8; font-size:12px; padding:12px; text-align:center;">No locations found.</div>';
            return;
        }

        let html = '';
        filtered.forEach(loc => {
            const cat = categories[loc.category] || {};
            html += `
                <div class="inspector-item" data-id="${loc.id}">
                    <div class="item-top">
                        <span class="item-name" onclick="window.zoomToLocation(${loc.id})">${loc.name}</span>
                        <span class="item-type-badge" style="background:${cat.badge_bg || '#f1f5f9'}; color:${cat.badge_text || '#334155'};">
                            ${loc.category} ● ${loc.geom_type}
                        </span>
                    </div>
                    <div class="item-desc">${loc.floor_info || (loc.description ? loc.description.substring(0, 70) + '...' : 'No details')}</div>
                    <div class="item-actions">
                        <button class="btn-icon" onclick="window.zoomToLocation(${loc.id})"><i class="fa-solid fa-crosshairs"></i> Pan</button>
                        <button class="btn-icon" onclick="window.editLocation(${loc.id})"><i class="fa-solid fa-pen"></i> Edit</button>
                        <button class="btn-icon btn-delete" onclick="window.deleteLocation(${loc.id}, '${loc.name.replace(/'/g, "\\'")}')"><i class="fa-solid fa-trash"></i> Delete</button>
                    </div>
                </div>
            `;
        });

        inspectorList.innerHTML = html;
    }

    function renderPathsInspectorList() {
        if (allPaths.length === 0) {
            pathsInspectorList.innerHTML = '<div style="color:#94a3b8; font-size:12px; padding:12px; text-align:center;">No walking paths recorded.</div>';
            return;
        }

        let html = '';
        allPaths.forEach(path => {
            html += `
                <div class="inspector-item">
                    <div class="item-top">
                        <span class="item-name">${path.name}</span>
                        <span class="item-type-badge" style="background:#ECFDF5; color:#047857;">${path.path_type}</span>
                    </div>
                    <div class="item-desc">Distance: ${Math.round(path.distance_meters)} meters (${path.coordinates.length} nodes)</div>
                    <div class="item-actions">
                        <button class="btn-icon btn-delete" onclick="window.deletePath(${path.id}, '${path.name.replace(/'/g, "\\'")}')">
                            <i class="fa-solid fa-trash"></i> Delete Path
                        </button>
                    </div>
                </div>
            `;
        });

        pathsInspectorList.innerHTML = html;
    }

    inspectorSearch.addEventListener('input', renderInspectorList);
    inspectorCategoryFilter.addEventListener('change', renderInspectorList);

    // Tab switching
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function () {
            tabButtons.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.style.display = 'none');

            this.classList.add('active');
            const target = document.getElementById(this.getAttribute('data-tab'));
            if (target) target.style.display = 'flex';
        });
    });

    // Window helper hooks
    window.zoomToLocation = function (id) {
        const loc = allLocations.find(l => l.id === id);
        if (!loc) return;
        const coords = loc.centroid || (loc.geom_type === 'Point' ? loc.coordinates : loc.coordinates[0]);
        map.flyTo(coords, 18, { duration: 1.0 });
    };

    window.editLocation = function (id) {
        const loc = allLocations.find(l => l.id === id);
        if (loc) openEditLocationModal(loc);
    };

    window.deleteLocation = async function (id, name) {
        if (!confirm(`Are you sure you want to delete "${name}"?`)) return;

        try {
            const res = await fetch(`/api/locations/${id}`, { method: 'DELETE' });
            const data = await res.json();
            if (data.status === 'success') {
                loadEditorData();
            } else {
                alert("Failed to delete: " + data.message);
            }
        } catch (err) {
            console.error("Delete error:", err);
            alert("Error deleting location.");
        }
    };

    window.deletePath = async function (id, name) {
        if (!confirm(`Are you sure you want to delete walking path "${name}"?`)) return;

        try {
            const res = await fetch(`/api/paths/${id}`, { method: 'DELETE' });
            const data = await res.json();
            if (data.status === 'success') {
                loadEditorData();
            } else {
                alert("Failed to delete path: " + data.message);
            }
        } catch (err) {
            console.error("Delete path error:", err);
            alert("Error deleting pathway.");
        }
    };

    // Reset Seeds
    resetDataBtn.addEventListener('click', async () => {
        if (!confirm("Reset database back to original SRMIST Kattankulathur seed data? Any custom added locations will be overwritten.")) return;

        try {
            resetDataBtn.disabled = true;
            const res = await fetch('/api/reset-data', { method: 'POST' });
            const data = await res.json();
            if (data.status === 'success') {
                alert("Campus database reset successfully.");
                loadEditorData();
            }
        } catch (err) {
            console.error("Reset error:", err);
            alert("Failed to reset database.");
        } finally {
            resetDataBtn.disabled = false;
        }
    });

    window.addEventListener('DOMContentLoaded', initEditorMap);
})();
