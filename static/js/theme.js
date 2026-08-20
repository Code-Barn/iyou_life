// iyou_life — theme toggle (dual persistence: localStorage + cookie)
(function () {
  const KEY = "life_theme";
  const html = document.documentElement;
  const btn = document.getElementById("theme-toggle");
  const iconSun = document.getElementById("icon-sun");
  const iconMoon = document.getElementById("icon-moon");

  function setCookie(name, value, days = 365) {
    const expires = new Date(Date.now() + days * 864e5).toUTCString();
    document.cookie = `${name}=${encodeURIComponent(value)}; expires=${expires}; path=/; SameSite=Lax`;
  }

  function apply(theme) {
    if (theme === "light") {
      html.classList.remove("dark");
      if (iconSun) iconSun.classList.add("hidden");
      if (iconMoon) iconMoon.classList.remove("hidden");
    } else {
      html.classList.add("dark");
      if (iconSun) iconSun.classList.remove("hidden");
      if (iconMoon) iconMoon.classList.add("hidden");
    }
  }

  const saved = localStorage.getItem(KEY) || "dark";
  apply(saved);

  if (btn) {
    btn.addEventListener("click", function () {
      const current = html.classList.contains("dark") ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      localStorage.setItem(KEY, next);
      setCookie(KEY, next);
      apply(next);
    });
  }
})();
