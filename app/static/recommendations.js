const section = document.createElement("section");
const button = document.createElement("button");
const explainLabel = document.createElement("label");
const explainBox = document.createElement("input");
const list = document.createElement("ul");

button.type = "button";
button.textContent = "Ver recomendações";
explainBox.type = "checkbox";
explainLabel.append(explainBox, " Explicar com IA");
explainLabel.style.marginLeft = "0.75rem";
section.append(button, explainLabel, list);
element("filters").before(section);

function showMessage(text) {
  const item = document.createElement("li");
  item.textContent = text;
  list.replaceChildren(item);
}

const recommendationErrors = {
  401: "Sessão expirada. Saia e entre de novo.",
  429: "Muitos pedidos à IA. Aguarde um minuto.",
  503: "A IA está indisponível. Desmarque a opção e tente de novo.",
};

button.addEventListener("click", async () => {
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token) return showMessage("Entre para ver recomendações.");

  button.disabled = true;
  showMessage(explainBox.checked ? "A IA está escrevendo..." : "Carregando...");
  try {
    const params = new URLSearchParams({ limit: 10, explain: explainBox.checked });
    const response = await fetch(`/users/me/recommendations?${params}`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!response.ok) {
      throw new Error(recommendationErrors[response.status] ?? `Erro ${response.status}`);
    }
    const data = await response.json();
    if (!data.length) return showMessage("Avalie alguns filmes primeiro.");
    list.replaceChildren(
      ...data.map(({ movie, reason, ai_explained: byAi }) =>
        movieLine(movie, byAi ? `✨ ${reason}` : reason),
      ),
    );
  } catch (error) {
    showMessage(error.message);
  } finally {
    button.disabled = false;
  }
});

element("logout").addEventListener("click", () => list.replaceChildren());