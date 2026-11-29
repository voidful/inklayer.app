(function () {
  'use strict';

  /**
   * Central Google Analytics 4 configuration for InkLayer Web.
   *
   * Replace `measurementId` with your GA4 Measurement ID (e.g. 'G-XXXXXXXXXX'),
   * or build Flutter Web with `--dart-define=GA_MEASUREMENT_ID=G-XXXXXXXXXX`.
   *
   * Set `debug: true` (or visit with `?ga_debug=1`) to inspect events in the
   * browser console and `window.InkLayerAnalytics.getBufferedEvents()`.
   */
  window.INKLAYER_GA_CONFIG = Object.assign(
    {
      measurementId: 'G-HVNSRRST1R',
      debug: false,
      requireConsent: false,
      respectDoNotTrack: false,
    },
    window.INKLAYER_GA_CONFIG || {},
  );
})();
