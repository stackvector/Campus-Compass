import json
from database import init_db, get_db_connection
from models import LocationModel, WalkingPathModel

SRM_LOCATIONS = [
    # ACADEMIC BUILDINGS (POLYGONS)
    {
        "name": "Tech Park (TP)",
        "category": "Academic",
        "tags": "CSE, IT, Computing, Labs, Auditorium, Placement Cell",
        "description": "15-story iconic glass-facade computing hub housing the Department of Computer Science & Engineering, Information Technology, Software Engineering labs, and placement interview halls.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8254, 80.0448],
            [12.8254, 80.0458],
            [12.8242, 80.0458],
            [12.8242, 80.0448]
        ],
        "floor_info": "15 Floors (Ground: Placement cell, 1st-7th: CSE, 8th-12th: IT/CINTEL, 13th-15th: Advanced Research Labs)",
        "metadata": {"open_hours": "08:00 AM - 07:30 PM", "capacity": "5000+ students", "wifi": "SRM-Campus-WiFi"}
    },
    {
        "name": "University Building (UB)",
        "category": "Academic",
        "tags": "Admin, VC Office, Dean, Admissions, Exam Cell, Seminar Halls",
        "description": "16-story main administrative and academic landmark of SRMIST. Houses the Vice Chancellor's office, Registrar, Controller of Examinations, MBA department, and grand auditorium.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8241, 80.0430],
            [12.8241, 80.0440],
            [12.8231, 80.0440],
            [12.8231, 80.0430]
        ],
        "floor_info": "16 Floors (Ground: Info Desk & Admissions, 1st-3rd: Exam & Admin, 4th-8th: Management / MBA, 9th-16th: Faculty & Conference)",
        "metadata": {"open_hours": "08:30 AM - 05:30 PM", "contact": "044-27417000"}
    },
    {
        "name": "Bioengineering Block",
        "category": "Academic",
        "tags": "Biotech, Biomedical, Nanotechnology, Genetics, Research Labs",
        "description": "Modern facility dedicated to biotechnology, genetic engineering, biomedical engineering, and high-end wet labs.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8232, 80.0444],
            [12.8232, 80.0453],
            [12.8224, 80.0453],
            [12.8224, 80.0444]
        ],
        "floor_info": "7 Floors with specialized biocontainment and tissue culture laboratories",
        "metadata": {"open_hours": "08:30 AM - 06:00 PM"}
    },
    {
        "name": "Mechanical Sciences Block (MEC)",
        "category": "Academic",
        "tags": "Mechanical, Automobile, Aerospace, Mechatronics, CAD Lab",
        "description": "Comprehensive engineering complex housing mechanical, automobile, and aerospace design labs, workshops, wind tunnels, and student racing teams.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8226, 80.0425],
            [12.8226, 80.0435],
            [12.8218, 80.0435],
            [12.8218, 80.0425]
        ],
        "floor_info": "6 Floors + Ground Workshop bays",
        "metadata": {"open_hours": "08:30 AM - 05:30 PM"}
    },
    {
        "name": "Electrical Sciences Block (ESB)",
        "category": "Academic",
        "tags": "ECE, EEE, ICE, VLSI, Embedded Systems, Robotics",
        "description": "State-of-the-art facility for Electronics & Communication, Electrical & Electronics, and Instrumentation engineering departments.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8230, 80.0416],
            [12.8230, 80.0424],
            [12.8222, 80.0424],
            [12.8222, 80.0416]
        ],
        "floor_info": "6 Floors with IEEE Student Branch and IoT makerspace",
        "metadata": {"open_hours": "08:30 AM - 06:00 PM"}
    },
    {
        "name": "School of Architecture & Interior Design (SAID)",
        "category": "Academic",
        "tags": "Architecture, Interior Design, Studios, Model Making, Exhibition",
        "description": "Distinctive architectural marvel housing expansive drafting studios, 3D printing labs, materials museum, and open jury courts.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8217, 80.0436],
            [12.8217, 80.0446],
            [12.8210, 80.0446],
            [12.8210, 80.0436]
        ],
        "floor_info": "4 Floors with central open-air atrium",
        "metadata": {"open_hours": "08:00 AM - 07:00 PM"}
    },

    # SERVICES & LIBRARIES
    {
        "name": "SRM Central Library",
        "category": "Services",
        "tags": "Library, Books, Study Rooms, Digital Library, IEEE, AC Hall",
        "description": "Four-story air-conditioned knowledge hub with over 150,000 volumes, 500+ subscribed journals, silent reading zones, and 24/7 digital resource access.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8237, 80.0426],
            [12.8237, 80.0432],
            [12.8230, 80.0432],
            [12.8230, 80.0426]
        ],
        "floor_info": "4 Floors (Ground: Circulation & Reference, 1st: Engineering, 2nd: Periodicals & Reading, 3rd: Digital Library & Media)",
        "metadata": {"open_hours": "08:00 AM - 10:00 PM (Extended during exams)", "wifi": "Available"}
    },
    {
        "name": "SRM Medical College Hospital & Research Centre",
        "category": "Medical",
        "tags": "Hospital, Emergency, Casualty, OPD, Pharmacy, Doctors",
        "description": "1200-bed multi-specialty tertiary care teaching hospital providing 24/7 trauma emergency, intensive care units, and specialty clinics.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8212, 80.0375],
            [12.8212, 80.0396],
            [12.8198, 80.0396],
            [12.8198, 80.0375]
        ],
        "floor_info": "Multi-block 7-floor healthcare hospital",
        "metadata": {"open_hours": "24/7 Emergency & Casualty", "contact": "044-47432345"}
    },
    {
        "name": "SRM College of Pharmacy",
        "category": "Medical",
        "tags": "Pharmacy, Drug Research, Pharmacology Labs, Chemistry",
        "description": "Premier pharmaceutical education and drug research complex.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8212, 80.0398],
            [12.8212, 80.0407],
            [12.8204, 80.0407],
            [12.8204, 80.0398]
        ],
        "floor_info": "5 Floors with GMP pilot plant",
        "metadata": {"open_hours": "08:30 AM - 05:00 PM"}
    },

    # HOSTELS (POLYGONS)
    {
        "name": "Paari & Kaari Hostel",
        "category": "Hostel",
        "tags": "Boys Hostel, Mess, Gym, Common Room, Wi-Fi",
        "description": "Twin boys hostel complex with attached dining hall, recreation areas, badminton courts, and laundry service.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8264, 80.0433],
            [12.8264, 80.0443],
            [12.8256, 80.0443],
            [12.8256, 80.0433]
        ],
        "floor_info": "9 Floors, Single/Double/Triple sharing rooms",
        "metadata": {"curfew": "09:30 PM", "capacity": "1800 Students"}
    },
    {
        "name": "Oori Hostel",
        "category": "Hostel",
        "tags": "Boys Hostel, Dining, Study Hall, Wi-Fi",
        "description": "Modern multi-story boys residence located close to the central hostel dining complex.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8270, 80.0441],
            [12.8270, 80.0450],
            [12.8262, 80.0450],
            [12.8262, 80.0441]
        ],
        "floor_info": "10 Floors, AC and Non-AC room options",
        "metadata": {"curfew": "09:30 PM"}
    },
    {
        "name": "Adhiyaman Hostel",
        "category": "Hostel",
        "tags": "Boys Hostel, Junior Hostels, Mess",
        "description": "Dedicated first-year undergraduate boys hostel with high security and quiet study zones.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8275, 80.0425],
            [12.8275, 80.0435],
            [12.8267, 80.0435],
            [12.8267, 80.0425]
        ],
        "floor_info": "8 Floors",
        "metadata": {"curfew": "09:00 PM"}
    },
    {
        "name": "Nelson Mandela Hostel",
        "category": "Hostel",
        "tags": "Boys Hostel, NRI, International, AC Rooms, Food Court",
        "description": "Premium multi-story residential tower for international and NRI students with en-suite bathrooms and fitness centre.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8260, 80.0455],
            [12.8260, 80.0465],
            [12.8251, 80.0465],
            [12.8251, 80.0455]
        ],
        "floor_info": "12 Floors, Air Conditioned suites",
        "metadata": {"curfew": "10:00 PM"}
    },
    {
        "name": "Sanjeevi Hostel (Girls)",
        "category": "Hostel",
        "tags": "Girls Hostel, High Security, Dining, Garden, Wi-Fi",
        "description": "Secure girls residential building surrounded by landscaped gardens, indoor games lounge, and separate dining mess.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8223, 80.0458],
            [12.8223, 80.0468],
            [12.8214, 80.0468],
            [12.8214, 80.0458]
        ],
        "floor_info": "9 Floors, biometric access control",
        "metadata": {"curfew": "07:00 PM"}
    },
    {
        "name": "Meenakshi / Senbagam Hostel (Girls)",
        "category": "Hostel",
        "tags": "Girls Hostel, Senior Block, AC Rooms",
        "description": "Spacious girls residence complex with attached study library and round-the-clock wardens.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8213, 80.0455],
            [12.8213, 80.0464],
            [12.8205, 80.0464],
            [12.8205, 80.0455]
        ],
        "floor_info": "8 Floors",
        "metadata": {"curfew": "07:00 PM"}
    },

    # SPORTS & RECREATION (POLYGONS)
    {
        "name": "SRM Directorate of Sports - Oval Ground",
        "category": "Sports",
        "tags": "Cricket Ground, Running Track, Football, Athletics, Pavilion",
        "description": "Standard 400m synthetic athletic running track, floodlit cricket ground, football pitch, and spectator pavilion.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8248, 80.0396],
            [12.8248, 80.0411],
            [12.8236, 80.0411],
            [12.8236, 80.0396]
        ],
        "floor_info": "Outdoor sports complex with open spectator stands",
        "metadata": {"open_hours": "05:30 AM - 08:00 PM"}
    },
    {
        "name": "SRM Indoor Stadium & Gymnasium",
        "category": "Sports",
        "tags": "Indoor Stadium, Basketball, Badminton, Gym, Table Tennis, Squash",
        "description": "Air-conditioned multi-purpose indoor sports stadium with wooden basketball courts, 6 badminton courts, and modern strength gym.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8254, 80.0408],
            [12.8254, 80.0416],
            [12.8246, 80.0416],
            [12.8246, 80.0408]
        ],
        "floor_info": "2 Floors with spectator gallery for 1500 people",
        "metadata": {"open_hours": "06:00 AM - 09:00 PM"}
    },

    # PARKING & TRANSPORT (POLYGONS)
    {
        "name": "SRM Main Bus Bay & Student Parking",
        "category": "Parking",
        "tags": "Bus Bay, Two Wheeler Parking, Car Parking, SRM Buses",
        "description": "Central transport hub for over 150 university fleet buses connecting Chennai city, plus dedicated student bike parking slots.",
        "geom_type": "Polygon",
        "coordinates": [
            [12.8220, 80.0408],
            [12.8220, 80.0418],
            [12.8211, 80.0418],
            [12.8211, 80.0408]
        ],
        "floor_info": "Paved ground transport bay with shelter canopy",
        "metadata": {"bus_timing": "Departures 04:30 PM - 05:30 PM"}
    },

    # FOOD & DINING (POINTS & POIs)
    {
        "name": "Java Canteen",
        "category": "Food",
        "tags": "Canteen, South Indian, Dosa, Thali, Snacks, Chai, Fresh Juice",
        "description": "Popular campus culinary hub famous for crispy dosas, meals, fresh juices, and student meetups between UB and Hostels.",
        "geom_type": "Point",
        "coordinates": [12.8239, 80.0441],
        "floor_info": "Ground Floor outdoor & indoor dining hall",
        "metadata": {"open_hours": "07:30 AM - 09:30 PM", "popular_item": "Ghee Roast & Cold Coffee"}
    },
    {
        "name": "Tech Park Food Court",
        "category": "Food",
        "tags": "Food Court, Fast Food, Burgers, Rolls, Shawarma, Beverages",
        "description": "Multi-brand food court located at Tech Park ground floor featuring Subway, waffles, shawarma, chaat, and artisan coffee.",
        "geom_type": "Point",
        "coordinates": [12.8247, 80.0457],
        "floor_info": "Ground Floor, Tech Park Courtyard",
        "metadata": {"open_hours": "08:30 AM - 08:30 PM"}
    },
    {
        "name": "Gazebo Canteen & CCD Corner",
        "category": "Food",
        "tags": "Coffee, Sandwiches, Pastries, Hangout Spot, Shaded Seating",
        "description": "Serene open-air gazebo garden cafe serving espresso, iced coffees, paninis, and quick bites.",
        "geom_type": "Point",
        "coordinates": [12.8233, 80.0438],
        "floor_info": "Garden Gazebo beside UB",
        "metadata": {"open_hours": "08:00 AM - 08:00 PM"}
    },
    {
        "name": "Hospital Canteen",
        "category": "Food",
        "tags": "Hospital Food, Healthy Meals, Fruits, Diet Meals",
        "description": "Hygienic 24/7 cafeteria providing healthy meals, diet juices, and quick snacks near the hospital.",
        "geom_type": "Point",
        "coordinates": [12.8208, 80.0388],
        "floor_info": "Ground Floor, SRM Hospital Block",
        "metadata": {"open_hours": "24/7"}
    },

    # GATES & ENTRANCES (POINTS)
    {
        "name": "SRM Main Gate (GST Road)",
        "category": "Transport",
        "tags": "Main Gate, GST Road, Security, Entry, Exit",
        "description": "Principal grand entrance to SRMIST campus on Chennai-Trichy National Highway (GST Road).",
        "geom_type": "Point",
        "coordinates": [12.8210, 80.0422],
        "floor_info": "Ground Entry Checkpoint",
        "metadata": {"security": "24/7 Guarded"}
    },
    {
        "name": "Potheri Railway Station Gate",
        "category": "Transport",
        "tags": "Potheri Station, Local Train, Pedestrian Gate, Commuters",
        "description": "Fast-track pedestrian gate connecting SRMIST campus directly to Potheri Suburban Railway Station footbridge.",
        "geom_type": "Point",
        "coordinates": [12.8253, 80.0475],
        "floor_info": "Pedestrian Gate & Turnstiles",
        "metadata": {"railway_connect": "Suburban trains to Chennai Central & Beach"}
    },
    {
        "name": "University Arch Gate",
        "category": "Transport",
        "tags": "Arch Gate, Sports Ground Entrance, West Campus Gate",
        "description": "Western campus portal providing access to sports oval ground and medical research block.",
        "geom_type": "Point",
        "coordinates": [12.8225, 80.0409],
        "floor_info": "Gate Checkpoint",
        "metadata": {"open_hours": "06:00 AM - 10:00 PM"}
    },

    # ATMS & SERVICES (POINTS)
    {
        "name": "Indian Bank & ATM (UB Branch)",
        "category": "Services",
        "tags": "Bank, ATM, Cash Deposit, University Branch, Fee Counter",
        "description": "Full-service on-campus Indian Bank branch with 3 round-the-clock ATM and Cash Deposit machines.",
        "geom_type": "Point",
        "coordinates": [12.8234, 80.0435],
        "floor_info": "UB Ground Floor Wing A",
        "metadata": {"atm_available": "24/7", "branch_timing": "10:00 AM - 04:00 PM"}
    },
    {
        "name": "SBI ATM (Tech Park)",
        "category": "Services",
        "tags": "ATM, Cash Withdrawal, Tech Park",
        "description": "State Bank of India 24/7 ATM kiosk near Tech Park entrance.",
        "geom_type": "Point",
        "coordinates": [12.8245, 80.0450],
        "floor_info": "Tech Park North Entrance",
        "metadata": {"atm_available": "24/7"}
    },
    {
        "name": "Campus Post Office & Courier Desk",
        "category": "Services",
        "tags": "Post Office, Speed Post, Parcels, Courier Service",
        "description": "Sub-post office handling postal services, speed post, and delivery parcel collections for students.",
        "geom_type": "Point",
        "coordinates": [12.8228, 80.0436],
        "floor_info": "Ground Floor near MEC block",
        "metadata": {"open_hours": "09:00 AM - 04:30 PM"}
    }
]

