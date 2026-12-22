from datetime import date
import json

from langgraph.graph import StateGraph, START, END

from langgraph.types import Send, Command

from database import applications, verification_rules

from schemas import InputState, OverallState, WorkerState, VerificationResult, Finding

WORKER_MAPPING = {
    "faculty": "faculty_worker",

    "infrastructure": "infrastructure_worker",
    
    "registration": "registration_worker",
    
    "affiliation_certificate": "affiliation_worker",
    
    "compliance_report": "compliance_worker",
}


def search_application_id(state: InputState):
    
    print("\nSearching application...")
    
    application_id = state["application_id"]
    
    application = applications.get(application_id)
    
    if application is None:
    
        return {
    
            "application_found": False,
    
            "error": "Application not found",
    
            "recommendation": "NOT_FOUND",
    
            "reason": "Invalid application ID",
        }
    
    print("Application found successfully")
    
    return {"application_found": True, "application_data": application}


def route_application(state: OverallState):
    
    if state["application_found"]:
    
        return "orchestrator"

    return "finish"


def orchestrator(state: OverallState) -> Command:

    
    print("\nOrchestrator started...")
    
    application_id = state["application_id"]
    
    application = state["application_data"]
    
    application_type = application["application_type"]
    
    documents = application["documents"]
    
    # Retrieve corresponding university rules
    
    rules = verification_rules.get(application_type)
    
    # Handle unsupported application types
    
    if not rules:
    
        return Command(
            update={"recommendation": "HOLD", "reason": "Unsupported application type"},
            goto=END,
        )
    # Organize documents according to their type
    
    submitted_documents = {}
    
    duplicate_documents = []
    
    for document in documents:
    
        document_type = document["document_type"]

        if document_type in submitted_documents:
    
            duplicate_documents.append(document_type)
    
            submitted_documents[document_type] = document

    # Identify missing mandatory documents
    missing_documents = [
        document_type
        for document_type in rules
        if document_type not in submitted_documents
    ]
    # Handle missing or duplicate documents
    if missing_documents or duplicate_documents:
        
        reasons = []
        
        if missing_documents:
            reasons.append("Missing documents: " + ", ".join(missing_documents))
        if duplicate_documents:
            reasons.append("Duplicate documents: " + ", ".join(duplicate_documents))
        return Command(
            update={
                "verification_rules": rules,
                "missing_documents": missing_documents,
                "discrepancies": duplicate_documents,
                "recommendation": "HOLD",
                "reason": " | ".join(reasons),
            },
            goto=END,
        )

    # Prepare worker tasks
    tasks = []
    worker_assignments = []

    for document_type, rule in rules.items():
        document = submitted_documents[document_type]
        worker_name = WORKER_MAPPING.get(document_type)
        if worker_name is None:
            return Command(
                update={
                    "recommendation": "HOLD",
                    "reason": (f"No worker configured for " f"{document_type}"),
                },
                goto=END,
            )

        worker_input: WorkerState = {
            "application_id": application_id,
            "document_id": document["document_id"],
            "document_type": document_type,
            "data": document["data"],
            "rules": rule,
        }
        tasks.append(worker_input)
        worker_assignments.append(Send(worker_name, worker_input))
    print("Application type:", application_type)
    print("Workers assigned:", len(worker_assignments))
    # Update parent state and dispatch workers
    return Command(
        update={"verification_rules": rules, "missing_documents": [], "tasks": tasks},
        goto=worker_assignments,
    )


def create_finding(field, expected, actual, passed) -> Finding:
    if passed is None:
        status = "UNKNOWN"
    elif passed:
        status = "PASSED"
    else:
        status = "FAILED"
    return {
        "field": field,
        "expected": str(expected),
        "actual": str(actual),
        "status": status,
    }


def check_number(field, actual, expected, minimum=True):

    condition = ">=" if minimum else "<="

    if type(actual) not in (int, float):

        passed = None

    elif minimum:

        passed = actual >= expected

    else:

        passed = actual <= expected

    return create_finding(
        field=field, expected=f"{condition} {expected}", actual=actual, passed=passed
    )


def check_expiry(expiry_date):

    try:

        expiry = date.fromisoformat(expiry_date)

        valid = expiry >= date.today()

    except (ValueError, TypeError):

        valid = None

    return create_finding(
        field="expiry_date",
        expected="Valid on verification date",
        actual=expiry_date,
        passed=valid,
    )


def create_worker_result(state: WorkerState, findings: list[Finding]):

    if not findings:

        status = "UNKNOWN"

    elif any(finding["status"] == "UNKNOWN" for finding in findings):

        status = "UNKNOWN"

    elif any(finding["status"] == "FAILED" for finding in findings):

        status = "FAILED"

    else:

        status = "PASSED"

    result: VerificationResult = {
        "document_id": state["document_id"],
        "document_type": state["document_type"],
        "status": status,
        "findings": findings,
    }

    return {"verification_results": [result]}


def faculty_worker(state: WorkerState):

    print("Executing faculty worker...")

    data = state["data"]

    rules = state["rules"]

    findings = [
        check_number(
            "faculty_count", data.get("faculty_count"), rules["minimum_faculty_count"]
        ),
        check_number(
            "phd_faculty", data.get("phd_faculty"), rules["minimum_phd_faculty"]
        ),
    ]

    return create_worker_result(state, findings)


