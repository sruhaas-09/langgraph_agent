# ==========================================
# UNIVERSITY VERIFICATION RULES
# ==========================================

verification_rules = {

    "new_affiliation": {

        "faculty": {
            "minimum_faculty_count": 30,
            "minimum_phd_faculty": 10
        },

        "infrastructure": {
            "minimum_laboratories": 5,
            "minimum_classrooms": 20,
            "library_required": True
        },

        "registration": {
            "valid_registration_required": True
        }
    },

    "renewal": {

        "faculty": {
            "minimum_faculty_count": 30,
            "minimum_phd_faculty": 10
        },

        "infrastructure": {
            "minimum_laboratories": 5,
            "minimum_classrooms": 20,
            "library_required": True
        },

        "registration": {
            "valid_registration_required": True
        },

        "affiliation_certificate": {
            "valid_certificate_required": True
        },

        "compliance_report": {
            "minimum_compliance_percentage": 90,
            "maximum_pending_violations": 0
        }
    }
}


# ==========================================
# COLLEGE APPLICATIONS
# ==========================================

applications = {

    # Application 1: All requirements satisfied

    "APP-101": {

        "college_name": "ABC Engineering College",

        "application_type": "new_affiliation",

        "status": "PENDING",

        "documents": [

            {
                "document_id": "DOC-101",

                "document_type": "faculty",

                "data": {
                    "college_name": "ABC Engineering College",
                    "faculty_count": 35,
                    "phd_faculty": 12
                }
            },

            {
                "document_id": "DOC-102",

                "document_type": "infrastructure",

                "data": {
                    "college_name": "ABC Engineering College",
                    "laboratories": 6,
                    "classrooms": 25,
                    "library": True
                }
            },

            {
                "document_id": "DOC-103",

                "document_type": "registration",

                "data": {
                    "college_name": "ABC Engineering College",
                    "registration_number": "REG-1001",
                    "expiry_date": "2035-06-30"
                }
            }
        ]
    },


    # Application 2: Missing faculty document

    "APP-102": {

        "college_name": "XYZ Engineering College",

        "application_type": "new_affiliation",

        "status": "PENDING",

        "documents": [

            {
                "document_id": "DOC-201",

                "document_type": "infrastructure",

                "data": {
                    "college_name": "XYZ Engineering College",
                    "laboratories": 7,
                    "classrooms": 30,
                    "library": True
                }
            },

            {
                "document_id": "DOC-202",

                "document_type": "registration",

                "data": {
                    "college_name": "XYZ Engineering College",
                    "registration_number": "REG-2001",
                    "expiry_date": "2035-06-30"
                }
            }
        ]
    },


    # Application 3: Insufficient faculty

    "APP-103": {

        "college_name": "PQR Engineering College",

        "application_type": "new_affiliation",

        "status": "PENDING",

        "documents": [

            {
                "document_id": "DOC-301",

                "document_type": "faculty",

                "data": {
                    "college_name": "PQR Engineering College",
                    "faculty_count": 24,
                    "phd_faculty": 8
                }
            },

            {
                "document_id": "DOC-302",

                "document_type": "infrastructure",

                "data": {
                    "college_name": "PQR Engineering College",
                    "laboratories": 6,
                    "classrooms": 25,
                    "library": True
                }
            },

            {
                "document_id": "DOC-303",

                "document_type": "registration",

                "data": {
                    "college_name": "PQR Engineering College",
                    "registration_number": "REG-3001",
                    "expiry_date": "2035-06-30"
                }
            }
        ]
    },


    # Application 4: Expired registration

    "APP-104": {

        "college_name": "LMN Engineering College",

        "application_type": "new_affiliation",

        "status": "PENDING",

        "documents": [

            {
                "document_id": "DOC-401",

                "document_type": "faculty",

                "data": {
                    "college_name": "LMN Engineering College",
                    "faculty_count": 40,
                    "phd_faculty": 15
                }
            },

            {
                "document_id": "DOC-402",

                "document_type": "infrastructure",

                "data": {
                    "college_name": "LMN Engineering College",
                    "laboratories": 8,
                    "classrooms": 30,
                    "library": True
                }
            },

            {
                "document_id": "DOC-403",

                "document_type": "registration",

                "data": {
                    "college_name": "LMN Engineering College",
                    "registration_number": "REG-4001",
                    "expiry_date": "2022-01-01"
                }
            }
        ]
    },


    # Application 5: Valid renewal application

    "APP-105": {

        "college_name": "CMR Engineering College",

        "application_type": "renewal",

        "status": "PENDING",

        "documents": [

            {
                "document_id": "DOC-501",

                "document_type": "faculty",

                "data": {
                    "college_name": "CMR Engineering College",
                    "faculty_count": 50,
                    "phd_faculty": 20
                }
            },

            {
                "document_id": "DOC-502",

                "document_type": "infrastructure",

                "data": {
                    "college_name": "CMR Engineering College",
                    "laboratories": 10,
                    "classrooms": 35,
                    "library": True
                }
            },

            {
                "document_id": "DOC-503",

                "document_type": "registration",

                "data": {
                    "college_name": "CMR Engineering College",
                    "registration_number": "REG-5001",
                    "expiry_date": "2035-06-30"
                }
            },

            {
                "document_id": "DOC-504",

                "document_type": "affiliation_certificate",

                "data": {
                    "college_name": "CMR Engineering College",
                    "certificate_number": "AFF-5001",
                    "expiry_date": "2034-06-30"
                }
            },

            {
                "document_id": "DOC-505",

                "document_type": "compliance_report",

                "data": {
                    "college_name": "CMR Engineering College",
                    "compliance_percentage": 95,
                    "pending_violations": 0
                }
            }
        ]
    }
}


