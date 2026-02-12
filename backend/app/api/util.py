import azure.functions as func
import json

class process_state:

    init = "initialized"
    complete = "complete"



def build_response(data, status_code: int = 200, content_type: str = "application/json"):
    body = json.dumps(data) if content_type == "application/json" else data
    return func.HttpResponse(body, mimetype=content_type, status_code=status_code)

def get_json_body(req: func.HttpRequest):
    try:
        return req.get_json()
    except ValueError:
        return {}
