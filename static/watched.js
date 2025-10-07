// 映画を削除する関数
function deleteMovie(id) {
    fetch(`/api/watched/${parseInt(id)}`, { method: 'DELETE' })
        .then(res => res.json())
        .then(data => location.reload());
}
