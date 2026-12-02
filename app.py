"""Flask entrypoint for the shared Math for ML dashboard on Vercel."""

from flask import Flask, Response, abort, request, send_file

from web_app import (
    JSON_MEDIA_TYPE,
    MAX_REQUEST_BYTES,
    PUBLIC_FILES,
    api_response,
    public_media_type,
)

app = Flask(__name__, static_folder=None)


@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def dashboard(path: str) -> Response:
    """Serve only files registered by the dashboard."""
    resource = PUBLIC_FILES.get("/" + path)
    if resource is None or not resource.is_file():
        abort(404)
    return send_file(resource, mimetype=public_media_type(resource), max_age=0)


@app.post("/", defaults={"path": ""})
@app.post("/<path:path>")
def calculate(path: str) -> Response:
    """Pass JSON requests to the same calculations as the local server."""
    size = request.content_length
    body = (
        b"" if size is not None and size > MAX_REQUEST_BYTES
        else request.stream.read(MAX_REQUEST_BYTES + 1)
    )
    status, result = api_response("/" + path, body)
    return Response(result, status=status, content_type=JSON_MEDIA_TYPE, headers={"Cache-Control": "no-cache"})
