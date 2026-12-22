from typing import (TypedDict,Annotated,NotRequired,Literal)
import operator


# GRAPH INPUT STATE
class InputState(TypedDict):
    application_id: str



# DOCUMENT STRUCTURE
class Document(TypedDict):
    document_id: str
    document_type: str
    data: dict


# APPLICATION STRUCTURE
class Application(TypedDict):
    college_name: str
    application_type: str
    status: str
    documents: list[Document]



# WORKER INPUT STATE
class WorkerState(TypedDict):
    application_id: str
    document_id: str
    document_type: str
    data: dict
    rules: dict


# INDIVIDUAL VERIFICATION FINDING
class Finding(TypedDict):
    field: str
    expected: str
    actual: str
    status: Literal["PASSED", "FAILED", "UNKNOWN"]



# INDIVIDUAL WORKER RESULT
class VerificationResult(TypedDict):
    document_id: str
    document_type: str
    status: Literal["PASSED", "FAILED", "UNKNOWN"]
    findings: list[Finding]



# OVERALL GRAPH STATE
class OverallState(InputState):

    application_found: NotRequired[bool]

    application_data: NotRequired[Application]

    verification_rules: NotRequired[dict]

    missing_documents: NotRequired[list[str]]

    tasks: NotRequired[list[WorkerState]]

    verification_results: Annotated[
        list[VerificationResult],
        operator.add
    ]

    discrepancies: NotRequired[list[str]]

    failed_documents: NotRequired[list[str]]

    recommendation: NotRequired[str]

    reason: NotRequired[str]

    error: NotRequired[str]