def infrastructure_worker(state: WorkerState):

    print("Executing infrastructure worker...")

    data = state["data"]

    rules = state["rules"]

    findings = [
        check_number(
            "laboratories", data.get("laboratories"), rules["minimum_laboratories"]
        ),
        check_number("classrooms", data.get("classrooms"), rules["minimum_classrooms"]),
    ]

    if rules["library_required"]:

        library = data.get("library")

        findings.append(
            create_finding(
                field="library",
                expected=True,
                actual=library,
                passed=(library if isinstance(library, bool) else None),
            )
        )

    return create_worker_result(state, findings)


def registration_worker(state: WorkerState):

    print("Executing registration worker...")

    data = state["data"]

    rules = state["rules"]

    findings = []

    if rules["valid_registration_required"]:

        findings.append(check_expiry(data.get("expiry_date")))

        registration_number = data.get("registration_number")

        findings.append(
            create_finding(
                field="registration_number",
                expected="Non-empty registration number",
                actual=registration_number,
                passed=(
                    True
                    if isinstance(registration_number, str)
                    and registration_number.strip()
                    else None
                ),
            )
        )

    return create_worker_result(state, findings)


def affiliation_worker(state: WorkerState):

    print("Executing affiliation worker...")

    data = state["data"]

    rules = state["rules"]

    findings = []

    if rules["valid_certificate_required"]:

        findings.append(check_expiry(data.get("expiry_date")))

        certificate_number = data.get("certificate_number")

        findings.append(
            create_finding(
                field="certificate_number",
                expected="Non-empty certificate number",
                actual=certificate_number,
                passed=(
                    True
                    if isinstance(certificate_number, str)
                    and certificate_number.strip()
                    else None
                ),
            )
        )

    return create_worker_result(state, findings)


def compliance_worker(state: WorkerState):

    print("Executing compliance worker...")

    data = state["data"]

    rules = state["rules"]

    findings = [
        check_number(
            "compliance_percentage",
            data.get("compliance_percentage"),
            rules["minimum_compliance_percentage"],
        ),
        check_number(
            "pending_violations",
            data.get("pending_violations"),
            rules["maximum_pending_violations"],
            minimum=False,
        ),
    ]

    return create_worker_result(state, findings)


def aggregator(state: OverallState):

    print("\nAggregating verification results...")

    results = state["verification_results"]

    application = state["application_data"]

    rules = state["verification_rules"]

    documents = application["documents"]

    college_name = application["college_name"]

    failed_documents = []

    discrepancies = []

    # Identify failed and unresolved verification results

    for result in results:

        if result["status"] == "FAILED":

            failed_documents.append(result["document_type"])

        elif result["status"] == "UNKNOWN":

            discrepancies.append(f"Unable to verify {result['document_type']}")

    # Check whether all required workers completed

    required_types = set(rules.keys())

    completed_types = {result["document_type"] for result in results}

    incomplete_checks = required_types - completed_types

    for document_type in sorted(incomplete_checks):

        discrepancies.append(f"Incomplete verification: {document_type}")

    # Cross-document college name verification

    for document in documents:

        document_name = document["data"].get("college_name")

        if not isinstance(document_name, str):

            discrepancies.append(
                f"Missing college name in " f"{document['document_type']}"
            )

        elif document_name.strip().casefold() != college_name.strip().casefold():

            discrepancies.append(
                f"College name mismatch in " f"{document['document_type']}"
            )

    return {
        "failed_documents": sorted(failed_documents),
        "discrepancies": sorted(discrepancies),
    }


def generate_recommendation(state: OverallState):

    print("Generating recommendation...")

    discrepancies = state.get("discrepancies", [])

    failed_documents = state.get("failed_documents", [])

    if discrepancies:

        return {"recommendation": "HOLD", "reason": " | ".join(discrepancies)}

    if failed_documents:

        return {
            "recommendation": "REJECT",
            "reason": (
                "Eligibility requirements failed for: " + ", ".join(failed_documents)
            ),
        }

    return {
        "recommendation": "APPROVE",
        "reason": ("All mandatory verification checks passed."),
    }


builder = StateGraph(OverallState, input_schema=InputState)

builder.add_node("search_application", search_application_id)

builder.add_node(
    "orchestrator",
    orchestrator,
    destinations=(
        "faculty_worker",
        "infrastructure_worker",
        "registration_worker",
        "affiliation_worker",
        "compliance_worker",
        END,
    ),
)

builder.add_node("faculty_worker", faculty_worker)

builder.add_node("infrastructure_worker", infrastructure_worker)

builder.add_node("registration_worker", registration_worker)

builder.add_node("affiliation_worker", affiliation_worker)

builder.add_node("compliance_worker", compliance_worker)

builder.add_node("aggregator", aggregator)

builder.add_node("recommendation_node", generate_recommendation)

# Entry point

builder.add_edge(START, "search_application")


# Conditional routing after search

builder.add_conditional_edges(
    "search_application",
    route_application,
    {"orchestrator": "orchestrator", "finish": END},
)


# Worker connections to aggregator

builder.add_edge("faculty_worker", "aggregator")

builder.add_edge("infrastructure_worker", "aggregator")

builder.add_edge("registration_worker", "aggregator")

builder.add_edge("affiliation_worker", "aggregator")

builder.add_edge("compliance_worker", "aggregator")


# Aggregator to recommendation

builder.add_edge("aggregator", "recommendation_node")


# Termination

builder.add_edge("recommendation_node", END)

graph = builder.compile(name="affiliation_verification_agent")

if __name__ == "__main__":

    application_id = input("Enter Application ID: ").strip().upper()

    initial_state = {"application_id": application_id}

    result = graph.invoke(initial_state)

    print(result)

    # Uncomment to inspect complete final state

    # print(json.dumps(result, indent=4))
