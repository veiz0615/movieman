from flask_sqlalchemy import SQLAlchemy

# SQLAlchemyのインスタンスを作成
db = SQLAlchemy()

# モデル作成
class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True) # 一意のID
    title = db.Column(db.String(100),nullable=False) # 100字以内でタイトルを必ず表示
    release_year = db.Column(db.String(10)) # リリース年
    genre = db.Column(db.String(50)) # 50字以内でジャンルを表示
    status = db.Column(db.String(10)) # "wishlist" or "watched"