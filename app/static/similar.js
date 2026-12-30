const similarDialog = document.createElement("dialog");
const dialogContent = document.createElement("div");
const similarTitle = document.createElement("h3");
const similarList = document.createElement("ul");
const similarClose = document.createElement("button");

similarClose.type = "button";
similarClose.textContent = "Fechar";
similarClose.addEventListener("click", () => similarDialog.close());
similarDialog.addEventListener("close", () => showScores());
similarList.style.cssText = "list-style:none;padding:0;display:grid;gap:0.5rem";
similarDialog.style.cssText = "max-width:40rem;width:90%;border-radius:0.75rem";
similarDialog.append(similarClose, dialogContent, similarTitle, similarList);
document.body.append(similarDialog);

function similarMessage(text) {
  const item = document.createElement("li");
  item.textContent = text;
  similarList.replaceChildren(item);
}

function showDetails(movie) {
  const name = document.createElement("h2");
  name.textContent = movie.year ? `${movie.title} · ${movie.year}` : movie.title;
  const image = posterImage(movie);
  image.style.width = "12rem";
  const genres = document.createElement("p");
  genres.textContent = (movie.genres ?? []).map(genreName).join(", ");
  dialogContent.replaceChildren(name, image, genres, ratingControl(movie.id));
  similarTitle.textContent = "Parecidos";
  if (!similarDialog.open) similarDialog.showModal();
  similarDialog.scrollTop = 0;
  loadSimilar(movie);
}

let lastRequested;

async function loadSimilar(movie) {
  lastRequested = movie.id;
  similarMessage("Carregando...");
  try {
    const data = await getJson(`/movies/${movie.id}/similar`);
    if (lastRequested !== movie.id) return; // o usuário já abriu outro filme
    const lines = data.map((entry) =>
      movieLine(entry.movie ?? entry, entry.reason ?? "filme parecido"),
    );
    if (!lines.length) return similarMessage("Nenhum filme parecido encontrado.");
    similarList.replaceChildren(...lines);
  } catch (error) {
    similarMessage(`Não foi possível buscar. ${error.message}`);
  }
}

function similarButton(movie) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Detalhes";
  button.style.marginBottom = "0.5rem";
  button.addEventListener("click", () => showDetails(movie));
  return button;
}