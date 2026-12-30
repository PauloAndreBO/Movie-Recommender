const PAGE_SIZE = 20;
const byId = (id) => document.getElementById(id);
let page = 1;

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Erro ${response.status}`);
  return response.json();
}

const genreName = (genre) => genre.name ?? genre;

function posterImage(movie) {
  const image = document.createElement("img");
  image.className = "poster";
  image.loading = "lazy";
  image.alt = `Pôster de ${movie.title}`;
  image.addEventListener("error", () => {
    const empty = document.createElement("div");
    empty.className = "poster";
    empty.textContent = "Sem pôster";
    image.replaceWith(empty);
  });
  image.src = `/movies/${movie.id}/poster`;
  return image;
}

// Usado pelas recomendações e pela busca por IA.
function movieLine(movie, reason) {
  const item = document.createElement("li");
  item.className = "with-poster";
  item.tabIndex = 0;
  item.style.cursor = "pointer";
  item.addEventListener("click", () => showDetails(movie));
  item.addEventListener("keydown", (event) => {
    if (event.key === "Enter") showDetails(movie);
  });
  const text = document.createElement("p");
  text.textContent = `${movie.title}: ${reason}`;
  item.append(posterImage(movie), text);
  return item;
}
}

function movieItem(movie) {
  const item = document.createElement("li");
  const title = document.createElement("strong");
  title.textContent = movie.year ? `${movie.title} · ${movie.year}` : movie.title;
  const genres = document.createElement("p");
  genres.textContent = (movie.genres ?? []).map(genreName).join(", ");
  item.append(posterImage(movie), title, genres, similarButton(movie), ratingControl(movie.id));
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

const credit = document.createElement("footer");
const link = document.createElement("a");
link.href = "https://www.themoviedb.org";
const logo = document.createElement("img");
logo.src = "tmdb.svg";
logo.alt = "TMDB";
logo.width = 48;
link.append(logo);
const notice = document.createElement("p");
notice.textContent =
  "This product uses the TMDB API but is not endorsed or certified by TMDB.";
credit.append(link, notice);
document.querySelector("main").append(credit);

loadGenres().then(loadMovies);