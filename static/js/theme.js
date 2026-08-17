// iyou_life — theme toggle
(function () {
  const KEY = "life_theme";
  const html = document.documentElement;
  const btn = document.getElementById("theme-toggle");
  const iconSun = document.getElementById("icon-sun");
  const iconMoon = document.getElementById("icon-moon");

  function apply(theme) {
    if (theme === "light") {
      html.classList.remove("dark");
      iconSun.classList.remove("hidden");
      iconMoon.classList.add("hidden");
    } else {
      html.classList.add("dark");
      iconMoon.classList.remove("hidden");
      iconSun.classList.add("hidden");
    }
  }

  const saved = localStorage.getItem(KEY) || "dark";
  apply(saved);

  if (btn) {
    btn.addEventListener("click", function () {
      const current = html.classList.contains("dark") ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      localStorage.setItem(KEY, next);
      apply(next);
    });
  }
})();
