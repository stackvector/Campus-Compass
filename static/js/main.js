/* =========================================================
   CAMPUS COMPASS - Student Map Interaction Controller
   ========================================================= */

(function () {
    'use strict';

    // State Variables
    let map = null;
    let allLocations = [];
    let allPaths = [];
    let activeCategory = 'All';
    let highlightedLayer = null;
    let routeLayer = null;
    let userLocationMarker = null;

    // Layer Groups
    const locationLayersGroup = L.featureGroup();
    const walkingPathsGroup = L.featureGroup();

    // DOM Elements
    const searchInput = document.getElementById('mapSearchInput');
    const searchResultsDropdown = document.getElementById('searchResultsDropdown');
    const clearSearchBtn = document.getElementById('clearSearchBtn');
    const categoryPills = document.querySelectorAll('.cat-pill');
    const locationDrawer = document.getElementById('locationDrawer');
    const closeDrawerBtn = document.getElementById('closeDrawerBtn');
    const directionsPanel = document.getElementById('directionsPanel');
    const openDirectionsBtn = document.getElementById('openDirectionsBtn');
    const closeDirectionsBtn = document.getElementById('closeDirectionsBtn');
    const routeStartSelect = document.getElementById('routeStartSelect');
    const routeEndSelect = document.getElementById('routeEndSelect');
    const calcRouteBtn = document.getElementById('calcRouteBtn');
    const clearRouteBtn = document.getElementById('clearRouteBtn');
    const routeResults = document.getElementById('routeResults');
    const recenterBtn = document.getElementById('recenterBtn');
    const locateMeBtn = document.getElementById('locateMeBtn');
    const togglePathsBtn = document.getElementById('togglePathsBtn');

    // ================= 1. MAP INITIALIZATION =================
    function initMap() {
        const config = window.CAMPUS_CONFIG || {
            center: [12.8231, 80.0425],
            defaultZoom: 17,
            categories: {}
        };

        // Initialize Leaflet Map
        map = L.map('campusMap', {
            center: config.center,
            zoom: config.defaultZoom,
            minZoom: 15,
            maxZoom: 19,
            zoomControl: false
        });

        // Add Zoom Control at bottom right
        L.control.zoom({ position: 'bottomright' }).addTo(map);

        // Tile Layers
        const voyagerTile = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; CARTO &copy; OpenStreetMap',
            maxZoom: 19,
            subdomains: 'abcd'
        }).addTo(map);

        const osmTile = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; OpenStreetMap contributors',
            maxZoom: 19
        });

        const satelliteTile = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            attribution: 'Esri, Maxar, Earthstar Geographics',
            maxZoom: 19
        });

        // Add Layer Controller
        const baseMaps = {
            "Voyager (Clean)": voyagerTile,
            "OpenStreetMap": osmTile,
            "Satellite": satelliteTile
        };
        L.control.layers(baseMaps, null, { position: 'topright' }).addTo(map);

        locationLayersGroup.addTo(map);
        walkingPathsGroup.addTo(map);

        // Load data
        loadCampusData();
    }

    // ================= 2. DATA LOADING & RENDERING =================
    async function loadCampusData() {
        try {
            const [locRes, pathRes] = await Promise.all([
                fetch('/api/locations'),
                fetch('/api/paths')
            ]);
            const locData = await locRes.json();
            const pathData = await pathRes.json();

            if (locData.status === 'success') {
                allLocations = locData.locations;
                populateRouteDropdowns();
                renderLocations();
            }

            if (pathData.status === 'success') {
                allPaths = pathData.paths;
                renderWalkingPaths();
            }

            // Check if URL has highlight ID
            if (window.CAMPUS_CONFIG && window.CAMPUS_CONFIG.highlightId) {
                openLocationDrawer(parseInt(window.CAMPUS_CONFIG.highlightId));
            }
        } catch (err) {
            console.error("Error loading campus data:", err);
        }
    }

    function renderLocations() {
        locationLayersGroup.clearLayers();
        const categories = window.CAMPUS_CONFIG.categories || {};

        allLocations.forEach(loc => {
            if (activeCategory !== 'All' && loc.category !== activeCategory) {
                return;
            }

            const catStyle = categories[loc.category] || categories['Other'] || {
                color: '#2563EB', fill_color: '#3B82F6', fill_opacity: 0.45, border_color: '#1D4ED8', border_weight: 2.5
            };

            let layer;
            if (loc.geom_type === 'Polygon') {
                // Polygon geometry
                layer = L.polygon(loc.coordinates, {
                    color: catStyle.border_color,
                    weight: catStyle.border_weight,
                    fillColor: catStyle.fill_color,
                    fillOpacity: catStyle.fill_opacity,
                    smoothFactor: 1.0
                });

                // Add centroid dot marker
                if (loc.centroid) {
                    const centroidMarker = L.circleMarker(loc.centroid, {
                        radius: 5,
                        color: catStyle.border_color,
                        fillColor: catStyle.color,
                        fillOpacity: 0.9,
                        weight: 1.5
                    });
                    centroidMarker.bindTooltip(`<b>${loc.name}</b>`, { direction: 'top', offset: [0, -6] });
                    centroidMarker.on('click', () => openLocationDrawer(loc.id));
                    locationLayersGroup.addLayer(centroidMarker);
                }
            } else {
                // Point POI marker
                layer = L.circleMarker(loc.coordinates, {
                    radius: 8,
                    color: '#FFFFFF',
                    weight: 2,
                    fillColor: catStyle.color,
                    fillOpacity: 0.95
                });
            }

            layer.bindTooltip(`<b>${loc.name}</b><br><span style="color:${catStyle.color}; font-size:11px;">● ${loc.category}</span>`, {
                direction: 'top',
                offset: [0, -6]
            });

            layer.on('click', (e) => {
                L.DomEvent.stopPropagation(e);
                openLocationDrawer(loc.id);
            });

            layer.locData = loc;
            locationLayersGroup.addLayer(layer);
        });
    }

    function renderWalkingPaths() {
        walkingPathsGroup.clearLayers();

        allPaths.forEach(path => {
            const polyline = L.polyline(path.coordinates, {
                color: '#10B981',
                weight: 4,
                opacity: 0.85,
                dashArray: '6, 8'
            });

            polyline.bindTooltip(`<b>${path.name}</b><br><span style="color:#059669; font-size:11px;">Walkway: ${Math.round(path.distance_meters)} m</span>`, {
                sticky: true
            });

            walkingPathsGroup.addLayer(polyline);
        });
    }

    // ================= 3. SEARCH & AUTO-SUGGEST =================
    searchInput.addEventListener('input', function () {
        const query = this.value.trim().toLowerCase();
        if (query.length > 0) {
            clearSearchBtn.style.display = 'block';
            showSearchResults(query);
        } else {
            clearSearchBtn.style.display = 'none';
            searchResultsDropdown.style.display = 'none';
        }
    });

    clearSearchBtn.addEventListener('click', function () {
        searchInput.value = '';
        clearSearchBtn.style.display = 'none';
        searchResultsDropdown.style.display = 'none';
    });

    function showSearchResults(query) {
        const matches = allLocations.filter(loc => {
            return loc.name.toLowerCase().includes(query) ||
                (loc.tags && loc.tags.toLowerCase().includes(query)) ||
                (loc.description && loc.description.toLowerCase().includes(query)) ||
                loc.category.toLowerCase().includes(query);
        }).slice(0, 7);

        if (matches.length === 0) {
            searchResultsDropdown.innerHTML = '<div class="search-result-item" style="color:#94a3b8; font-size:12px;">No campus locations found</div>';
            searchResultsDropdown.style.display = 'block';
            return;
        }

        const categories = window.CAMPUS_CONFIG.categories || {};
        let html = '';
        matches.forEach(loc => {
            const cat = categories[loc.category] || {};
            html += `
                <div class="search-result-item" data-id="${loc.id}">
                    <div class="result-main">
                        <span class="result-name">${loc.name}</span>
                        <span class="result-sub">${loc.floor_info || loc.category}</span>
                    </div>
                    <span class="result-cat-badge" style="background:${cat.badge_bg || '#f1f5f9'}; color:${cat.badge_text || '#334155'};">
                        ${loc.category}
                    </span>
                </div>
            `;
        });

        searchResultsDropdown.innerHTML = html;
        searchResultsDropdown.style.display = 'block';

        // Bind clicks
        searchResultsDropdown.querySelectorAll('.search-result-item').forEach(item => {
            item.addEventListener('click', function () {
                const locId = parseInt(this.getAttribute('data-id'));
                if (locId) {
                    openLocationDrawer(locId);
                    searchResultsDropdown.style.display = 'none';
                }
            });
        });
    }

    // Close dropdown on click outside
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.search-container')) {
            searchResultsDropdown.style.display = 'none';
        }
    });

    // ================= 4. CATEGORY FILTERING =================
    categoryPills.forEach(pill => {
        pill.addEventListener('click', function () {
            categoryPills.forEach(p => p.classList.remove('active'));
            this.classList.add('active');
            activeCategory = this.getAttribute('data-category');
            renderLocations();
        });
    });

    // ================= 5. LOCATION DETAILS DRAWER =================
    window.openLocationDrawer = function (locId) {
        const loc = allLocations.find(l => l.id === locId);
        if (!loc) return;

        const categories = window.CAMPUS_CONFIG.categories || {};
        const cat = categories[loc.category] || {};

        document.getElementById('drawerTitle').innerText = loc.name;

        const catBadge = document.getElementById('drawerCategoryBadge');
        catBadge.innerText = loc.category;
        catBadge.style.backgroundColor = cat.badge_bg || '#EFF6FF';
        catBadge.style.color = cat.badge_text || '#1D4ED8';

        const floorEl = document.getElementById('drawerFloor');
        if (loc.floor_info) {
            floorEl.style.display = 'flex';
            floorEl.querySelector('span').innerText = loc.floor_info;
        } else {
            floorEl.style.display = 'none';
        }

        document.getElementById('drawerDescription').innerText = loc.description || "No description available.";

        // Tags
        const tagsContainer = document.getElementById('drawerTags');
        tagsContainer.innerHTML = '';
        if (loc.tags) {
            document.getElementById('drawerTagsSection').style.display = 'block';
            loc.tags.split(',').forEach(tag => {
                const span = document.createElement('span');
                span.className = 'tag-badge';
                span.innerText = tag.trim();
                tagsContainer.appendChild(span);
            });
        } else {
            document.getElementById('drawerTagsSection').style.display = 'none';
        }

        // Meta
        const metaContainer = document.getElementById('drawerMeta');
        metaContainer.innerHTML = '';
        if (loc.metadata && Object.keys(loc.metadata).length > 0) {
            document.getElementById('drawerMetaSection').style.display = 'block';
            for (const [key, val] of Object.entries(loc.metadata)) {
                const card = document.createElement('div');
                card.className = 'meta-card';
                card.innerHTML = `
                    <div class="meta-card-label">${key.replace('_', ' ')}</div>
                    <div class="meta-card-value">${val}</div>
                `;
                metaContainer.appendChild(card);
            }
        } else {
            document.getElementById('drawerMetaSection').style.display = 'none';
        }

        // Directions Button
        document.getElementById('drawerDirectionsBtn').onclick = () => {
            locationDrawer.style.display = 'none';
            openDirectionsPanelWithDestination(loc);
        };

        // Share / Copy Coordinates
        document.getElementById('drawerShareBtn').onclick = () => {
            const coords = loc.centroid || (loc.geom_type === 'Point' ? loc.coordinates : loc.coordinates[0]);
            navigator.clipboard.writeText(`${loc.name} (SRMIST): ${coords[0]}, ${coords[1]}`);
            alert(`Copied coordinates to clipboard: ${coords[0]}, ${coords[1]}`);
        };

        locationDrawer.style.display = 'flex';

        // Fly to location on map
        const targetCoords = loc.centroid || (loc.geom_type === 'Point' ? loc.coordinates : loc.coordinates[0]);
        map.flyTo(targetCoords, 18, { duration: 1.2 });

        // Highlight layer
        highlightLocationGeometry(loc);
    };

    closeDrawerBtn.addEventListener('click', () => {
        locationDrawer.style.display = 'none';
        removeHighlight();
    });

    function highlightLocationGeometry(loc) {
        removeHighlight();
        if (loc.geom_type === 'Polygon') {
            highlightedLayer = L.polygon(loc.coordinates, {
                color: '#FF0055',
                weight: 4,
                fillColor: '#FF3366',
                fillOpacity: 0.65
            }).addTo(map);
        } else {
            highlightedLayer = L.circleMarker(loc.coordinates, {
                radius: 12,
                color: '#FF0055',
                weight: 3,
                fillColor: '#FF3366',
                fillOpacity: 0.8
            }).addTo(map);
        }
    }

    function removeHighlight() {
        if (highlightedLayer) {
            map.removeLayer(highlightedLayer);
            highlightedLayer = null;
        }
    }

    // ================= 6. WALKING ROUTING / DIRECTIONS =================
    function populateRouteDropdowns() {
        routeStartSelect.innerHTML = '<option value="">Select departure point...</option>';
        routeEndSelect.innerHTML = '<option value="">Select destination...</option>';

        allLocations.forEach(loc => {
            const optStart = new Option(`${loc.name} (${loc.category})`, loc.id);
            const optEnd = new Option(`${loc.name} (${loc.category})`, loc.id);
            routeStartSelect.add(optStart);
            routeEndSelect.add(optEnd);
        });
    }

    openDirectionsBtn.addEventListener('click', () => {
        directionsPanel.style.display = 'flex';
        locationDrawer.style.display = 'none';
    });

    closeDirectionsBtn.addEventListener('click', () => {
        directionsPanel.style.display = 'none';
        clearRoute();
    });

    function openDirectionsPanelWithDestination(loc) {
        directionsPanel.style.display = 'flex';
        routeEndSelect.value = loc.id;
        if (!routeStartSelect.value) {
            // Default start to Main Gate or first item
            const mainGate = allLocations.find(l => l.name.includes("Main Gate"));
            if (mainGate) routeStartSelect.value = mainGate.id;
        }
    }

    calcRouteBtn.addEventListener('click', async function () {
        const startId = parseInt(routeStartSelect.value);
        const endId = parseInt(routeEndSelect.value);

        if (!startId || !endId) {
            alert("Please select both a start point and destination.");
            return;
        }

        if (startId === endId) {
            alert("Departure and destination cannot be the same location.");
            return;
        }

        const startLoc = allLocations.find(l => l.id === startId);
        const endLoc = allLocations.find(l => l.id === endId);

        const startCoords = startLoc.centroid || (startLoc.geom_type === 'Point' ? startLoc.coordinates : startLoc.coordinates[0]);
        const endCoords = endLoc.centroid || (endLoc.geom_type === 'Point' ? endLoc.coordinates : endLoc.coordinates[0]);

        try {
            calcRouteBtn.disabled = true;
            calcRouteBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Calculating Path...';

            const res = await fetch(`/api/route?start_lat=${startCoords[0]}&start_lng=${startCoords[1]}&end_lat=${endCoords[0]}&end_lng=${endCoords[1]}`);
            const data = await res.json();

            if (data.status === 'success') {
                displayRouteOnMap(data.route, startLoc.name, endLoc.name);
            } else {
                alert("Could not compute route: " + data.message);
            }
        } catch (err) {
            console.error("Routing error:", err);
            alert("Failed to calculate route.");
        } finally {
            calcRouteBtn.disabled = false;
            calcRouteBtn.innerHTML = '<i class="fa-solid fa-person-walking"></i> Calculate Walking Route';
        }
    });

    function displayRouteOnMap(route, startName, endName) {
        clearRoute();

        // Draw animated/bright walking line
        routeLayer = L.polyline(route.coordinates, {
            color: '#2563EB',
            weight: 6,
            opacity: 0.9,
            dashArray: '10, 10',
            lineCap: 'round',
            lineJoin: 'round'
        }).addTo(map);

        map.fitBounds(routeLayer.getBounds(), { padding: [80, 80] });

        // Update stats
        document.getElementById('routeDistance').innerText = `${Math.round(route.distance_meters)} m`;
        document.getElementById('routeTime').innerText = `~${route.time_minutes} min`;

        // Render steps
        const stepsList = document.getElementById('routeStepsList');
        stepsList.innerHTML = '';
        route.steps.forEach(step => {
            const div = document.createElement('div');
            div.className = 'route-step-item';
            div.innerText = step;
            stepsList.appendChild(div);
        });

        routeResults.style.display = 'block';
    }

    clearRouteBtn.addEventListener('click', clearRoute);

    function clearRoute() {
        if (routeLayer) {
            map.removeLayer(routeLayer);
            routeLayer = null;
        }
        routeResults.style.display = 'none';
    }

    // ================= 7. QUICK CONTROLS =================
    recenterBtn.addEventListener('click', () => {
        const config = window.CAMPUS_CONFIG || { center: [12.8231, 80.0425], defaultZoom: 17 };
        map.flyTo(config.center, config.defaultZoom, { duration: 1.0 });
    });

    locateMeBtn.addEventListener('click', () => {
        if (!navigator.geolocation) {
            alert("Geolocation is not supported by your browser.");
            return;
        }

        locateMeBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
        navigator.geolocation.getCurrentPosition(
            (pos) => {
                locateMeBtn.innerHTML = '<i class="fa-solid fa-location-arrow"></i>';
                const userLatLng = [pos.coords.latitude, pos.coords.longitude];

                if (userLocationMarker) map.removeLayer(userLocationMarker);
                userLocationMarker = L.marker(userLatLng, {
                    icon: L.divIcon({
                        className: 'user-gps-pulse',
                        html: '<div style="width:16px;height:16px;background:#2563EB;border:3px solid #fff;border-radius:50%;box-shadow:0 0 10px rgba(37,99,235,0.7);"></div>'
                    })
                }).addTo(map);

                map.flyTo(userLatLng, 18);
            },
            (err) => {
                locateMeBtn.innerHTML = '<i class="fa-solid fa-location-arrow"></i>';
                alert("Could not retrieve your location: " + err.message);
            },
            { enableHighAccuracy: true }
        );
    });

    togglePathsBtn.addEventListener('click', function () {
        if (map.hasLayer(walkingPathsGroup)) {
            map.removeLayer(walkingPathsGroup);
            this.classList.remove('active');
        } else {
            map.addLayer(walkingPathsGroup);
            this.classList.add('active');
        }
    });

    // Toggle Legend Drawer
    const toggleLegendBtn = document.getElementById('toggleLegendBtn');
    if (toggleLegendBtn) {
        toggleLegendBtn.addEventListener('click', () => {
            const content = document.getElementById('legendContent');
            const icon = toggleLegendBtn.querySelector('.legend-toggle-icon');
            if (content.style.display === 'none') {
                content.style.display = 'flex';
                icon.style.transform = 'rotate(0deg)';
            } else {
                content.style.display = 'none';
                icon.style.transform = 'rotate(180deg)';
            }
        });
    }

    // Start application on DOM ready
    window.addEventListener('DOMContentLoaded', initMap);
})();
