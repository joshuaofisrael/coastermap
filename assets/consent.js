(function () {
  var STORAGE_KEY = "cm_cookie_consent";
  var GA_ID = "G-CWQBJQ6YZY";
  var TRACKING_HOSTS = [
    "googletagmanager.com",
    "google-analytics.com",
    "googleads",
    "doubleclick.net",
    "pagead2.googlesyndication.com",
    "adsbygoogle",
    "fundingchoicesmessages.google.com"
  ];

  function $(sel, root) { return (root || document).querySelector(sel); }
  function readConsent() {
    try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function writeConsent(v) {
    try { localStorage.setItem(STORAGE_KEY, v); } catch (e) {}
  }
  function clearConsent() {
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
  }
  function gpcEnabled() {
    try { return !!(navigator.globalPrivacyControl || navigator.doNotTrack === "1"); } catch (e) { return false; }
  }
  function stripPageLocation(url) {
    try {
      var u = new URL(url || location.href, location.origin);
      return u.origin + u.pathname;
    } catch (e) {
      return (url || location.href).split("?")[0].split("#")[0];
    }
  }
  function isTrackingUrl(url) {
    var s = String(url || "").toLowerCase();
    for (var i = 0; i < TRACKING_HOSTS.length; i++) {
      if (s.indexOf(TRACKING_HOSTS[i]) >= 0) return true;
    }
    return false;
  }

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;

  function setDeniedDefaults() {
    gtag("consent", "default", {
      ad_storage: "denied",
      analytics_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
      wait_for_update: 500
    });
  }

  function loadGa() {
    if (document.getElementById("cm-ga4")) return;
    gtag("js", new Date());
    gtag("config", GA_ID, {
      anonymize_ip: true,
      page_location: stripPageLocation(location.href),
      send_page_view: true
    });
    var s = document.createElement("script");
    s.id = "cm-ga4";
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
  }

  function grantConsent() {
    gtag("consent", "update", {
      ad_storage: "denied",
      analytics_storage: "granted",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
    loadGa();
  }

  function denyConsent() {
    gtag("consent", "update", {
      ad_storage: "denied",
      analytics_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
    var existing = document.getElementById("cm-ga4");
    if (existing) existing.remove();
  }

  function hideBanner() {
    var b = $("#cm-consent");
    if (b) b.hidden = true;
  }
  function showBanner() {
    var b = $("#cm-consent");
    if (b) b.hidden = false;
  }

  function apply(state) {
    if (state === "accepted") {
      writeConsent("accepted");
      grantConsent();
      hideBanner();
    } else {
      writeConsent("rejected");
      denyConsent();
      hideBanner();
    }
  }

  function ensureBanner() {
    if ($("#cm-consent")) return;
    var el = document.createElement("div");
    el.id = "cm-consent";
    el.setAttribute("role", "dialog");
    el.setAttribute("aria-modal", "false");
    el.setAttribute("aria-labelledby", "cm-consent-title");
    el.innerHTML =
      '<div class="cm-consent-inner">' +
      '<p id="cm-consent-title"><strong>Cookies and analytics</strong></p>' +
      "<p>We use optional Google Analytics only if you accept. Cloudflare Web Analytics stays on without cookies. Equal choice: Accept or Reject. You can change this anytime via Cookie settings.</p>" +
      '<div class="cm-consent-actions">' +
      '<button type="button" class="btn" id="cm-consent-accept">Accept</button>' +
      '<button type="button" class="btn alt" id="cm-consent-reject">Reject</button>' +
      '<a class="cm-consent-privacy" href="/privacy/">Privacy policy</a>' +
      "</div></div>";
    document.body.appendChild(el);
    $("#cm-consent-accept").addEventListener("click", function () { apply("accepted"); });
    $("#cm-consent-reject").addEventListener("click", function () { apply("rejected"); });
  }

  function ensureFooterLink() {
    var foot = $("footer.site .flinks");
    if (!foot || $("#cm-cookie-settings")) return;
    var sep = document.createTextNode(" | ");
    var a = document.createElement("a");
    a.href = "#";
    a.id = "cm-cookie-settings";
    a.textContent = "Cookie settings";
    a.addEventListener("click", function (e) {
      e.preventDefault();
      clearConsent();
      denyConsent();
      showBanner();
    });
    foot.appendChild(sep);
    foot.appendChild(a);
  }

  // Block dynamic insertion of tracking scripts until accept.
  var _appendChild = Node.prototype.appendChild;
  Node.prototype.appendChild = function (node) {
    try {
      if (node && node.tagName === "SCRIPT" && isTrackingUrl(node.src) && readConsent() !== "accepted") {
        return node;
      }
    } catch (e) {}
    return _appendChild.call(this, node);
  };

  setDeniedDefaults();
  ensureBanner();
  ensureFooterLink();

  var initial = readConsent();
  if (gpcEnabled() && initial !== "accepted") {
    apply("rejected");
  } else if (initial === "accepted") {
    apply("accepted");
  } else if (initial === "rejected") {
    apply("rejected");
  } else {
    denyConsent();
    showBanner();
  }
})();
