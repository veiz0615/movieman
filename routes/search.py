from flask import Blueprint, request, render_template, redirect, jsonify
import requests
import os
from models import db, Movie
from dotenv import load_dotenv


# .envファイルを読み込んで、環境変数を使えるようにする
load_dotenv()

# TMDBのAPIキーを環境変数から取得（.envファイルに設定したもの）
TMDB_API_KEY = os.getenv('TMDB_API_KEY')

# Blueprintの作成（このファイル専用のルーティングを定義する）
search_bp = Blueprint('search', __name__)

# /search ルート：映画タイトルを受け取り、検索結果をテンプレートで表示
@search_bp.route('/search', methods=['GET'])
def search_page():
    # クエリパラメータからタイトルを取得（例：/search?title=君の名は）
    title = request.args.get('title')

    # タイトルが指定されていない場合は、検索フォームのみ表示
    if not title:
        return render_template('index.html')

    # TMDBの映画検索APIのURLとパラメータ
    url = 'https://api.themoviedb.org/3/search/movie'
    params = {
        'api_key': TMDB_API_KEY,
        'query': title,
        'language': 'ja-JP',
        'region': 'JP'
    }

    # TMDB APIにリクエストを送信
    response = requests.get(url, params=params)
    data = response.json()

    # 検索結果が空の場合は、テンプレートに movie=None を渡す
    if not data.get('results'):
        return render_template('index.html', movie=None)

    # 最初の映画情報を取得（複数ある場合は1件目を使用）
    movie = data['results'][0]

    # テンプレートに渡すための映画情報を整形
    movie_info = {
        'title': movie.get('title'),
        'overview': movie.get('overview'),
        'release_date': movie.get('release_date'),
        'poster_path': f"https://image.tmdb.org/t/p/w300{movie.get('poster_path')}" if movie.get('poster_path') else None
    }

    # 気になる映画に追加済みかどうか
    wishlist_exists = Movie.query.filter_by(title=movie_info['title'], status='wishlist').first() is not None

    # 見た映画に追加済みかどうか
    watched_exists = Movie.query.filter_by(title=movie_info['title'], status='watched').first() is not None


    # index.html に映画情報を渡して表示
    return render_template('index.html', movie=movie_info,
                       already_added_wishlist=wishlist_exists,
                       already_added_watched=watched_exists)



# 映画タイトルでTMDB APIを検索するルート（GETメソッド）
@search_bp.route('/api/search', methods=['GET'])
def search_movie():
    # クエリパラメータからタイトルを取得（例：/api/search?title=君の名は）
    title = request.args.get('title')

    # タイトルが指定されていない場合はエラーを返す
    if not title:
        return jsonify({'error': 'タイトルが指定されていません'}), 400

    # TMDBの映画検索APIのURL
    url = 'https://api.themoviedb.org/3/search/movie'

    # APIに送るパラメータ（APIキー、検索タイトル、言語など）
    params = {
        'api_key': TMDB_API_KEY,
        'query': title,
        'language': 'ja-JP',  # 日本語で結果を取得
        'region': 'JP'        # 日本の映画を優先
    }

    # TMDB APIにリクエストを送信
    response = requests.get(url, params=params)

    # レスポンスをJSON形式で取得
    data = response.json()

    # 検索結果が空の場合はメッセージを返す
    if not data.get('results'):
        return jsonify({'message': '該当する映画が見つかりませんでした'}), 404

    # 最初の映画情報を取得（複数ある場合は1件目を使用）
    movie = data['results'][0]

    # 映画情報をJSON形式で返す（タイトル、あらすじ、公開日、ポスター画像）
    return jsonify({
        'title': movie.get('title'),
        'overview': movie.get('overview'),
        'release_date': movie.get('release_date'),
        'poster_path': f"https://image.tmdb.org/t/p/w300{movie.get('poster_path')}" if movie.get('poster_path') else None
    })


# 気になる映画に追加する処理（POST）
@search_bp.route('/add_to_wishlist', methods=['POST'])
def add_to_wishlist():
    title = request.form.get('title')
    release_year = request.form.get('release_year')

    # タイトルが空の場合はエラーを返す
    if not title or title.strip() == "":
        return jsonify({'error': 'タイトルは必須です'}), 400

    try:
        new_movie = Movie(title=title, release_year=release_year, status='wishlist')
        db.session.add(new_movie)
        db.session.commit()
        return redirect('/search')
    except Exception as e:
        # 予期せぬエラーが発生した場合
        return jsonify({'error': '映画の追加中にエラーが発生しました'}), 500

# 見た映画に追加する処理（POST）
@search_bp.route('/add_to_watched', methods=['POST'])
def add_to_watched():
    title = request.form.get('title')
    release_year = request.form.get('release_year')

    # タイトルが空の場合はエラーを返す
    if not title or title.strip() == "":
        return jsonify({'error': 'タイトルは必須です'}), 400

    try:
        new_movie = Movie(title=title, release_year=release_year, status='watched')
        db.session.add(new_movie)
        db.session.commit()
        return redirect('/search?title=' + title)
    except Exception as e:
        # 予期せぬエラーが発生した場合
        return jsonify({'error': '映画の追加中にエラーが発生しました'}), 500
