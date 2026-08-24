# Campus Compass - Configuration & Constants

# SRMIST Kattankulathur Campus Center Coordinates
CAMPUS_CENTER_LAT = 12.8231
CAMPUS_CENTER_LNG = 80.0425
DEFAULT_ZOOM = 17
MIN_ZOOM = 15
MAX_ZOOM = 19

# Campus Boundaries (Bounding Box for SRMIST KTR)
CAMPUS_BOUNDS = [
    [12.8150, 80.0350], # South-West
    [12.8310, 80.0520]  # North-East
]

# Category definitions with vibrant color palette & icons
CATEGORIES = {
    "Academic": {
        "color": "#2563EB",        # Royal Blue
        "fill_color": "#3B82F6",
        "fill_opacity": 0.45,
        "border_color": "#1D4ED8",
        "border_weight": 2.5,
        "icon": "graduation-cap",
        "badge_bg": "#EFF6FF",
        "badge_text": "#1D4ED8"
    },
    "Hostel": {
        "color": "#059669",        # Emerald Green
        "fill_color": "#10B981",
        "fill_opacity": 0.45,
        "border_color": "#047857",
        "border_weight": 2.5,
        "icon": "bed",
        "badge_bg": "#ECFDF5",
        "badge_text": "#047857"
    },
    "Food": {
        "color": "#D97706",        # Amber / Orange
        "fill_color": "#F59E0B",
        "fill_opacity": 0.50,
        "border_color": "#B45309",
        "border_weight": 2.5,
        "icon": "utensils",
        "badge_bg": "#FFFBEB",
        "badge_text": "#B45309"
    },
    "Medical": {
        "color": "#DC2626",        # Crimson Red
        "fill_color": "#EF4444",
        "fill_opacity": 0.50,
        "border_color": "#B91C1C",
        "border_weight": 2.5,
        "icon": "hospital",
        "badge_bg": "#FEF2F2",
        "badge_text": "#B91C1C"
    },
    "Sports": {
        "color": "#7C3AED",        # Purple / Violet
        "fill_color": "#8B5CF6",
        "fill_opacity": 0.40,
        "border_color": "#6D28D9",
        "border_weight": 2.5,
        "icon": "running",
        "badge_bg": "#F5F3FF",
        "badge_text": "#6D28D9"
    },
    "Services": {
        "color": "#DB2777",        # Pink / Magenta (Library, Admin, ATM)
        "fill_color": "#EC4899",
        "fill_opacity": 0.45,
        "border_color": "#BE185D",
        "border_weight": 2.5,
        "icon": "landmark",
        "badge_bg": "#FDF2F8",
        "badge_text": "#BE185D"
    },
    "Transport": {
        "color": "#0891B2",        # Cyan / Teal (Gates, Bus Bay, Station)
        "fill_color": "#06B6D4",
        "fill_opacity": 0.45,
        "border_color": "#0E7490",
        "border_weight": 2.5,
        "icon": "bus",
        "badge_bg": "#ECFEFF",
        "badge_text": "#0E7490"
    },
    "Parking": {
        "color": "#4B5563",        # Slate Gray
        "fill_color": "#6B7280",
        "fill_opacity": 0.40,
        "border_color": "#374151",
        "border_weight": 2.0,
        "icon": "parking",
        "badge_bg": "#F3F4F6",
        "badge_text": "#374151"
    },
    "Other": {
        "color": "#64748B",
        "fill_color": "#94A3B8",
        "fill_opacity": 0.40,
        "border_color": "#475569",
        "border_weight": 2.0,
        "icon": "map-pin",
        "badge_bg": "#F8FAFC",
        "badge_text": "#475569"
    }
}
