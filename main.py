from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

BASE_DIR = "static/gallery"
DEFAULT_FOLDER = "current"


def get_top_level_subfolders():
    return sorted(
        [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d))]
    )


@app.get("/")
async def gallery(request: Request, folder: str = DEFAULT_FOLDER):
    folder_path = os.path.join(BASE_DIR, folder)
    if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
        folder_path = os.path.join(BASE_DIR, DEFAULT_FOLDER)
        folder = DEFAULT_FOLDER

    images = sorted(
        [
            f
            for f in os.listdir(folder_path)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
        ]
    )
    subfolders = get_top_level_subfolders()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "images": images,
            "subfolders": subfolders,
            "current_folder": folder,
        },
    )
