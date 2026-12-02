// getJSON: fetch a URL and parse its JSON reply, giving up after `ms` milliseconds (default 20 s) so a
// stalled feed shows the page's own "could not load" message instead of hanging for ever.
// Source: the Fetch API with an AbortController (https://developer.mozilla.org/docs/Web/API/AbortController).
// Throws on a network error, a timeout (AbortError) or a non-2xx reply ('HTTP <status>'); sends exactly the
// request it is given (no extra headers or options), one request per call.
// Used by: weather.html, outdoors.html, fires.html, rivers.html, sea.html, quakes.html.
async function getJSON(url,ms=20000){const c=new AbortController(),t=setTimeout(()=>c.abort(),ms);try{const r=await fetch(url,{signal:c.signal});if(!r.ok)throw new Error('HTTP '+r.status);return await r.json()}finally{clearTimeout(t)}}
