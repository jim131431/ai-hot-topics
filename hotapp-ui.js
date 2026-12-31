/* 热点趋势汇总交互脚本（外置版，2026-12-31）
   花生壳托管拦截页面内联脚本，搜索/复制/分享/收藏等交互改外置文件加载，
   操作静态预渲染的卡片DOM；脚本加载失败时页面仍可读、栏目仍可切（纯CSS）。
   源文件 ~/workspace/hotapp-hourly/hotapp-ui.js，托管 GitHub Pages 同名文件，改须同步。 */
(function () {
  "use strict";
  if (window.__hotappUi) return;
  window.__hotappUi = true;
  var SHARE_URL = "https://gicp.fun/s/fdjak4/";
  var $ = function (id) { return document.getElementById(id); };
  var toastEl = $("toast"), toastTimer = null;
  function toast(m) {
    if (!toastEl) return;
    toastEl.textContent = m;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("show"); }, 2800);
  }
  function copyText(text, okMsg) {
    function done() { toast(okMsg || "已复制"); }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); }
      catch (e) { toast("复制失败，长按链接手动复制：" + text); }
      document.body.removeChild(ta);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else fallback();
  }
  function sharePage(title, text) {
    if (navigator.share) {
      navigator.share({ title: title, text: text, url: SHARE_URL }).catch(function () {});
    } else {
      copyText(SHARE_URL, "链接已复制，发给朋友就能打开");
    }
  }

  /* 状态：点赞/收藏存本地 */
  var state = { liked: {}, saved: {} };
  try {
    var p = JSON.parse(localStorage.getItem("hotapp-state") || "{}");
    state.liked = p.liked || {};
    state.saved = p.saved || {};
  } catch (e) {}
  function persist() {
    try { localStorage.setItem("hotapp-state", JSON.stringify(state)); } catch (e) {}
  }
  function paintButtons() {
    document.querySelectorAll('[data-act="like"]').forEach(function (b) {
      var on = !!state.liked[b.getAttribute("data-id")];
      b.classList.toggle("on", on);
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "♥ 已赞" : "♡ 点赞";
    });
    document.querySelectorAll('[data-act="save"]').forEach(function (b) {
      var on = !!state.saved[b.getAttribute("data-id")];
      b.classList.toggle("saved", on);
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "🔖 已收藏" : "🔖 收藏";
    });
  }

  /* 搜索 + 爆款/收藏筛选：过滤为你推荐静态卡片 */
  var query = "", hotOnly = false, savedOnly = false;
  var emptyEl = null;
  function applyFilter() {
    var cards = document.querySelectorAll("#cards .card");
    var shown = 0;
    cards.forEach(function (card) {
      var ok = true;
      if (hotOnly && !card.querySelector(".flag-hot")) ok = false;
      if (savedOnly && !state.saved[card.getAttribute("data-card")]) ok = false;
      if (ok && query && card.textContent.toLowerCase().indexOf(query) === -1) ok = false;
      card.style.display = ok ? "" : "none";
      if (ok) shown++;
    });
    var must = $("mustsee");
    if (must) must.style.display = (query || hotOnly || savedOnly) ? "none" : "";
    var count = $("countline");
    if (count) {
      count.textContent = (query || hotOnly || savedOnly)
        ? "筛选结果 · " + shown + "条"
        : "为你推荐 · " + cards.length + "条";
    }
    if (!shown) {
      if (!emptyEl) {
        emptyEl = document.createElement("div");
        emptyEl.className = "empty";
        emptyEl.innerHTML = '<span class="big">⌕</span>没有找到，换个关键词试试。';
        var wrap = $("cards");
        if (wrap) wrap.appendChild(emptyEl);
      }
      emptyEl.style.display = "";
    } else if (emptyEl) {
      emptyEl.style.display = "none";
    }
  }
  var q = $("q");
  if (q) {
    q.addEventListener("input", function () {
      query = q.value.trim().toLowerCase();
      applyFilter();
    });
  }
  function bindToggle(id, get, set) {
    var b = $(id);
    if (!b) return;
    b.addEventListener("click", function () {
      set(!get());
      b.setAttribute("aria-pressed", String(get()));
      applyFilter();
    });
  }
  bindToggle("hotToggle", function () { return hotOnly; }, function (v) { hotOnly = v; });
  bindToggle("savedToggle", function () { return savedOnly; }, function (v) { savedOnly = v; });

  /* 卡片与页面按钮（事件委托） */
  document.addEventListener("click", function (e) {
    var tag = e.target.closest("[data-tag]");
    if (tag && q) {
      q.value = tag.getAttribute("data-tag");
      query = q.value.trim().toLowerCase();
      var all = $("r-all");
      if (all) all.checked = true;
      applyFilter();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    var must = e.target.closest("[data-must]");
    if (must) {
      var target = document.querySelector('#cards [data-card="' + must.getAttribute("data-must") + '"]');
      if (target) {
        target.classList.add("expanded");
        var hk = target.querySelector(".hook");
        if (hk) hk.classList.add("open");
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      return;
    }
    var photo = e.target.closest("[data-photo]");
    if (photo) {
      var pc = photo.closest(".card");
      if (pc) pc.classList.toggle("expanded");
      return;
    }
    var vex = e.target.closest(".vexpand");
    if (vex) {
      var vc = vex.closest(".vcard");
      if (vc) {
        var open = vc.classList.toggle("open");
        vex.textContent = open ? "收起要点与结论 ▴" : "展开要点与结论 ▾";
      }
      return;
    }
    var btn = e.target.closest("[data-act]");
    if (!btn) return;
    var id = btn.getAttribute("data-id");
    var card = btn.closest(".card");
    var act = btn.getAttribute("data-act");
    if (act === "detail" && card) {
      var ex = card.classList.toggle("expanded");
      var hook = card.querySelector(".hook");
      if (hook) hook.classList.toggle("open", ex);
    } else if (act === "like") {
      state.liked[id] = !state.liked[id];
      persist(); paintButtons();
    } else if (act === "save") {
      state.saved[id] = !state.saved[id];
      persist(); paintButtons();
      toast(state.saved[id] ? "已收藏" : "已取消收藏");
      if (savedOnly) applyFilter();
    } else if (act === "copy" && card) {
      var h = card.querySelector("h2");
      var s = card.querySelector(".summary");
      copyText((h ? h.textContent : "") + "\n" + (s ? s.textContent : "") + "\n" + SHARE_URL, "已复制这条热点");
    } else if (act === "share" && card) {
      var h2 = card.querySelector("h2");
      sharePage(h2 ? h2.textContent : "热点趋势汇总", h2 ? h2.textContent : "");
    }
  });

  var shareBtn = $("shareBtn");
  if (shareBtn) shareBtn.addEventListener("click", function (e) {
    e.preventDefault();
    sharePage("AI热点每小时更新，找选题不用刷一天｜热点趋势汇总",
      "66条AI新闻＋24条人物动态＋18条测评视频，每小时更新，一页看完。");
  });
  var copyBtn = $("copyLinkBtn");
  if (copyBtn) copyBtn.addEventListener("click", function (e) {
    e.preventDefault();
    copyText(SHARE_URL, "链接已复制，发给朋友就能打开");
  });
  var refreshBtn = $("refreshBtn");
  if (refreshBtn) refreshBtn.addEventListener("click", function () {
    toast("正在刷新最新一轮…");
    location.reload();
  });

  /* 底部导航高亮跟随 */
  document.querySelectorAll(".bottomnav label").forEach(function (label) {
    label.addEventListener("click", function () {
      document.querySelectorAll(".bottomnav label").forEach(function (l) {
        l.classList.toggle("active", l === label);
      });
      window.scrollTo({ top: 0 });
    });
  });
  document.querySelectorAll(".tabs label").forEach(function (label) {
    label.addEventListener("click", function () { window.scrollTo({ top: 0 }); });
  });

  var toTop = $("toTop");
  if (toTop) {
    window.addEventListener("scroll", function () {
      toTop.hidden = window.scrollY < 600;
    }, { passive: true });
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  paintButtons();
})();
