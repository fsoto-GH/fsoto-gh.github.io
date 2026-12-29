/* ── activities.js ──────────────────────────────────────────────────────────
 * Draws the route map inside each accomplishment card and runs the Best/More
 * toggle. All card content lives in index.html, so the cards still read fine
 * if this script, Leaflet, or the map tiles fail to load.
 *
 * To add a new activity:
 *   1. Copy an .accomplishment block in index.html and fill it in
 *   2. Add a route under the same data-activity id in activities-data.js
 *   (utils/gpx_to_js_data.py prints a starting point for both)
 * ─────────────────────────────────────────────────────────────────────────── */

(function () {
  "use strict";

  const STORAGE_KEY = "accomplishments-view";

  function drawMap(el, route) {
    const map = L.map(el, {
      zoomControl: false,
      attributionControl: false,
      dragging: false,
      scrollWheelZoom: false,
      doubleClickZoom: false,
      touchZoom: false,
    });

    L.tileLayer(
      "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png?key=cb1_4ok2_1_aa2315c0beafffec0ac9e730",
      // CARTO refuses tiles above zoom 18
      { maxZoom: 18 },
    ).addTo(map);

    const { points } = route;
    const line = L.polyline(points, {
      color: route.color,
      weight: 2.5,
      opacity: 0.9,
    }).addTo(map);

    const addMarker = (point, color) =>
      L.circleMarker(point, {
        radius: 5,
        color,
        fillColor: color,
        fillOpacity: 1,
        weight: 0,
      }).addTo(map);

    addMarker(points[0], route.startColor);
    addMarker(points[points.length - 1], "#FC4C02");

    const fitRoute = () =>
      map.fitBounds(line.getBounds(), { padding: [12, 12] });
    fitRoute();

    // Maps stay still while scrolling the page until they're clicked
    let interactive = false;
    el.addEventListener("click", () => {
      if (interactive) return;
      map.dragging.enable();
      map.scrollWheelZoom.enable();
      map.doubleClickZoom.enable();
      map.touchZoom.enable();
      interactive = true;
    });

    // Re-fit when the card resizes; skip while hidden by the Best/More toggle
    new ResizeObserver(() => {
      if (!el.offsetWidth) return;
      map.invalidateSize();
      if (!interactive) fitRoute();
    }).observe(el);
  }

  function initMaps() {
    const routes =
      typeof ACTIVITIES_DATA === "undefined" ? {} : ACTIVITIES_DATA;
    const hasLeaflet = typeof L !== "undefined";
    if (!hasLeaflet) {
      console.error("activities.js: Leaflet not loaded, skipping maps.");
    }

    // Draw each map only when its card gets close to the viewport
    const observer = new IntersectionObserver(
      (entries) => {
        for (const { isIntersecting, target } of entries) {
          if (!isIntersecting) continue;
          observer.unobserve(target);
          drawMap(target, routes[target.dataset.activity]);
        }
      },
      { rootMargin: "300px 0px" },
    );

    document
      .querySelectorAll(".accomplishment-map[data-activity]")
      .forEach((el) => {
        const route = routes[el.dataset.activity];
        if (!route) {
          console.warn("activities.js: no route for id:", el.dataset.activity);
          return;
        }
        el.style.background = route.mapBg;
        if (hasLeaflet) observer.observe(el);
      });
  }

  function initToggle() {
    const toggle = document.getElementById("accomplishments-toggle");
    if (!toggle) return;
    const extended = document.querySelectorAll(".accomplishment-extended");

    const setView = (view) => {
      const showAll = view === "all";
      extended.forEach((item) => {
        item.style.display = showAll ? "" : "none";
      });
      toggle.classList.toggle("all", showAll);
      toggle.setAttribute("aria-pressed", String(showAll));
      localStorage.setItem(STORAGE_KEY, view);
    };

    toggle.addEventListener("click", () => {
      setView(toggle.classList.contains("all") ? "highlights" : "all");
    });

    setView(localStorage.getItem(STORAGE_KEY) || "highlights");
  }

  document.addEventListener("DOMContentLoaded", () => {
    initToggle();
    initMaps();
  });
})();
