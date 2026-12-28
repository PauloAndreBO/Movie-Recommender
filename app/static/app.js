const PAGE_SIZE = 20;
const byId = (id) => document.getElementById(id);
let page = 1;

async function getJson(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    return response.json();
}

const genreName = (genre) => genre.name ?? genre;

function movieItem(movie) {
    const item = document.createElement("li");
    const title = document.createElement("strong");
    title.textContent = movie.year ? `${movie.title} · ${movie.year}` : movie.title;
    const genres = document.createElement("p");
    genres.textContent = (movie.genres ?? []).map(genreName).join(", ");
    item.append(title, genres);
    item.append(ratingControl(movie.id));
    return item;
}

async function loadMovies() {
    const params = new URLSearchParams({ page, size: PAGE_SIZE });
    for (const field of ["search", "genre", "year"]) {
        const value = byId(field).value.trim();
        if (value) params.set(field, value);
    }

    byId("status").textContent = "Carregando...";
    byId("previous").disabled = true;
    byId("next").disabled = true;
    try {
        const data = await getJson(`/movies?${params}`);
        byId("movies").replaceChildren(...data.items.map(movieItem));
        byId("status").textContent = `${data.total} filmes · página ${data.page}`;
        byId("previous").disabled = data.page <= 1;
        byId("next").disabled = data.page * data.size >= data.total;
    } catch (error) {
        byId("movies").replaceChildren();
        byId("status").textContent = `Não foi possível buscar. ${error.message}`;
    }
}

async function loadGenres() {
    try {
        const genres = await getJson("/genres");
        const options = genres.map((genre) => new Option(genreName(genre)));
        byId("genre").append(...options);
    } catch {
        byId("status").textContent = "Não foi possível carregar os gêneros.";
    }
}

byId("filters").addEventListener("submit", (event) => {
    event.preventDefault();
    page = 1;
    loadMovies();
});
byId("previous").addEventListener("click", () => {
    page -= 1;
    loadMovies();
});
byId("next").addEventListener("click", () => {
    page += 1;
    loadMovies();
});

loadGenres().then(loadMovies);