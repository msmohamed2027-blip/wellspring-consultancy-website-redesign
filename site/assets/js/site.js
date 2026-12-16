/* Wellspring Consultancy LLC: site behaviour. No dependencies. */
(function () {
  "use strict";

  /* ------------------------------------------------------------------
     Contact form delivery settings.
     The form does NOT send anything until `enabled` is set to true.
     These are the EmailJS IDs already used by the previous site. An
     EmailJS public key is designed to be visible in the browser; it is
     not a secret. Restrict it in the EmailJS dashboard (Account >
     Security: allowed origins = wellspring-consultancy.com) and turn on
     its reCAPTCHA / rate limiting if spam appears.
     ------------------------------------------------------------------ */
  var FORM_CONFIG = {
    enabled: false,
    endpoint: "https://api.emailjs.com/api/v1.0/email/send",
    serviceId: "service_zztau9k",
    templateId: "template_eqhprd2",
    publicKey: "s3C0UzSYuG5MPxjI7",
    toEmail: "info@wellspring-consultancy.com",
    minSecondsOnPage: 4,
    cooldownSeconds: 60
  };

  var doc = document;
  var root = doc.documentElement;
  root.classList.add("js");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var desktopMQ = window.matchMedia("(min-width: 1080px)");

  /* ---------- Header shadow on scroll + back-to-top ---------- */
  var header = doc.querySelector(".site-header");
  var toTop = doc.querySelector(".to-top");
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (toTop) toTop.classList.toggle("is-visible", y > 700);
    ticking = false;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { window.requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });
  onScroll();
  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
      var skip = doc.getElementById("main");
      if (skip) skip.focus({ preventScroll: true });
    });
  }

  /* ---------- Mobile navigation ---------- */
  var navToggle = doc.querySelector(".nav-toggle");
  var nav = doc.getElementById("site-nav");
  function setNav(open) {
    if (!nav || !navToggle) return;
    nav.classList.toggle("is-open", open);
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    doc.body.classList.toggle("nav-open", open);
  }
  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      setNav(navToggle.getAttribute("aria-expanded") !== "true");
    });
    nav.addEventListener("click", function (e) {
      var a = e.target.closest("a");
      if (a && !desktopMQ.matches) setNav(false);
    });
    desktopMQ.addEventListener("change", function () { setNav(false); closeSubmenus(); });
  }

  /* ---------- Services submenu (disclosure button) ---------- */
  var subToggles = Array.prototype.slice.call(doc.querySelectorAll("[data-submenu-toggle]"));
  function setSub(btn, open) {
    var menu = doc.getElementById(btn.getAttribute("aria-controls"));
    btn.setAttribute("aria-expanded", String(open));
    if (menu) menu.hidden = !open;
  }
  function closeSubmenus(except) {
    subToggles.forEach(function (b) { if (b !== except) setSub(b, false); });
  }
  subToggles.forEach(function (btn) {
    var li = btn.closest("li");
    var openedByHover = false;
    btn.addEventListener("click", function () {
      // A mouse click right after hover-opening should keep the menu open, not toggle it shut.
      if (desktopMQ.matches && openedByHover) { openedByHover = false; setSub(btn, true); return; }
      setSub(btn, btn.getAttribute("aria-expanded") !== "true");
    });
    li.addEventListener("mouseenter", function () {
      if (desktopMQ.matches && btn.getAttribute("aria-expanded") !== "true") { openedByHover = true; setSub(btn, true); }
    });
    li.addEventListener("mouseleave", function () { if (desktopMQ.matches) { openedByHover = false; setSub(btn, false); } });
    li.addEventListener("focusout", function (e) {
      if (desktopMQ.matches && !li.contains(e.relatedTarget)) setSub(btn, false);
    });
  });
  doc.addEventListener("click", function (e) {
    if (desktopMQ.matches && !e.target.closest(".has-sub")) closeSubmenus();
  });
  doc.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openSub = subToggles.filter(function (b) { return b.getAttribute("aria-expanded") === "true"; })[0];
    if (openSub && desktopMQ.matches) { setSub(openSub, false); openSub.focus(); return; }
    if (nav && nav.classList.contains("is-open")) { setNav(false); navToggle.focus(); }
  });

  /* ---------- Scroll reveal ---------- */
  var revealEls = doc.querySelectorAll("[data-reveal]");
  if (!reduceMotion && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("is-visible"); io.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- Certificate viewer ---------- */
  var lightbox = doc.getElementById("cert-lightbox");
  if (lightbox && typeof lightbox.showModal === "function") {
    var lbImg = lightbox.querySelector("img");
    var lbCaption = lightbox.querySelector("[data-lightbox-caption]");
    var lbTitle = lightbox.querySelector("[data-lightbox-title]");
    var lastTrigger = null;
    doc.querySelectorAll("[data-cert-open]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var img = btn.querySelector("img");
        lastTrigger = btn;
        lbImg.src = btn.getAttribute("data-full");
        lbImg.alt = img.alt;
        lbTitle.textContent = btn.getAttribute("data-title");
        lbCaption.textContent = btn.getAttribute("data-caption");
        lightbox.showModal();
      });
    });
    lightbox.querySelector(".lightbox-close").addEventListener("click", function () { lightbox.close(); });
    lightbox.addEventListener("click", function (e) { if (e.target === lightbox) lightbox.close(); });
    lightbox.addEventListener("close", function () { if (lastTrigger) lastTrigger.focus(); });
  } else {
    // Older browsers: open the image itself.
    doc.querySelectorAll("[data-cert-open]").forEach(function (btn) {
      btn.addEventListener("click", function () { window.open(btn.getAttribute("data-full"), "_blank", "noopener"); });
    });
  }

  /* ---------- Map: loads only when the visitor asks for it ---------- */
  var mapBtn = doc.querySelector("[data-load-map]");
  if (mapBtn) {
    mapBtn.addEventListener("click", function () {
      var frame = doc.createElement("iframe");
      frame.src = mapBtn.getAttribute("data-src");
      frame.title = "Map of St. Cloud, Minnesota";
      frame.loading = "lazy";
      frame.referrerPolicy = "no-referrer-when-downgrade";
      var wrap = mapBtn.closest(".map-frame");
      wrap.appendChild(frame);
      var ph = wrap.querySelector(".map-placeholder");
      if (ph) ph.remove();
    });
  }

  /* ---------- Contact form ---------- */
  var form = doc.getElementById("consultation-form");
  if (form) initForm(form);

  function initForm(form) {
    var loadedAt = Date.now();
    var status = form.querySelector('.form-status[role="status"]');
    var summary = form.querySelector(".error-summary");
    var submitBtn = form.querySelector('button[type="submit"]');
    var btnLabel = submitBtn.querySelector(".btn-label");
    var spinner = submitBtn.querySelector(".spinner");

    // Pre-select a service from ?service=slug (used by "Learn more" and service-page buttons).
    var params = new URLSearchParams(window.location.search);
    var pre = params.get("service");
    var select = form.querySelector("#f-service");
    if (pre && select) {
      Array.prototype.forEach.call(select.options, function (o) { if (o.getAttribute("data-slug") === pre) select.value = o.value; });
    }

    var rules = {
      name: function (v) {
        if (!v) return "Please enter your full name.";
        if (v.length < 2) return "Your name needs at least 2 characters.";
        if (v.length > 80) return "Please keep your name under 80 characters.";
        return "";
      },
      organization: function (v) { return v.length > 120 ? "Please keep the organization name under 120 characters." : ""; },
      email: function (v) {
        if (!v) return "Please enter your email address so we can reply.";
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return "Please enter a valid email address, like name@example.com.";
        return "";
      },
      phone: function (v) {
        if (!v) return "";
        var digits = v.replace(/\D/g, "");
        if (!/^[0-9+().\-\s]+$/.test(v) || digits.length < 7 || digits.length > 15) return "Please enter a valid phone number, like (320) 555-0123.";
        return "";
      },
      location: function (v) { return v.length > 120 ? "Please keep the location under 120 characters." : ""; },
      service: function (v) { return v ? "" : "Please choose the service you are interested in."; },
      message: function (v) {
        if (!v) return "Please tell us a little about what you need.";
        if (v.length < 20) return "Please add a little more detail (at least 20 characters).";
        if (v.length > 2000) return "Please keep your message under 2,000 characters.";
        return "";
      }
    };

    function field(name) { return form.elements[name]; }
    function showError(name, msg) {
      var el = field(name);
      var wrap = el.closest(".field");
      var err = wrap.querySelector(".field-error");
      wrap.classList.toggle("has-error", !!msg);
      el.setAttribute("aria-invalid", msg ? "true" : "false");
      err.textContent = msg;
    }
    function validate(name) {
      var msg = rules[name](field(name).value.trim());
      showError(name, msg);
      return msg;
    }

    Object.keys(rules).forEach(function (name) {
      var el = field(name);
      el.addEventListener("blur", function () { if (el.value.trim() || el.getAttribute("aria-invalid") === "true") validate(name); });
      el.addEventListener("input", function () { if (el.getAttribute("aria-invalid") === "true") validate(name); });
      el.addEventListener("change", function () { if (el.tagName === "SELECT") validate(name); });
    });

    function setStatus(kind, html) {
      status.className = "form-status form-status--" + kind;
      status.innerHTML = html;
      status.hidden = false;
      status.setAttribute("tabindex", "-1");
      status.focus();
    }
    function setBusy(busy) {
      submitBtn.disabled = busy;
      submitBtn.setAttribute("aria-busy", String(busy));
      spinner.hidden = !busy;
      btnLabel.textContent = busy ? "Sending…" : "Send inquiry";
    }
    function escapeHTML(s) {
      return s.replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.hidden = true;

      var errors = [];
      Object.keys(rules).forEach(function (name) {
        var msg = validate(name);
        if (msg) errors.push({ name: name, msg: msg });
      });
      if (errors.length) {
        summary.innerHTML = "<strong>Please fix " + (errors.length === 1 ? "1 problem" : errors.length + " problems") + " before sending:</strong><ul>" +
          errors.map(function (er) { return '<li><a href="#' + field(er.name).id + '">' + escapeHTML(er.msg) + "</a></li>"; }).join("") + "</ul>";
        summary.hidden = false;
        summary.focus();
        return;
      }
      summary.hidden = true;

      // Spam checks: hidden field must stay empty; humans take a few seconds to fill the form.
      if (form.elements.website.value) {
        setStatus("error", "Your message could not be sent. Please email us at <a href=\"mailto:" + FORM_CONFIG.toEmail + "\">" + FORM_CONFIG.toEmail + "</a>.");
        return;
      }
      if ((Date.now() - loadedAt) / 1000 < FORM_CONFIG.minSecondsOnPage) {
        setStatus("error", "That was very quick. Please check your details and press Send again.");
        return;
      }
      var last = Number(sessionStorage.getItem("ws_last_submit") || 0);
      if (Date.now() - last < FORM_CONFIG.cooldownSeconds * 1000) {
        setStatus("info", "We have just received a message from you. Please wait a minute before sending another, or email <a href=\"mailto:" + FORM_CONFIG.toEmail + "\">" + FORM_CONFIG.toEmail + "</a>.");
        return;
      }

      var v = function (n) { return field(n).value.trim(); };
      var data = {
        name: v("name"), organization: v("organization"), email: v("email"), phone: v("phone"),
        location: v("location"), service: v("service"), message: v("message")
      };

      if (!FORM_CONFIG.enabled) {
        var body = "Name: " + data.name + "\nOrganization: " + (data.organization || "-") + "\nEmail: " + data.email +
          "\nPhone: " + (data.phone || "-") + "\nLocation: " + (data.location || "-") + "\nService: " + data.service + "\n\n" + data.message;
        var mailto = "mailto:" + FORM_CONFIG.toEmail + "?subject=" + encodeURIComponent("Consultation inquiry: " + data.service) + "&body=" + encodeURIComponent(body);
        setStatus("info",
          "<strong>Your message has not been sent yet.</strong> Our online form is not connected at the moment. " +
          "<a href=\"" + escapeHTML(mailto) + "\">Open it in your email app</a> (your details are filled in), email <a href=\"mailto:" + FORM_CONFIG.toEmail + "\">" + FORM_CONFIG.toEmail + "</a>, or call <a href=\"tel:+13202922730\">+1&nbsp;(320)&nbsp;292&#8209;2730</a>.");
        return;
      }

      setBusy(true);
      var controller = "AbortController" in window ? new AbortController() : null;
      var timer = controller ? setTimeout(function () { controller.abort(); }, 15000) : null;

      fetch(FORM_CONFIG.endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller ? controller.signal : undefined,
        body: JSON.stringify({
          service_id: FORM_CONFIG.serviceId,
          template_id: FORM_CONFIG.templateId,
          user_id: FORM_CONFIG.publicKey,
          // Field names match the existing EmailJS template (from_name, from_email, subject, location, phone, message).
          template_params: {
            from_name: data.name,
            from_email: data.email,
            reply_to: data.email,
            subject: "Consultation inquiry: " + data.service + (data.organization ? " (" + data.organization + ")" : ""),
            location: data.location || "Not given",
            phone: data.phone || "Not given",
            organization: data.organization || "Not given",
            service: data.service,
            message: "Organization: " + (data.organization || "Not given") + "\nService of interest: " + data.service + "\n\n" + data.message
          }
        })
      }).then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        sessionStorage.setItem("ws_last_submit", String(Date.now()));
        form.reset();
        Object.keys(rules).forEach(function (n) { showError(n, ""); });
        setStatus("success", "<strong>Thank you, your inquiry was sent.</strong> We will reply to " + escapeHTML(data.email) + " as soon as we can.");
      }).catch(function () {
        setStatus("error", "<strong>Sorry, your message could not be sent.</strong> Nothing was lost: your details are still in the form. Please try again, or email <a href=\"mailto:" + FORM_CONFIG.toEmail + "\">" + FORM_CONFIG.toEmail + "</a> or call <a href=\"tel:+13202922730\">+1&nbsp;(320)&nbsp;292&#8209;2730</a>.");
      }).finally(function () {
        if (timer) clearTimeout(timer);
        setBusy(false);
      });
    });
  }

  /* ---------- Footer year ---------- */
  var yr = doc.querySelector("[data-year]");
  if (yr) yr.textContent = String(new Date().getFullYear());
})();
