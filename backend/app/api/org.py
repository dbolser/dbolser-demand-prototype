import azure.functions as func
import uuid

from app.api.util import build_response
from app.services.database import CosmosDBClient

org_bp = func.Blueprint()

@org_bp.route(route="org", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def create_org(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    org_uuid = str(uuid.uuid4())
    db.create_org(org_uuid)
    return build_response({"org_uuid": org_uuid}, status_code=201)
