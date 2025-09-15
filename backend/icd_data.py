#  ICD-10 dataset

ICD10_CODES = [
    {
        "code": "I10",
        "title": "Essential (primary) hypertension",
        "synonyms": ["hypertension", "high blood pressure", "hbp"],
        "chapter": "IX",
        "block": "I10-I16",
        "notes": ["Use as primary diagnosis when reason for encounter is hypertension."],
        "age_sex": {},
        "excludes1": ["I11", "I12", "I13", "I15"],
        "excludes2": []
    },
    {
        "code": "E11.9",
        "title": "Type 2 diabetes mellitus without complications",
        "synonyms": ["type 2 diabetes", "t2dm", "diabetes mellitus", "dm2"],
        "chapter": "IV",
        "block": "E11",
        "notes": ["Use combination codes if specific complications are documented (e.g., retinopathy)."],
        "age_sex": {},
        "excludes1": [],
        "excludes2": []
    },
    {
        "code": "H36.0",
        "title": "Diabetic retinopathy",
        "synonyms": ["retinopathy", "diabetic eye disease"],
        "chapter": "VII",
        "block": "H30-H36",
        "notes": ["Use with an appropriate diabetes code if not using a combination code in your local edition."],
        "age_sex": {},
        "excludes1": [],
        "excludes2": []
    },
    {
        "code": "J18.9",
        "title": "Pneumonia, unspecified organism",
        "synonyms": ["pneumonia", "pna", "chest infection"],
        "chapter": "X",
        "block": "J12-J18",
        "notes": [],
        "age_sex": {},
        "excludes1": [],
        "excludes2": []
    },
    {
        "code": "S72.0",
        "title": "Fracture of neck of femur",
        "synonyms": ["hip fracture", "neck of femur fracture", "NOF #", "#NOF"],
        "chapter": "XIX",
        "block": "S70-S79",
        "notes": ["Add external cause V-Y and place/activity if known."],
        "age_sex": {},
        "excludes1": [],
        "excludes2": []
    },
    {
        "code": "O80",
        "title": "Single spontaneous delivery",
        "synonyms": ["normal delivery", "vaginal delivery", "labour", "labor"],
        "chapter": "XV",
        "block": "O80-O84",
        "notes": ["Use for maternal delivery encounters."],
        "age_sex": {"sex": "F", "min_age": 12, "max_age": 55},
        "excludes1": [],
        "excludes2": []
    },
    {
        "code": "Z00.0",
        "title": "General medical examination",
        "synonyms": ["check up", "check-up", "annual exam", "wellness"],
        "chapter": "XXI",
        "block": "Z00-Z13",
        "notes": ["Encounters for general exam without complaint."],
        "age_sex": {},
        "excludes1": [],
        "excludes2": []
    }
]


BILLING_ITEMS = [
    {"billing_code": "CONS001", "scheme": "DEMO", "description": "Consultation (standard)", "price": 500.00, "unit": "each", "modifiers_allowed": []},
    {"billing_code": "PROC001", "scheme": "DEMO", "description": "Hip X-ray", "price": 800.00, "unit": "each", "modifiers_allowed": []},
    {"billing_code": "PROC002", "scheme": "DEMO", "description": "Normal vaginal delivery package", "price": 7500.00, "unit": "package", "modifiers_allowed": []},
]


ICD_TO_BILLING = {
    "I10": ["CONS001"],
    "E11.9": ["CONS001"],
    "H36.0": ["CONS001"],
    "J18.9": ["CONS001"],
    "S72.0": ["CONS001", "PROC001"],
    "O80": ["CONS001", "PROC002"],
    "Z00.0": ["CONS001"],
}


BILLING_LOOKUP = { (x["billing_code"], x["scheme"]): x for x in BILLING_ITEMS }
BILLING_BY_CODE = { x["billing_code"]: x for x in BILLING_ITEMS }
ICD_LOOKUP = { x["code"]: x for x in ICD10_CODES }
