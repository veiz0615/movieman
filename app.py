# ─────────────────────────────
# Flask関連（ルーティング・テンプレート・フォーム処理）
# ─────────────────────────────
from flask import Flask, render_template, request, redirect, url_for

# ─────────────────────────────
# データベース関連（モデル・操作）
# ─────────────────────────────
from models import db, Movie

# ─────────────────────────────
# routesディレクトリからBlueprintを読み込む
# ─────────────────────────────
from routes.wishlist import wishlist_bp
from routes.watched import watched_bp
from routes.search import search_bp



app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movieman.db"


# DB初期化
db.init_app(app)

# DB作成（初回のみ）
# モデル定義に基づいてテーブルを作成。既存のテーブルがあれば何もしない。
with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return render_template("index.html")

# FlaskアプリにBlueprintを登録
app.register_blueprint(wishlist_bp)
app.register_blueprint(watched_bp)
app.register_blueprint(search_bp)

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=True)
