# FastAPI画像ギャラリーアプリケーション
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

# FastAPIアプリケーションの初期化
app = FastAPI()

# 静的ファイル（CSS、画像など）のマウント設定
app.mount("/static", StaticFiles(directory="static"), name="static")

# Jinja2テンプレートエンジンの設定
templates = Jinja2Templates(directory="templates")

# 画像ギャラリーの基本ディレクトリ
BASE_DIR = "static/gallery"
# デフォルトで表示するフォルダ
DEFAULT_FOLDER = "current"


def get_top_level_subfolders():
    """
    BASE_DIR直下の全フォルダをリストアップして返す関数
    （1階層のみ、サブフォルダは含まない）
    """
    return sorted(
        [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d))]
    )


@app.get("/")
async def gallery(request: Request, folder: str = DEFAULT_FOLDER):
    """
    メインのギャラリー表示エンドポイント

    Parameters:
        request: FastAPIのリクエストオブジェクト（テンプレート用）
        folder: 表示するフォルダ名（デフォルト: "current"）

    Returns:
        index.htmlテンプレートを画像情報とともに返す
    """

    # 指定されたフォルダのパスを構築
    folder_path = os.path.join(BASE_DIR, folder)

    # フォルダが存在するか、実際にフォルダであるかチェック
    # 無効な場合はデフォルトフォルダにリダイレクト
    if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
        folder_path = os.path.join(BASE_DIR, DEFAULT_FOLDER)
        folder = DEFAULT_FOLDER

    # フォルダ内の画像ファイルを取得（大文字小文字を区別しない）
    images = sorted(
        [
            f
            for f in os.listdir(folder_path)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
        ]
    )

    # アルバムフォルダのリストを取得
    subfolders = get_top_level_subfolders()

    # テンプレートに必要なデータをまとめてHTMLをレンダリング
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,  # FastAPIリクエストオブジェクト
            "images": images,  # 現在のフォルダ内の画像ファイルリスト
            "subfolders": subfolders,  # 選択可能なアルバムフォルダリスト
            "current_folder": folder,  # 現在表示しているフォルダ名
        },
    )
