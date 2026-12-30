{
  const panel = document.createElement("details");
  const title = document.createElement("summary");
  const options = document.createElement("div");
  const save = document.createElement("button");
  const message = document.createElement("p");

  title.textContent = "Meus gêneros favoritos";
  save.type = "button";
  save.textContent = "Salvar gêneros";
  options.style.cssText = "display:flex;flex-wrap:wrap;gap:0.75rem;margin-bottom:0.75rem";
  panel.append(title, options, save, message);
  element("filters").before(panel);

  async function request(url, settings = {}) {
    const token = sessionStorage.getItem(TOKEN_KEY);
    const response = await fetch(url, {
      ...settings,
      headers: { Authorization: `Bearer ${token}`, ...settings.headers },
    });
    if (response.status === 401) throw new Error("Sessão expirada. Saia e entre de novo.");
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    return response;
  }

  function checkbox(genre, checked) {
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.value = genre.id;
    box.checked = checked;
    label.append(box, ` ${genre.name}`);
    return label;
  }

  async function load() {
    options.replaceChildren();
    message.textContent = "";
    save.disabled = true;
    if (!sessionStorage.getItem(TOKEN_KEY)) return;
    try {
      const [all, mine] = await Promise.all(
        ["/genres", "/users/me/genres"].map(async (url) => (await request(url)).json()),
      );
      const chosen = new Set(mine.map((genre) => genre.id));
      options.replaceChildren(...all.map((genre) => checkbox(genre, chosen.has(genre.id))));
      save.disabled = false;
    } catch (error) {
      message.textContent = error.message;
    }
  }

  save.addEventListener("click", async () => {
    const ids = [...options.querySelectorAll("input:checked")].map((box) => Number(box.value));
    try {
      await request("/users/me/genres", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ genre_ids: ids }),
      });
      message.textContent = "Gêneros salvos.";
    } catch (error) {
      message.textContent = error.message;
    }
  });

  new MutationObserver(load).observe(element("logout"), { attributeFilter: ["hidden"] });
  load();
}