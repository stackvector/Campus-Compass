import folium
from folium import plugins
import json
from config import CAMPUS_CENTER_LAT, CAMPUS_CENTER_LNG, DEFAULT_ZOOM, CATEGORIES, CAMPUS_BOUNDS
from models import LocationModel, WalkingPathModel

def create_campus_map(selected_category=None, highlight_id=None, is_editor=False):
    """
    Build a Folium map instance centered at SRMIST Kattankulathur
    with custom building polygons, POI markers, walking paths, and category layer controls.
    """
    # 1. Base Map Initialization
    m = folium.Map(
        location=[CAMPUS_CENTER_LAT, CAMPUS_CENTER_LNG],
        zoom_start=DEFAULT_ZOOM,
        min_zoom=15,
        max_zoom=19,
        tiles=None,
        control_scale=True,
        prefer_canvas=True
    )
    
    # 2. Modern Tile Layers
    # Primary Clean CartoDB Positron
    folium.TileLayer(
        tiles='https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png',
        attr='&copy; <a href="https://carto.com/">CARTO</a> &copy; OpenStreetMap',
        name='Voyager (Recommended)',
        max_zoom=19,
        subdomains='abcd',
        control=True
    ).add_to(m)

    # Standard OpenStreetMap
    folium.TileLayer(
        tiles='OpenStreetMap',
        name='OpenStreetMap Standard',
        control=True
    ).add_to(m)

    # Satellite Imagery (Esri)
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri, Maxar, Earthstar Geographics',
        name='Satellite Imagery',
        max_zoom=19,
        control=True
    ).add_to(m)

    # Add Fullscreen button and Measure tool
    plugins.Fullscreen(position='topright', title='Full Screen', title_cancel='Exit Full Screen').add_to(m)
    plugins.MeasureControl(position='bottomright', primary_length_unit='meters', secondary_length_unit='kilometers').add_to(m)
    
    # 3. Create FeatureGroups for each Category
    category_groups = {}
    for cat_name, cat_meta in CATEGORIES.items():
        fg = folium.FeatureGroup(name=f" {cat_name}", show=True)
        category_groups[cat_name] = fg

    path_group = folium.FeatureGroup(name=" Walking Pathways", show=True)

    # 4. Fetch Locations from Database
    locations = LocationModel.get_all(category=selected_category)
    
    for loc in locations:
        cat_name = loc['category']
        style = CATEGORIES.get(cat_name, CATEGORIES['Other'])
        coords = loc['coordinates']
        loc_id = loc['id']
        name = loc['name']
        desc = loc.get('description', '')
        floor = loc.get('floor_info', '')
        tags = loc.get('tags', '')
        
        is_active = (highlight_id and int(highlight_id) == loc_id)
        border_color = '#FF0055' if is_active else style['border_color']
        fill_color = '#FF3366' if is_active else style['fill_color']
        fill_opacity = 0.75 if is_active else style['fill_opacity']
        weight = 4 if is_active else style['border_weight']

        # Construct Rich HTML Popup
        popup_html = f"""
        <div style="font-family: system-ui, -apple-system, sans-serif; min-width: 220px; max-width: 300px; padding: 2px;">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                <span style="font-size: 11px; font-weight: 700; text-transform: uppercase; background-color: {style['badge_bg']}; color: {style['badge_text']}; padding: 3px 8px; border-radius: 9999px; border: 1px solid {style['color']}33;">
                    {cat_name}
                </span>
                <span style="font-size: 11px; color: #64748b; font-weight: 500;">#{loc_id}</span>
            </div>
            <h4 style="margin: 0 0 6px 0; font-size: 15px; font-weight: 700; color: #0f172a; line-height: 1.3;">
                {name}
            </h4>
            {f'<p style="margin: 0 0 6px 0; font-size: 12px; color: #475569; line-height: 1.4;">{desc[:160]}{"..." if len(desc)>160 else ""}</p>' if desc else ''}
            {f'<div style="font-size: 11px; color: #334155; margin-bottom: 6px; background: #f8fafc; padding: 4px 8px; border-radius: 6px;"><strong>Floors:</strong> {floor}</div>' if floor else ''}
            {f'<div style="font-size: 11px; color: #64748b; margin-bottom: 8px;"><strong>Tags:</strong> {tags}</div>' if tags else ''}
            <div style="display: flex; gap: 6px; margin-top: 8px;">
                <button onclick="parent.openLocationDrawer({loc_id})" style="flex: 1; background: #2563EB; color: white; border: none; padding: 6px 10px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer;">
                    View Details
                </button>
                <button onclick="parent.setNavigationDestination({loc_id}, '{name}', {loc['centroid'][0]}, {loc['centroid'][1]})" style="background: #059669; color: white; border: none; padding: 6px 10px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer;">
                    Directions
                </button>
            </div>
        </div>
        """
        popup = folium.Popup(folium.Html(popup_html, script=True), max_width=320)
        tooltip = folium.Tooltip(f"<b>{name}</b><br><span style='color:{style['color']}'>● {cat_name}</span>", sticky=True)

        target_fg = category_groups.get(cat_name, category_groups['Other'])

        if loc['geom_type'] == 'Polygon':
            folium.Polygon(
                locations=coords,
                color=border_color,
                weight=weight,
                fill=True,
                fill_color=fill_color,
                fill_opacity=fill_opacity,
                popup=popup,
                tooltip=tooltip,
                smooth_factor=1.0
            ).add_to(target_fg)
            
            # Also add an icon marker at the polygon centroid for quick identification
            centroid = loc['centroid']
            folium.CircleMarker(
                location=centroid,
                radius=5,
                color=style['border_color'],
                fill=True,
                fill_color=style['color'],
                fill_opacity=0.9,
                tooltip=tooltip,
                popup=popup
            ).add_to(target_fg)

        else: # Point POI
            folium.CircleMarker(
                location=coords,
                radius=8,
                color="#FFFFFF",
                weight=2,
                fill=True,
                fill_color=style['color'],
                fill_opacity=0.95,
                popup=popup,
                tooltip=tooltip
            ).add_to(target_fg)

    # 5. Add Walking Pathways
    paths = WalkingPathModel.get_all()
    for path in paths:
        path_coords = path['coordinates']
        pname = path['name']
        dist = path.get('distance_meters', 0)
        
        path_tooltip = folium.Tooltip(f"<b>{pname}</b><br><span style='color:#059669'>Walking Path: {round(dist)} m</span>", sticky=True)
        path_popup = folium.Popup(f"<b>{pname}</b><br>Type: {path.get('path_type', 'Walkway')}<br>Length: {round(dist)} meters", max_width=250)
        
        folium.PolyLine(
            locations=path_coords,
            color="#10B981",
            weight=4,
            opacity=0.85,
            dash_array="6, 8",
            tooltip=path_tooltip,
            popup=path_popup
        ).add_to(path_group)

    # 6. Add all category FeatureGroups to map
    for fg in category_groups.values():
        fg.add_to(m)
    path_group.add_to(m)

    # 7. Add Layer Control
    folium.LayerControl(position='topright', collapsed=True).add_to(m)

    return m

def render_map_html(selected_category=None, highlight_id=None):
    """Render Folium map into HTML string."""
    m = create_campus_map(selected_category=selected_category, highlight_id=highlight_id)
    return m._repr_html_()
