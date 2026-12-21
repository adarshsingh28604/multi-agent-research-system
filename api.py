import json, logging, os, time
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pipeline import stream_research_pipeline

app = FastAPI()
runs: list[float] = []


class Query(BaseModel):
    topic: str = Field(min_length=1, max_length=300)


@app.post("/api/research")
def research(query: Query):
    now = time.time()
    runs[:] = [t for t in runs if now - t < 3600]
    if len(runs) >= 5:
        raise HTTPException(429, "Limit reached")
    runs.append(now)

    def events():
        try:
            for key, value in stream_research_pipeline(query.topic):
                yield json.dumps({"key": key, "value": value}) + "\n"
        except Exception:
            logging.exception("Research failed")
            yield json.dumps({"key": "error", "value": "Research failed. Please try again."}) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


if os.path.isdir("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="ui")