/* 热点趋势汇总浏览量计数（外置脚本版，2026-12-31）
   花生壳托管拦截页面内联脚本，计数逻辑改放外置文件加载。
   规则（用户定）：同一浏览器同一天只计一次、刷新不重复计数；
   浏览量永不重置、只累加不清零不回退，显示取缓存与服务端较大者；
   下限106（2026-12-31 00:53实测真实值），永不低于106；
   只用不蒜子 page_pv（按本页URL计数），禁止 site_pv（共享域名会混入他人站）；
   计数前URL规范化去掉query/hash（不蒜子按完整URL计数，参数会拆散计数）；
   服务端无响应时不标记今日已计，下次打开可重试。 */
(function () {
  if (window.__hotappPvStarted) return;
  window.__hotappPvStarted = true;
  var el = document.getElementById("busuanzi_page_pv");
  if (!el) return;
  try {
    if (location.search || location.hash)
      history.replaceState(null, "", location.origin + location.pathname);
  } catch (e) {}
  var d = new Date(),
    today = d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
  var cachedDate = "",
    cachedVal = "";
  try {
    cachedDate = localStorage.getItem("hotapp_pv_date") || "";
    cachedVal = localStorage.getItem("hotapp_pv_value") || "";
  } catch (e) {}
  var PV_FLOOR = 106;
  var cachedNum = Math.max(PV_FLOOR, parseInt(cachedVal, 10) || 0);
  el.textContent = String(cachedNum);
  if (cachedDate === today) return;
  var done = false;
  function finish(serverNum) {
    if (done) return;
    done = true;
    serverNum = serverNum || 0;
    var showNum = Math.max(cachedNum, serverNum);
    el.textContent = String(showNum);
    try {
      localStorage.setItem("hotapp_pv_date", today);
      localStorage.setItem("hotapp_pv_value", String(showNum));
    } catch (e) {}
  }
  var obs = null;
  try {
    obs = new MutationObserver(function () {
      var v = parseInt((el.textContent || "").trim(), 10);
      if (v) {
        if (obs) obs.disconnect();
        finish(v);
      }
    });
    obs.observe(el, { childList: true, characterData: true, subtree: true });
  } catch (e) {}
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://cdn.busuanzi.cc/busuanzi/3.6.9/busuanzi.min.js";
  s.onload = function () {
    setTimeout(function () {
      if (!done) finish(parseInt((el.textContent || "").trim(), 10) || 0);
    }, 2000);
  };
  s.onerror = function () {
    if (obs) obs.disconnect();
    el.textContent = String(cachedNum);
  };
  document.body.appendChild(s);
  setTimeout(function () {
    if (obs) obs.disconnect();
    if (!done) el.textContent = String(cachedNum);
  }, 10000);
})();
