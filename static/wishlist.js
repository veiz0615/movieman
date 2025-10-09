// 映画を「見た」に移動する関数
function markAsWatched(id) {
    fetch(`/api/wishlist/${parseInt(id)}`, { method: 'PATCH' })
        .then(res => res.json())
        .then(data => location.reload());
}

// 映画を削除する関数
function deleteMovie(id) {
    fetch(`/api/wishlist/${parseInt(id)}`, { method: 'DELETE' })
        .then(res => res.json())
        .then(data => location.reload());
}
