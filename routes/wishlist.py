from flask import Blueprint, request, jsonify, render_template
from models import db, Movie

# wishlist用のBlueprintを作成（名前とURLプレフィックスを指定）
wishlist_bp = Blueprint('wishlist', __name__)

# 気になる映画一覧をテンプレートで表示するルート（GET）
@wishlist_bp.route('/wishlist/', methods=['GET'])
def view_wishlist():
    # statusが"wishlist"の映画を取得
    movies = Movie.query.filter_by(status='wishlist').all()

    # テンプレートに渡して表示
    return render_template('wishlist.html', movies=movies)

# 気になる映画を追加するAPI（POSTメソッド）
@wishlist_bp.route('/wishlist', methods=['POST'])
def add_to_wishlist():
    # リクエストのJSONデータを取得
    data = request.get_json()

    # 新しい映画オブジェクトを作成
    new_movie = Movie(
        title=data['title'],
        release_year=data.get('release_year'),
        genre=data.get('genre'),
        status='wishlist'  # 状態を"wishlist"に設定
    )

    # データベースに追加して保存
    db.session.add(new_movie)
    db.session.commit()

    # 成功メッセージを返す
    return jsonify({'message': 'Movie added to wishlist'}), 201

# 映画のステータスを "watched" に変更するAPI（PUT）
@wishlist_bp.route('/api/wishlist/<int:movie_id>', methods=['PATCH'])
def move_to_watched(movie_id):
    try:
        # 対象の映画をIDで取得
        movie = Movie.query.get(movie_id)

        # 映画が存在しない、またはステータスが "wishlist" でない場合は404エラーを返す
        if not movie or movie.status != 'wishlist':
            return jsonify({'error': '対象の映画が見つかりません'}), 404

        # ステータスを "watched" に変更してDBに保存
        movie.status = 'watched'
        db.session.commit()

        # 成功メッセージをJSON形式で返す
        return jsonify({'message': '映画を「見た映画」に移動しました'}), 200


    # エラーハンドリング（予期せぬ例外）
    except Exception as e:
        # エラー内容をログに出力（開発時のみ）
        print(f"Error updating movie status: {e}")

        # 500エラーとしてJSONレスポンスを返す
        return jsonify({'error': 'ステータス変更中にエラーが発生しました'}), 500


# 映画を「気になる」リストから削除するAPI（DELETE）
@wishlist_bp.route('/api/wishlist/<int:movie_id>', methods=['DELETE'])
def delete_from_wishlist(movie_id):
    # 指定されたIDの映画を取得
    movie = Movie.query.get(movie_id)

    # 映画が存在しない場合はエラーを返す
    if not movie or movie.status != 'wishlist':
        return jsonify({'error': 'Movie not found in wishlist'}), 404

    # 映画を削除
    db.session.delete(movie)
    db.session.commit()

    # 成功メッセージを返す
    return jsonify({'message': 'Movie deleted from wishlist'}), 200


