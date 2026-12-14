'use strict';
// Preserve existing deep links and explicit legacy mode. Never redirect embedded pages.
if(window===window.top&&/^https?:$/.test(location.protocol)&&!location.search&&!location.hash)location.replace(new URL('studio/',location.href));
