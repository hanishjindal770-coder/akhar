/*
  Google AdSense. Ads stay switched off until both values below are filled in.
  1. Publisher ID (already set).
  2. In AdSense, create a "Display ad" unit and paste its slot number, e.g. '1234567890'.
  Ads appear only in the .ad-slot boxes. Test, quiz and legal pages do not load this file
  or the AdSense tag, so no ads (auto ads included) show there.
*/
const ADSENSE_CLIENT = 'ca-pub-8838962447426224';
const ADSENSE_SLOT = '';

(function () {
  if (!ADSENSE_CLIENT) return;
  // The AdSense script tag is already in every page's <head>; only add it if a page is missing it.
  if (!document.querySelector('script[src*="adsbygoogle.js"]')) {
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADSENSE_CLIENT;
    s.crossOrigin = 'anonymous';
    document.head.appendChild(s);
  }
  if (!ADSENSE_SLOT) return;
  document.querySelectorAll('.ad-slot').forEach(el => {
    el.hidden = false;
    el.innerHTML = '<span class="ad-label">Advertisement</span><ins class="adsbygoogle" style="display:block" data-ad-client="' + ADSENSE_CLIENT + '" data-ad-slot="' + ADSENSE_SLOT + '" data-ad-format="auto" data-full-width-responsive="true"></ins>';
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
  });
})();
