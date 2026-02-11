import azure.functions as func

from app.api.util import build_response
from app.services.database import CosmosDBClient

demand_bp = func.Blueprint()

@demand_bp.route(route="demand-sources", methods=["GET"], auth_level=func.AuthLevel.FUNCTION)
def get_demand_sources(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    sources = db.get_all_sources()
    return build_response({"sources": sources})