SRM_WALKING_PATHS = [
    {
        "name": "Central Campus Spine (Main Gate -> UB -> Tech Park)",
        "path_type": "Main Avenue",
        "coordinates": [
            [12.8210, 80.0422],
            [12.8221, 80.0428],
            [12.8231, 80.0434],
            [12.8239, 80.0441],
            [12.8247, 80.0449],
            [12.8252, 80.0454]
        ]
    },
    {
        "name": "Library & Science Walkway (UB -> Library -> ESB -> MEC)",
        "path_type": "Covered Walkway",
        "coordinates": [
            [12.8235, 80.0434],
            [12.8234, 80.0429],
            [12.8227, 80.0420],
            [12.8222, 80.0428]
        ]
    },
    {
        "name": "North Hostel Promenade (Tech Park -> Paari/Kaari -> Oori)",
        "path_type": "Pedestrian Walkway",
        "coordinates": [
            [12.8248, 80.0452],
            [12.8257, 80.0446],
            [12.8262, 80.0438],
            [12.8268, 80.0445],
            [12.8273, 80.0432]
        ]
    },
    {
        "name": "Potheri Station Express Link (Tech Park -> Potheri Gate)",
        "path_type": "Pedestrian Walkway",
        "coordinates": [
            [12.8248, 80.0456],
            [12.8251, 80.0463],
            [12.8253, 80.0475]
        ]
    },
    {
        "name": "Hospital & Sports Avenue (Main Gate -> Arch Gate -> Hospital)",
        "path_type": "Main Avenue",
        "coordinates": [
            [12.8210, 80.0422],
            [12.8218, 80.0412],
            [12.8225, 80.0409],
            [12.8238, 80.0404],
            [12.8210, 80.0388],
            [12.8205, 80.0385]
        ]
    },
    {
        "name": "Girls Hostel Pathway (UB -> Bioengineering -> Sanjeevi)",
        "path_type": "Pedestrian Walkway",
        "coordinates": [
            [12.8231, 80.0436],
            [12.8228, 80.0446],
            [12.8220, 80.0460],
            [12.8210, 80.0460]
        ]
    }
]

