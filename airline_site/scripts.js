let translations = null;
const defaultLang = "zh";
const params = new URLSearchParams(window.location.search);
const currentLang = params.get("lang") === "en" ? "en" : "zh";

async function loadTranslations() {
  try {
    const resp = await fetch('content.json');
    if (!resp.ok) throw new Error('Failed to load content.json');
    translations = await resp.json();
  } catch (e) {
    console.error('加载 content.json 失败，使用内置默认文本。', e);
    translations = { zh: {}, en: {} };
  }
}

function setLanguage(lang) {
  if (!translations) return;
  const elements = document.querySelectorAll("[data-i18n]");
  elements.forEach(el => {
    const key = el.dataset.i18n;
    if (translations[lang] && translations[lang][key]) {
      el.textContent = translations[lang][key];
    }
  });
  // alt attributes
  const altElems = document.querySelectorAll("[data-i18n-alt]");
  altElems.forEach(el => {
    const key = el.dataset.i18nAlt;
    if (translations[lang] && translations[lang][key]) {
      el.alt = translations[lang][key];
    }
  });
  // placeholder attributes for inputs/textareas
  const placeholderElems = document.querySelectorAll("[data-i18n-placeholder]");
  placeholderElems.forEach(el => {
    const key = el.dataset.i18nPlaceholder;
    if (translations[lang] && translations[lang][key]) {
      el.placeholder = translations[lang][key];
    }
  });
  document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
  const buttons = document.querySelectorAll(".lang-switch button");
  buttons.forEach(btn => {
    btn.classList.toggle("active", btn.dataset.lang === lang);
  });
  updateLinks(lang);
}

function updateLinks(lang) {
  const navLinks = document.querySelectorAll(".site-nav a");
  navLinks.forEach(link => {
    try {
      const url = new URL(link.href, window.location.origin);
      url.searchParams.set("lang", lang);
      link.href = url.pathname + url.search;
    } catch (e) {}
  });
  const actionLinks = document.querySelectorAll("a.button");
  actionLinks.forEach(link => {
    try {
      if (link.href) {
        const url = new URL(link.href, window.location.origin);
        url.searchParams.set("lang", lang);
        link.href = url.pathname + url.search;
      }
    } catch (e) {}
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  await loadTranslations();
  setLanguage(currentLang || defaultLang);
  document.querySelectorAll(".lang-switch button").forEach(button => {
    button.addEventListener("click", event => {
      const lang = event.currentTarget.dataset.lang;
      setLanguage(lang);
    });
  });
});
