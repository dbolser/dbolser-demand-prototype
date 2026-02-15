import azure.functions as func
import uuid
import logging
import asyncio
import threading

from app.api.util import build_response, get_json_body, process_state
from app.services.database import CosmosDBClient
from app.services.search_service import run_portfolio_analysis

analysis_bp = func.Blueprint()

@analysis_bp.route(route="analyze", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def analyze_portfolio(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)


    org_uuid = body.get("org_uuid")
    portfolio_uuid = body.get("portfolio_uuid")
    sources = body.get("sources")

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not portfolio_uuid or not db.portfolio_exists(portfolio_uuid):
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)
    
    # Get current portfolio to append records
    portfolio = db.get_portfolio(portfolio_uuid)

    #Todo: check portfolio uuid and org uuid match
    if portfolio["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match potfolio record"}, status_code=404)
    
    #Todo: check sources


    analysis_id = str(uuid.uuid4())

    logging.info(f"Analysis {analysis_id} started by {org_uuid} using sources {sources}")

    db.create_analysis(analysis_id, {
        "status": process_state.init,
        "org_uuid": org_uuid,
        "portfolio_uuid": portfolio_uuid,
        "sources": sources,
        "analysis_results": []
    })

    # Trigger async analysis in background using threading
    # This runs the async function in a separate thread with its own event loop
    thread = threading.Thread(
        target=_run_async_in_thread,
        args=(analysis_id, portfolio, sources),
        daemon=True
    )
    thread.start()

    return build_response({"analysis_uuid": analysis_id}, status_code=200)


def _run_async_in_thread(analysis_id: str, portfolio: dict, sources: list):
    """
    Helper function to run async code in a separate thread.
    Creates a new event loop for the thread.
    """
    asyncio.run(run_analysis_background(analysis_id, portfolio, sources))


async def run_analysis_background(analysis_id: str, portfolio: dict, sources: list):
    """
    Background task to run portfolio analysis asynchronously.
    
    Args:
        analysis_id: UUID of the analysis
        portfolio: Portfolio document with records
        sources: List of source UUIDs to search
    """
    db = CosmosDBClient()
    
    try:
        # Get portfolio records
        record_ids = portfolio.get("records", [])
        
        if not record_ids:
            logging.warning(f"Analysis {analysis_id}: Portfolio has no records")
            # Update to complete with empty results
            analysis_data = db.get_analysis(analysis_id)
            analysis_data["status"] = process_state.complete
            db.update_analysis(analysis_id, analysis_data)
            return
        
        # Fetch record documents from database
        portfolio_records = db.get_records_by_ids(record_ids)
        
        if not portfolio_records:
            logging.warning(f"Analysis {analysis_id}: No records found in database")
            analysis_data = db.get_analysis(analysis_id)
            analysis_data["status"] = process_state.complete
            db.update_analysis(analysis_id, analysis_data)
            return
        
        logging.info(f"Analysis {analysis_id}: Running vector search for {len(portfolio_records)} records")
        
        # Run the portfolio analysis
        analysis_results = await run_portfolio_analysis(
            analysis_id=analysis_id,
            portfolio_records=portfolio_records,
            sources=sources,
            top_k=10
        )
        
        # Update analysis document with results
        analysis_data = db.get_analysis(analysis_id)
        analysis_data["status"] = process_state.complete
        analysis_data["analysis_results"] = analysis_results
        db.update_analysis(analysis_id, analysis_data)
        
        logging.info(f"Analysis {analysis_id}: Completed successfully with {len(analysis_results)} results")
        
    except Exception as e:
        logging.error(f"Analysis {analysis_id}: Failed with error: {str(e)}")
        # Update status to indicate failure (you may want to add a "failed" state)
        try:
            analysis_data = db.get_analysis(analysis_id)
            analysis_data["status"] = "failed"
            analysis_data["error"] = str(e)
            db.update_analysis(analysis_id, analysis_data)
        except Exception as update_error:
            logging.error(f"Analysis {analysis_id}: Failed to update error status: {str(update_error)}")


@analysis_bp.route(route="scores", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_portfolio_scores(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    analysis_uuid = body.get("analysis_uuid")

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not analysis_uuid or not db.analysis_exists(analysis_uuid):
        return build_response({"error": "Valid analysis_uuid required in body"}, status_code=404)
    
    analysis_results = db.get_analysis(analysis_uuid)

    if analysis_results["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match analysis record"}, status_code=404)
    
    if analysis_results["status"] != process_state.complete:
        return build_response({"error": "Analysis not ready"}, status_code=404)


    return build_response(analysis_results)

