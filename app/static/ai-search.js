{
  const form = document.createElement("form");
  const input = document.createElement("input");
  const submit = document.createElement("button");
  const output = document.createElement("ul");
  const box = document.createElement("section");

  input.placeholder = "Peça com suas palavras: ficção científica dos anos 90";
  input.setAttribute("aria-label", "Busca com IA");
  input.required = true;
  input.minLength = 3;
  input.maxLength = 300;
  input.style.flex = "1";
  submit.textContent = "Buscar com IA";
  form.append(input, submit);
  box.append(form, output);
  element("filters").before(box);

  const line = (text) => {
    const item = document.createElement("li");
    item.textContent = text;
    return item;
  };

  const errors = {
    401: "Sessão expirada. Saia e entre de novo.",
    429: "Muitas buscas seguidas. Aguarde um minuto.",
    502: "A IA não respondeu. Tente de novo.",
    503: "A IA está indisponível no momento.",
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const token = sessionStorage.getItem(TOKEN_KEY);
    if (!token) return output.replaceChildren(line("Entre para usar a IA."));

    submit.disabled = true;
    output.replaceChildren(line("Pensando..."));
    try {
      const response = await fetch("/recommendations/search", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: input.value, limit: 10 }),
      });
      if (!response.ok) {
        throw new Error(errors[response.status] ?? `Erro ${response.status}`);
      }
      const { results } = await response.json();
      const lines = results.map(({ movie, reason }) => movieLine(movie, reason));
      output.replaceChildren(...(lines.length ? lines : [line("Nenhum filme encontrado.")]));
    } catch (error) {
      output.replaceChildren(line(error.message));
    } finally {
      submit.disabled = false;
    }
  });

  element("logout").addEventListener("click", () => {
    form.reset();
    output.replaceChildren();
  });
}