def seed_database(force_reset=False):
    """Seed the database with rich SRMIST Kattankulathur campus data."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM locations")
    count = cursor.fetchone()['count']
    
    if count > 0 and not force_reset:
        print(f"Database already contains {count} locations. Skipping seed.")
        conn.close()
        return
    
    if force_reset:
        cursor.execute("DELETE FROM locations")
        cursor.execute("DELETE FROM walking_paths")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='locations' OR name='walking_paths'")
        conn.commit()
        print("Existing data wiped for clean re-seed.")
        
    conn.close()

    print(f"Seeding {len(SRM_LOCATIONS)} SRMIST campus locations...")
    for loc in SRM_LOCATIONS:
        LocationModel.create(
            name=loc['name'],
            category=loc['category'],
            coordinates=loc['coordinates'],
            geom_type=loc['geom_type'],
            tags=loc.get('tags', ''),
            description=loc.get('description', ''),
            floor_info=loc.get('floor_info', ''),
            metadata=loc.get('metadata', {})
        )
        
    print(f"Seeding {len(SRM_WALKING_PATHS)} SRMIST walking paths...")
    for p in SRM_WALKING_PATHS:
        WalkingPathModel.create(
            name=p['name'],
            coordinates=p['coordinates'],
            path_type=p.get('path_type', 'Walkway')
        )
        
    print("Seed complete! Campus Compass is ready.")

if __name__ == "__main__":
    seed_database(force_reset=True)
