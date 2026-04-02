import os
import importlib.util
import sys
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from openai import OpenAI
from pydantic import BaseModel

app = FastAPI()


class ChatRequest(BaseModel):
    message: str


def _load_common_lib():
    package_dir = Path(__file__).resolve().parents[1] / "common-lib"
    spec = importlib.util.spec_from_file_location(
        "common_lib",
        package_dir / "__init__.py",
        submodule_search_locations=[str(package_dir)],
    )
    if spec is None or spec.loader is None:
        raise ImportError("Unable to load common-lib package")

    module = importlib.util.module_from_spec(spec)
    sys.modules["common_lib"] = module
    spec.loader.exec_module(module)
    return module


common_lib = _load_common_lib()
require_current_user = common_lib.require_current_user

def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY is not configured for chat-service",
        )
    return OpenAI(api_key=api_key)


@app.post("/chat")
def chat(payload: ChatRequest, current_user: dict = Depends(require_current_user)):
    client = get_client()
    res = client.chat.completions.create(
        model="gpt-5.3",
        messages=[{"role": "user", "content": payload.message}],
    )
    return {"response": res.choices[0].message.content}
