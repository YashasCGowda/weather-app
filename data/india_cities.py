"""
data/india_cities.py
====================
All major Indian cities + All Bangalore areas with exact lat/lon coordinates.
Bangalore areas use hardcoded coordinates so geocoding never fails.
"""

# ── Bangalore areas with EXACT coordinates ────────────────────────────────────
# These are used directly — no API geocoding needed, so they ALWAYS work.
BANGALORE_COORDS = {
    "Whitefield":        (12.9698, 77.7500),
    "Electronic City":   (12.8399, 77.6770),
    "Koramangala":       (12.9352, 77.6245),
    "Indiranagar":       (12.9784, 77.6408),
    "Jayanagar":         (12.9308, 77.5838),
    "Marathahalli":      (12.9591, 77.6972),
    "HSR Layout":        (12.9116, 77.6473),
    "BTM Layout":        (12.9165, 77.6101),
    "Malleshwaram":      (13.0035, 77.5682),
    "Rajajinagar":       (12.9916, 77.5558),
    "Hebbal":            (13.0350, 77.5970),
    "Yelahanka":         (13.1007, 77.5963),
    "Bannerghatta":      (12.8002, 77.5773),
    "JP Nagar":          (12.9063, 77.5857),
    "Banashankari":      (12.9253, 77.5468),
    "Vijayanagar":       (12.9719, 77.5346),
    "Sadashivanagar":    (13.0084, 77.5800),
    "Basavanagudi":      (12.9426, 77.5748),
    "RT Nagar":          (13.0213, 77.5946),
    "Nagarbhavi":        (12.9615, 77.5106),
    "Kengeri":           (12.9088, 77.4836),
    "Peenya":            (13.0284, 77.5198),
    "Yeshwanthpur":      (13.0208, 77.5455),
    "KR Puram":          (13.0050, 77.6960),
    "Mahadevapura":      (12.9928, 77.7053),
    "Bellandur":         (12.9257, 77.6770),
    "Sarjapur":          (12.8605, 77.7842),
    "Varthur":           (12.9393, 77.7490),
    "Hennur":            (13.0435, 77.6395),
    "CV Raman Nagar":    (12.9916, 77.6626),
    "Shivajinagar":      (12.9851, 77.6009),
    "MG Road":           (12.9757, 77.6094),
    "Brigade Road":      (12.9718, 77.6086),
    "Ulsoor":            (12.9825, 77.6201),
    "Frazer Town":       (12.9897, 77.6184),
    "Banaswadi":         (13.0154, 77.6488),
    "Hoodi":             (12.9978, 77.7119),
    "Brookefield":       (12.9764, 77.7122),
    "Kadugodi":          (12.9910, 77.7567),
    "Doddaballapur":     (13.2950, 77.5370),
    "Anekal":            (12.7109, 77.6951),
    "Devanahalli":       (13.2489, 77.7143),
    "Hoskote":           (13.0705, 77.7979),
    "Nelamangala":       (13.0980, 77.3969),
    "Magadi Road":       (12.9671, 77.4961),
    "Tumkur Road":       (13.0450, 77.5030),
    "Old Airport Road":  (12.9716, 77.6412),
    "Outer Ring Road":   (12.9353, 77.6869),
}

# List for display (just area names, not "Area, Bangalore")
BANGALORE_AREAS = list(BANGALORE_COORDS.keys())

# ── India cities (search by city name — these work fine with geocoding) ────────
INDIA_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Surat", "Jaipur",
    "Lucknow", "Bhopal", "Patna", "Bhubaneswar", "Thiruvananthapuram",
    "Guwahati", "Ranchi", "Raipur", "Chandigarh", "Dehradun",
    "Shimla", "Nagpur", "Indore", "Thane", "Visakhapatnam",
    "Nashik", "Faridabad", "Meerut", "Rajkot", "Varanasi",
    "Agra", "Ludhiana", "Amritsar", "Prayagraj", "Vadodara",
    "Coimbatore", "Madurai", "Tiruchirappalli", "Kanpur", "Noida",
    "Gurgaon", "Ghaziabad", "Kolhapur", "Aurangabad", "Solapur",
    "Jodhpur", "Kota", "Bikaner", "Udaipur", "Mysore",
    "Mangalore", "Hubli", "Belgaum", "Kochi", "Kozhikode",
    "Thrissur", "Kollam", "Warangal", "Vijayawada", "Guntur",
    "Tirupati", "Bilaspur", "Dhanbad", "Jamshedpur", "Jabalpur",
    "Gwalior", "Ujjain", "Gorakhpur", "Bareilly", "Aligarh",
    "Howrah", "Durgapur", "Siliguri", "Asansol", "Saharanpur",
    "Mathura", "Salem", "Erode", "Tirunelveli", "Puducherry",
    "Ajmer", "Alwar", "Bhilwara", "Sikar", "Amravati",
    "Latur", "Nanded", "Manali", "Dharamshala", "Haridwar",
    "Rishikesh", "Nainital", "Ooty", "Kodaikanal", "Munnar",
    "Port Blair", "Panaji", "Daman",
]

INDIA_STATES = {
    "Karnataka": ["Bangalore", "Mysore", "Mangalore", "Hubli", "Belgaum", "Davangere"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Kolhapur"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Puducherry"],
    "Telangana": ["Hyderabad", "Warangal", "Karimnagar", "Nizamabad"],
    "Andhra Pradesh": ["Vijayawada", "Visakhapatnam", "Tirupati", "Guntur"],
    "Delhi NCR": ["Delhi", "Noida", "Gurgaon", "Faridabad", "Ghaziabad"],
    "Uttar Pradesh": ["Lucknow", "Agra", "Kanpur", "Varanasi", "Prayagraj", "Meerut"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
    "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Siliguri"],
    "Punjab": ["Chandigarh", "Ludhiana", "Amritsar"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kollam"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Ujjain"],
    "Bihar": ["Patna", "Gaya", "Bhagalpur"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela"],
    "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad"],
    "Assam": ["Guwahati", "Silchar", "Dibrugarh"],
    "Himachal Pradesh": ["Shimla", "Manali", "Dharamshala"],
    "Uttarakhand": ["Dehradun", "Haridwar", "Rishikesh", "Nainital"],
}
