(function () {
  'use strict';

  var OPT_OUT_KEY = 'inklayer.analytics_opt_out';
  var CONSENT_KEY = 'inklayer.analytics_consent';
  // Where analytics cookies need consent first: the EEA, the UK and
  // Switzerland.
  var EU_CONSENT_REGIONS = [
    'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR',
    'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK',
    'SI', 'ES', 'SE', 'IS', 'LI', 'NO', 'GB', 'CH',
  ];
  var DEBUG_SESSION_KEY = 'inklayer.ga_debug';
  var MAX_BUFFER_SIZE = 100;
  var MAX_KEY_LENGTH = 40;
  var MAX_VALUE_LENGTH = 100;
  var FORBIDDEN_KEYS = {
    path: true,
    file_path: true,
    vault_path: true,
    title: true,
    note_title: true,
    content: true,
    note_content: true,
    text: true,
    query: true,
    search_query: true,
    url: true,
    server_url: true,
    proxy_url: true,
    href: true,
    email: true,
    username: true,
    token: true,
    password: true,
    passphrase: true,
    api_key: true,
    prompt: true,
    filename: true,
    vault_name: true,
  };

  var config = window.INKLAYER_GA_CONFIG || {};
  var bufferedEvents = [];
  var gtagLoaded = false;
  var initializedMeasurementId = '';
  var runtimeErrorCount = 0;
  var firstFrameRecorded = false;

  function isDebugEnabled() {
    if (config.debug === true) return true;
    try {
      var search = window.location && window.location.search;
      if (search && search.indexOf('ga_debug=1') !== -1) {
        window.sessionStorage.setItem(DEBUG_SESSION_KEY, '1');
        return true;
      }
      if (search && search.indexOf('ga_debug=0') !== -1) {
        window.sessionStorage.removeItem(DEBUG_SESSION_KEY);
        return false;
      }
      return window.sessionStorage.getItem(DEBUG_SESSION_KEY) === '1';
    } catch (_) {
      return false;
    }
  }

  function safeLocalStorageGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (_) {
      return null;
    }
  }

  function safeLocalStorageSet(key, value) {
    try {
      if (value === null) {
        window.localStorage.removeItem(key);
      } else {
        window.localStorage.setItem(key, value);
      }
      return true;
    } catch (_) {
      return false;
    }
  }

  function resolveMeasurementId(overrideId) {
    if (typeof overrideId === 'string' && isValidMeasurementId(overrideId)) {
      return overrideId.trim();
    }
    if (
      typeof window.__INKLAYER_GA_ID__ === 'string' &&
      isValidMeasurementId(window.__INKLAYER_GA_ID__)
    ) {
      return window.__INKLAYER_GA_ID__.trim();
    }
    var meta = document.querySelector('meta[name="ga-measurement-id"]');
    if (meta) {
      var content = meta.getAttribute('content') || '';
      if (isValidMeasurementId(content)) {
        return content.trim();
      }
    }
    if (
      typeof config.measurementId === 'string' &&
      isValidMeasurementId(config.measurementId)
    ) {
      return config.measurementId.trim();
    }
    return '';
  }

  function isValidMeasurementId(value) {
    return /^G-[A-Z0-9]{4,}$/i.test((value || '').trim());
  }

  function isOptedOut() {
    if (safeLocalStorageGet(OPT_OUT_KEY) === '1') {
      return true;
    }
    if (config.respectDoNotTrack === true) {
      var dnt =
        navigator.doNotTrack || window.doNotTrack || navigator.msDoNotTrack;
      if (dnt === '1' || dnt === 'yes') {
        return true;
      }
    }
    return false;
  }

  function hasConsent() {
    if (config.requireConsent !== true) {
      return true;
    }
    return safeLocalStorageGet(CONSENT_KEY) === '1';
  }

  function isTrackingAllowed() {
    return !isOptedOut() && hasConsent();
  }

  function detectDisplayMode() {
    try {
      if (
        (window.matchMedia &&
          window.matchMedia('(display-mode: standalone)').matches) ||
        window.navigator.standalone === true
      ) {
        return 'standalone';
      }
    } catch (_) {}
    return 'browser';
  }

  function detectDeviceForm() {
    var width = window.innerWidth || screen.width || 1024;
    var hasTouch =
      'ontouchstart' in window || (navigator.maxTouchPoints || 0) > 0;
    if (width < 600) return 'mobile';
    if (width < 1024 && hasTouch) return 'tablet';
    return 'desktop';
  }

  function detectStylusSupport() {
    try {
      if (
        window.matchMedia &&
        window.matchMedia('(any-pointer: fine)').matches &&
        ('ontouchstart' in window || (navigator.maxTouchPoints || 0) > 0)
      ) {
        return 'true';
      }
    } catch (_) {}
    return 'false';
  }

  function detectPageType() {
    var root = document.documentElement || document.body;
    var explicit = root && root.getAttribute('data-page-type');
    if (explicit) return explicit;
    var path = (window.location && window.location.pathname) || '/';
    if (path.indexOf('privacy') !== -1) return 'privacy';
    if (path.indexOf('support') !== -1) return 'support';
    if (path.indexOf('offline') !== -1) return 'offline';
    return 'app';
  }

  function detectPageLang() {
    var lang =
      (document.documentElement && document.documentElement.lang) ||
      navigator.language ||
      'en';
    if (lang.toLowerCase().indexOf('zh') === 0) return 'zh-TW';
    return 'en';
  }

  function sanitizeName(name) {
    if (typeof name !== 'string') return '';
    return name
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9_]/g, '_')
      .replace(/_+/g, '_')
      .slice(0, MAX_KEY_LENGTH);
  }

  function sanitizeParams(params) {
    var clean = {};
    if (!params || typeof params !== 'object') {
      return clean;
    }
    var keys = Object.keys(params);
    for (var i = 0; i < keys.length; i++) {
      var rawKey = keys[i];
      var key = sanitizeName(rawKey);
      if (!key || FORBIDDEN_KEYS[key]) {
        continue;
      }
      var value = params[rawKey];
      if (value === null || value === undefined) {
        continue;
      }
      if (typeof value === 'boolean') {
        clean[key] = value ? 'true' : 'false';
      } else if (typeof value === 'number') {
        if (isFinite(value)) {
          clean[key] = value;
        }
      } else if (typeof value === 'string') {
        var trimmed = value.trim();
        if (trimmed.length > 0) {
          clean[key] = trimmed.slice(0, MAX_VALUE_LENGTH);
        }
      }
    }
    return clean;
  }

  function ensureGtagLoaded(measurementId) {
    if (!measurementId || !isTrackingAllowed()) {
      return;
    }
    if (initializedMeasurementId === measurementId && gtagLoaded) {
      return;
    }

    window.dataLayer = window.dataLayer || [];
    if (typeof window.gtag !== 'function') {
      window.gtag = function () {
        window.dataLayer.push(arguments);
      };
    }

    if (!gtagLoaded) {
      var script = document.createElement('script');
      script.async = true;
      script.src =
        'https://www.googletagmanager.com/gtag/js?id=' +
        encodeURIComponent(measurementId);
      script.onerror = function () {
        if (isDebugEnabled()) {
          console.warn('[InkLayer GA] Failed to load gtag.js (offline or blocked).');
        }
      };
      document.head.appendChild(script);
      // No advertising storage anywhere; in the EEA, the UK and Switzerland
      // no analytics cookies either (there is no consent banner), so Google
      // gets cookieless pings there (Consent Mode v2).
      window.gtag('consent', 'default', {
        ad_storage: 'denied',
        ad_user_data: 'denied',
        ad_personalization: 'denied',
      });
      window.gtag('consent', 'default', {
        analytics_storage: 'denied',
        region: EU_CONSENT_REGIONS,
      });
      window.gtag('js', new Date());
      gtagLoaded = true;
    }

    var gaConfig = {
      send_page_view: false,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      anonymize_ip: true,
    };
    if (isDebugEnabled()) {
      gaConfig.debug_mode = true;
    }
    window.gtag('config', measurementId, gaConfig);
    initializedMeasurementId = measurementId;
  }

  function recordBufferedEvent(name, params) {
    if (!isDebugEnabled()) return;
    bufferedEvents.push({
      name: name,
      params: params,
      timestamp: new Date().toISOString(),
      measurementId: initializedMeasurementId || null,
    });
    if (bufferedEvents.length > MAX_BUFFER_SIZE) {
      bufferedEvents.shift();
    }
    if (window.console && typeof window.console.info === 'function') {
      console.info('[InkLayer GA]', name, params);
    }
  }

  function track(eventName, rawParams, options) {
    var name = sanitizeName(eventName);
    if (!name) return;
    var params = sanitizeParams(rawParams);
    if (options && options.beacon === true) {
      params.transport_type = 'beacon';
    }
    recordBufferedEvent(name, params);

    if (!isTrackingAllowed()) {
      return;
    }
    var measurementId = resolveMeasurementId();
    if (!measurementId) {
      return;
    }
    ensureGtagLoaded(measurementId);
    if (typeof window.gtag === 'function') {
      window.gtag('event', name, params);
    }
  }

  function trackPageView(pageTypeOverride) {
    var pageType = pageTypeOverride || detectPageType();
    track('page_view', {
      page_type: pageType,
      page_lang: detectPageLang(),
      page_path: (window.location && window.location.pathname) || '/',
      display_mode: detectDisplayMode(),
      device_form: detectDeviceForm(),
      has_stylus: detectStylusSupport(),
    });
  }

  function classifyErrorMessage(raw) {
    var text = String(raw || '').toLowerCase();
    if (!text) return 'unknown';
    if (text.indexOf('indexeddb') !== -1 || text.indexOf('quota') !== -1) {
      return 'browser_storage_error';
    }
    if (text.indexOf('cors') !== -1 || text.indexOf('failed to fetch') !== -1) {
      return 'network_or_cors';
    }
    if (text.indexOf('wasm') !== -1 || text.indexOf('canvaskit') !== -1) {
      return 'renderer_asset_load';
    }
    if (text.indexOf('chunk') !== -1 || text.indexOf('loading') !== -1) {
      return 'script_load_error';
    }
    return 'js_exception';
  }

  function detectReferrerDomain() {
    try {
      if (!document.referrer) return 'direct';
      var refUrl = new URL(document.referrer);
      if (refUrl.hostname === window.location.hostname) return 'self';
      return refUrl.hostname || 'unknown';
    } catch (_) {
      return 'unknown';
    }
  }

  function detectViewportBucket() {
    var width = window.innerWidth || 1024;
    if (width < 600) return '<600';
    if (width < 900) return '600-900';
    if (width < 1280) return '900-1280';
    return '>=1280';
  }

  function detectColorScheme() {
    try {
      if (
        window.matchMedia &&
        window.matchMedia('(prefers-color-scheme: dark)').matches
      ) {
        return 'dark';
      }
    } catch (_) {}
    return 'light';
  }

  function setupEnvironmentAndEngagement(pageType) {
    var dpr = window.devicePixelRatio || 1;
    var dprBucket = dpr >= 3 ? '3x+' : dpr >= 2 ? '2x' : '1x';
    track('web_environment_profile', {
      page_type: pageType,
      viewport_bucket: detectViewportBucket(),
      dpr_bucket: dprBucket,
      color_scheme: detectColorScheme(),
      browser_lang: (navigator.language || 'en').slice(0, 16),
      touch_points: navigator.maxTouchPoints || 0,
      online_status: navigator.onLine === false ? 'offline' : 'online',
      referrer_domain: detectReferrerDomain(),
    });

    var activeMs = 0;
    var visibleSince = document.visibilityState === 'visible' ? Date.now() : 0;
    var maxScrollPct = 0;
    var longTaskCount = 0;
    var fcpMs = 0;
    var ttfbMs = 0;
    var jankPainEmitted = false;
    var sentScrollMilestones = {};
    var pricingVisibleSince = 0;
    var pricingDwellMs = 0;
    var pricingViewed = false;

    try {
      var navEntries =
        window.performance &&
        typeof window.performance.getEntriesByType === 'function'
          ? window.performance.getEntriesByType('navigation')
          : [];
      if (navEntries && navEntries.length > 0 && navEntries[0].responseStart) {
        ttfbMs = Math.round(navEntries[0].responseStart);
      }
    } catch (_) {}

    if (typeof window.PerformanceObserver === 'function') {
      try {
        var paintObserver = new window.PerformanceObserver(function (list) {
          var entries = list.getEntries();
          for (var i = 0; i < entries.length; i++) {
            if (entries[i].name === 'first-contentful-paint') {
              fcpMs = Math.round(entries[i].startTime);
              if (fcpMs >= 3500) {
                track('pain_point_signal', {
                  pain_category: 'slow_web_fcp',
                  context: pageType,
                  duration_ms: fcpMs,
                });
              }
            }
          }
        });
        paintObserver.observe({ type: 'paint', buffered: true });
      } catch (_) {}

      try {
        var longTaskObserver = new window.PerformanceObserver(function (list) {
          var entries = list.getEntries();
          longTaskCount += entries.length;
          if (!jankPainEmitted && longTaskCount >= 5) {
            jankPainEmitted = true;
            track('pain_point_signal', {
              pain_category: 'web_ui_jank',
              context: pageType,
              long_task_count: longTaskCount,
            });
          }
        });
        longTaskObserver.observe({ type: 'longtask', buffered: true });
      } catch (_) {}
    }

    if (pageType !== 'app') {
      var pricingSection = document.getElementById('pricing');
      if (pricingSection && typeof window.IntersectionObserver === 'function') {
        var pricingObserver = new window.IntersectionObserver(
          function (entries) {
            for (var i = 0; i < entries.length; i++) {
              if (entries[i].isIntersecting) {
                pricingViewed = true;
                if (pricingVisibleSince === 0) {
                  pricingVisibleSince = Date.now();
                }
              } else if (pricingVisibleSince > 0) {
                pricingDwellMs += Date.now() - pricingVisibleSince;
                pricingVisibleSince = 0;
              }
            }
          },
          { threshold: 0.25 },
        );
        pricingObserver.observe(pricingSection);
      }

      window.addEventListener(
        'scroll',
        function () {
          var doc = document.documentElement;
          var body = document.body;
          var scrollTop =
            window.pageYOffset || doc.scrollTop || body.scrollTop || 0;
          var scrollHeight =
            (doc.scrollHeight || body.scrollHeight || 0) - window.innerHeight;
          if (scrollHeight <= 0) return;
          var pct = Math.min(100, Math.round((scrollTop / scrollHeight) * 100));
          if (pct > maxScrollPct) {
            maxScrollPct = pct;
          }
          var milestones = [25, 50, 75, 100];
          for (var i = 0; i < milestones.length; i++) {
            var m = milestones[i];
            if (pct >= m && !sentScrollMilestones[m]) {
              sentScrollMilestones[m] = true;
              track('scroll_depth', {
                percent_scrolled: m,
                page_type: pageType,
                page_lang: detectPageLang(),
              });
            }
          }
        },
        { passive: true },
      );

      document.addEventListener('copy', function () {
        track('support_text_copied', {
          page_type: pageType,
          page_lang: detectPageLang(),
        });
      });
    }

    window.addEventListener('online', function () {
      track('network_status_changed', {
        status: 'online',
        page_type: pageType,
      });
    });

    window.addEventListener('offline', function () {
      track('network_status_changed', {
        status: 'offline',
        page_type: pageType,
      });
    });

    function flushEngagement() {
      if (visibleSince > 0) {
        activeMs += Date.now() - visibleSince;
        visibleSince = 0;
      }
      if (pricingVisibleSince > 0) {
        pricingDwellMs += Date.now() - pricingVisibleSince;
        pricingVisibleSince = 0;
      }
      var activeSeconds = Math.round(activeMs / 1000);
      if (activeSeconds <= 0 && longTaskCount === 0) return;
      var summaryParams = {
        page_type: pageType,
        page_lang: detectPageLang(),
        active_seconds: activeSeconds,
        max_scroll_pct: maxScrollPct,
        long_task_count: longTaskCount,
        fcp_ms: fcpMs,
        ttfb_ms: ttfbMs,
        device_form: detectDeviceForm(),
      };
      if (pageType !== 'app') {
        summaryParams.pricing_viewed = pricingViewed;
        summaryParams.pricing_dwell_sec = Math.round(pricingDwellMs / 1000);
      }
      track('session_engagement_summary', summaryParams, { beacon: true });
      activeMs = 0;
      pricingDwellMs = 0;
    }

    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'hidden') {
        flushEngagement();
      } else if (visibleSince === 0) {
        visibleSince = Date.now();
      }
    });
    window.addEventListener('pagehide', flushEngagement);
  }

  function setupAppTelemetry() {
    var pageType = detectPageType();
    trackPageView(pageType);
    setupEnvironmentAndEngagement(pageType);

    if (pageType === 'offline') {
      track('offline_fallback_hit', {
        display_mode: detectDisplayMode(),
        device_form: detectDeviceForm(),
      });
    }

    if (pageType === 'not_found') {
      track('pain_point_signal', {
        pain_category: 'page_not_found',
        context: detectDeviceForm(),
      });
    }

    if (pageType === 'app') {
      track('web_app_bootstrap', {
        display_mode: detectDisplayMode(),
        device_form: detectDeviceForm(),
        has_stylus: detectStylusSupport(),
      });

      function recordFirstFrame() {
        if (firstFrameRecorded) return;
        firstFrameRecorded = true;
        var startupMs =
          typeof window.inkLayerFirstFrameMs === 'number'
            ? Math.round(window.inkLayerFirstFrameMs)
            : window.performance && typeof window.performance.now === 'function'
            ? Math.round(window.performance.now())
            : 0;
        track('web_first_frame', {
          startup_ms: startupMs,
          startup_bucket:
            startupMs < 1500
              ? 'fast'
              : startupMs < 4000
                ? 'moderate'
                : 'slow',
          display_mode: detectDisplayMode(),
          device_form: detectDeviceForm(),
        });
        if (startupMs >= 5000) {
          track('pain_point_signal', {
            pain_category: 'slow_web_startup',
            context: detectDeviceForm(),
            duration_ms: startupMs,
          });
        }
      }
      if (typeof window.inkLayerFirstFrameMs === 'number') {
        recordFirstFrame();
      } else {
        window.addEventListener('flutter-first-frame', recordFirstFrame, { once: true });
      }

      window.addEventListener('beforeinstallprompt', function () {
        track('pwa_install_prompt_shown', {
          device_form: detectDeviceForm(),
        });
      });

      window.addEventListener('appinstalled', function () {
        track('pwa_installed', {
          device_form: detectDeviceForm(),
        });
      });

      checkWebStorageHealth();
    }

    setupDomTracking();
    setupRuntimeErrorCapture(pageType);
  }

  function checkWebStorageHealth() {
    var localStorageOk = false;
    try {
      var probeKey = '__inklayer_ga_probe__';
      window.localStorage.setItem(probeKey, '1');
      window.localStorage.removeItem(probeKey);
      localStorageOk = true;
    } catch (_) {
      localStorageOk = false;
    }

    var indexedDbOk = typeof window.indexedDB !== 'undefined';
    if (!localStorageOk || !indexedDbOk) {
      track('pain_point_signal', {
        pain_category: 'browser_storage_unavailable',
        context: !indexedDbOk ? 'indexeddb_missing' : 'localstorage_blocked',
      });
    }

    if (
      navigator.storage &&
      typeof navigator.storage.estimate === 'function'
    ) {
      navigator.storage
        .estimate()
        .then(function (estimate) {
          var quotaMb = estimate.quota
            ? Math.round(estimate.quota / (1024 * 1024))
            : 0;
          var usageMb = estimate.usage
            ? Math.round(estimate.usage / (1024 * 1024))
            : 0;
          track('web_storage_health', {
            local_storage_ok: localStorageOk ? 'true' : 'false',
            indexed_db_ok: indexedDbOk ? 'true' : 'false',
            quota_bucket:
              quotaMb === 0
                ? 'unknown'
                : quotaMb < 100
                  ? '<100MB'
                  : quotaMb < 1024
                    ? '100MB-1GB'
                    : '>1GB',
            usage_mb: usageMb,
          });
        })
        .catch(function () {});
    }
  }

  function setupDomTracking() {
    var engagedPlans = {};

    document.addEventListener('click', function (event) {
      var target = event.target;
      if (!target || typeof target.closest !== 'function') return;

      var planCard = target.closest('[data-analytics-plan-card]');
      if (planCard) {
        var engagedPlanId = planCard.getAttribute('data-analytics-plan') || '';
        if (engagedPlanId && !engagedPlans[engagedPlanId]) {
          engagedPlans[engagedPlanId] = true;
          track('pricing_plan_engage', {
            plan_id: engagedPlanId,
            interaction: target.closest('[data-analytics-click]')
              ? 'cta'
              : 'card',
            page_type: detectPageType(),
            page_lang: detectPageLang(),
          });
        }
      }

      var el = target.closest('[data-analytics-click]');
      if (!el) return;
      var action = el.getAttribute('data-analytics-click');
      var topic = el.getAttribute('data-analytics-topic') || '';
      var clickParams = {
        topic: topic,
        page_type: detectPageType(),
        page_lang: detectPageLang(),
      };
      var planId =
        el.getAttribute('data-analytics-plan') ||
        (planCard && planCard.getAttribute('data-analytics-plan')) ||
        '';
      var placement = el.getAttribute('data-analytics-placement') || '';
      var ctaType = el.getAttribute('data-analytics-cta-type') || '';
      if (planId) clickParams.plan_id = planId;
      if (placement) clickParams.placement = placement;
      if (ctaType) clickParams.cta_type = ctaType;
      track(action, clickParams);
    });

    if (typeof window.IntersectionObserver !== 'function') {
      return;
    }
    var observed = document.querySelectorAll('[data-analytics-topic]');
    if (!observed || observed.length === 0) return;

    var seenTopics = {};
    var observer = new window.IntersectionObserver(
      function (entries) {
        for (var i = 0; i < entries.length; i++) {
          var entry = entries[i];
          if (!entry.isIntersecting) continue;
          var topic = entry.target.getAttribute('data-analytics-topic');
          if (!topic || seenTopics[topic]) continue;
          seenTopics[topic] = true;
          var impressionEvent =
            entry.target.getAttribute('data-analytics-event') ||
            'support_topic_interest';
          var impressionParams = {
            topic: topic,
            page_type: detectPageType(),
            page_lang: detectPageLang(),
          };
          var planId = entry.target.getAttribute('data-analytics-plan') || '';
          if (planId) {
            impressionParams.plan_id = planId;
          }
          track(impressionEvent, impressionParams);
          observer.unobserve(entry.target);
        }
      },
      { threshold: 0.5 },
    );

    for (var j = 0; j < observed.length; j++) {
      observer.observe(observed[j]);
    }
  }

  function setupRuntimeErrorCapture(pageType) {
    window.addEventListener('error', function (event) {
      if (runtimeErrorCount >= 10) return;
      runtimeErrorCount++;
      track('app_runtime_error', {
        source: 'js_window',
        error_category: classifyErrorMessage(event && event.message),
        screen: pageType,
      });
    });

    window.addEventListener('unhandledrejection', function (event) {
      if (runtimeErrorCount >= 10) return;
      runtimeErrorCount++;
      var reason = event && event.reason;
      var msg =
        (reason && (reason.message || reason.name)) || String(reason || '');
      track('app_runtime_error', {
        source: 'js_promise',
        error_category: classifyErrorMessage(msg),
        screen: pageType,
      });
    });
  }

  window.InkLayerAnalytics = {
    init: function (options) {
      var id = resolveMeasurementId(options && options.measurementId);
      if (id && isTrackingAllowed()) {
        ensureGtagLoaded(id);
      }
      return id;
    },
    track: track,
    trackPageView: trackPageView,
    setOptOut: function (optedOut) {
      safeLocalStorageSet(OPT_OUT_KEY, optedOut ? '1' : null);
      var id = resolveMeasurementId();
      if (id) {
        window['ga-disable-' + id] = Boolean(optedOut);
      }
    },
    isOptedOut: isOptedOut,
    grantConsent: function () {
      safeLocalStorageSet(CONSENT_KEY, '1');
      var id = resolveMeasurementId();
      if (id) {
        ensureGtagLoaded(id);
      }
    },
    getBufferedEvents: function () {
      return bufferedEvents.slice();
    },
    isConfigured: function () {
      return resolveMeasurementId().length > 0;
    },
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', setupAppTelemetry);
  } else {
    setupAppTelemetry();
  }
})();
