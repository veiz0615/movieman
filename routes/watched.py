from flask import Blueprint, request, jsonify, render_template
from models import db, Movie

# Blueprintの作成（名前は 'watched'）
watched_bp = Blueprint('watched', __name__)


# 見た映画一覧をテンプレートで表示するルート（GET）
@watched_bp.route('/watched/view', methods=['GET'])
def view_watched():
    # statusが"watched"の映画を取得
    movies = Movie.query.filter_by(status='watched').all()

    # テンプレートに渡して表示
    return render_template('watched.html', movies=movies)

# 見た映画を追加するAPI（POST）
@watched_bp.route('/watched', methods=['POST'])
def add_to_watched():
    # リクエストのJSONデータを取得
    data = request.get_json()

    # 新しい映画オブジェクトを作成（statusを 'watched' に設定）
    new_movie = Movie(
        title=data['title'],
        release_year=data.get('release_year'),
        genre=data.get('genre'),
        status='watched'
    )

    # データベースに追加して保存
    db.session.add(new_movie)
    db.session.commit()

    # 成功メッセージを返す
    return jsonify({'message': 'Movie added to watched list'}), 201

# 映画を「見た」リストから削除するAPI（DELETE）
@watched_bp.route('/api/watched/<int:movie_id>', methods=['DELETE'])
def delete_from_watched(movie_id):
    # 指定されたIDの映画を取得
    movie = Movie.query.get(movie_id)

    # 映画が存在しない場合はエラーを返す
    if not movie or movie.status != 'watched':
        return jsonify({'error': 'Movie not found in watched list'}), 404

    # 映画を削除
    db.session.delete(movie)
    db.session.commit()

    # 成功メッセージを返す
    return jsonify({'message': 'Movie deleted from watched list'}), 200
