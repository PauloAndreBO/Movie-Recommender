const similarDialog = document.createElement("dialog");
const similarTitle = document.createElement("h2");
const similarList = document.createElement("ul");
const similarClose = document.createElement("button");

similarClose.type = "button";
similarClose.textContent = "Fechar";
similarClose.addEventListener("click", () => similarDialog.close());
similarList.style.cssText = "list-style:none;padding:0;display:grid;gap:0.5rem";
similarDialog.style.cssText = "max-width:40rem;width:90%;border-radius:0.75rem";
similarDialog.append(similarTitle, similarList, similarClose);
document.body.append(similarDialog);

function similarMessage(text) {
  const item = document.createElement("li");
  item.textContent = text;
  similarList.replaceChildren(item);
}

async function showSimilar(movie) {
  similarTitle.textContent = `Parecidos com ${movie.title}`;
  similarMessage("Carregando...");
  similarDialog.showModal();
  try {
    const data = await getJson(`/movies/${movie.id}/similar`);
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
  button.textContent = "Parecidos";
  button.style.marginBottom = "0.5rem";
  button.addEventListener("click", () => showSimilar(movie));
  return button;
}