const VERSION='hot-trends-social-20261231-3'
const files=['./','index.html','sb.js','robot.webp','manifest.webmanifest','mark-192.png','mark-512.png'].map(x=>new URL(x,self.registration.scope).href)
self.addEventListener('install',event=>event.waitUntil(caches.open(VERSION).then(c=>c.addAll(files)).then(()=>self.skipWaiting())))
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('hot-trends-social-')&&k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim())))
self.addEventListener('fetch',event=>{
 const request=event.request,url=new URL(request.url)
 url.search='';url.hash=''
 if(request.method!=='GET'||!files.includes(url.href))return
 event.respondWith((async()=>{
 let cache=await caches.open(VERSION)
 try{let r=await fetch(request);if(r.ok&&r.status===200)await cache.put(url.href,r.clone());return r}
 catch{return (await cache.match(url.href))||Response.error()}
 })())
})
