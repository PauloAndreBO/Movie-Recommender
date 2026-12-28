const TOKEN_KEY = "token";
const element = (id) => document.getElementById(id);

function showSession() {
  const logged = Boolean(sessionStorage.getItem(TOKEN_KEY));
  element("login-area").hidden = logged;
  element("logout").hidden = !logged;
  element("auth-status").textContent = logged ? "Você está conectado." : "";
}

async function login(event) {
  event.preventDefault();
  const body = new URLSearchParams({
    username: element("email").value,
    password: element("password").value,
  });
  try {
    const response = await fetch("/auth/login", { method: "POST", body });
    if (response.status === 401) throw new Error("E-mail ou senha incorretos.");
    if (response.status === 429) throw new Error("Muitas tentativas. Aguarde.");
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    const data = await response.json();
    sessionStorage.setItem(TOKEN_KEY, data.access_token);
    element("login").reset();
    showSession();
  } catch (error) {
    element("auth-status").textContent = error.message;
  }
}

element("login").addEventListener("submit", login);
element("logout").addEventListener("click", () => {
  sessionStorage.removeItem(TOKEN_KEY);
  showSession();
});
showSession();