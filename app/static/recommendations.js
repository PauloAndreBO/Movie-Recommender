const section = document.createElement("section");
const button = document.createElement("button");
const list = document.createElement("ul");
button.type = "button";
button.textContent = "Ver recomendações";
section.append(button, list);
element("filters").before(section);

function showMessage(text) {
  const item = document.createElement("li");
  item.textContent = text;
  list.replaceChildren(item);
}

button.addEventListener("click", async () => {
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token) return showMessage("Entre para ver recomendações.");
  showMessage("Carregando...");
  try {
    const response = await fetch("/users/me/recommendations?limit=10", {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (response.status === 401) throw new Error("Sessão expirada. Saia e entre de novo.");
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    const data = await response.json();
    if (!data.length) return showMessage("Avalie alguns filmes primeiro.");
    list.replaceChildren(
      ...data.map(({ movie, reason }) => {
        const item = document.createElement("li");
        item.textContent = `${movie.title}: ${reason}`;
        return item;
      }),
    );
  } catch (error) {
    showMessage(error.message);
  }
});

element("logout").addEventListener("click", () => list.replaceChildren());