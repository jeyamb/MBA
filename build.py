"""Generate the MBA home icons and its content-hashed service worker.

Run after editing the home page (index.html or manifest.json):  python build.py
Each app folder (mba-study-guide/, mba-notebook-pwa/) keeps its own sw.js and icons.
"""
import hashlib
import pathlib

HERE = pathlib.Path(__file__).parent
SHELL = ["index.html", "manifest.json", "icon-192.png", "icon-512.png"]


def make_icons():
    from PIL import Image, ImageDraw, ImageFont

    for size in (192, 512):
        img = Image.new("RGBA", (size, size), (15, 87, 87, 255))  # #0f5757
        d = ImageDraw.Draw(img)
        pad = size // 12
        d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=size // 6,
                            fill=(15, 87, 87, 255), outline=(226, 240, 239, 255),
                            width=max(2, size // 64))
        font = None
        for name, scale in (("georgiab.ttf", 0.58), ("DejaVuSerif-Bold.ttf", 0.55), ("arialbd.ttf", 0.55)):
            try:
                font = ImageFont.truetype(name, int(size * scale))
                break
            except OSError:
                continue
        font = font or ImageFont.load_default()
        box = d.textbbox((0, 0), "M", font=font)
        tw, th = box[2] - box[0], box[3] - box[1]
        d.text(((size - tw) / 2 - box[0], (size - th) / 2 - box[1]), "M", font=font, fill=(255, 255, 255, 255))
        img.save(HERE / f"icon-{size}.png")
        print(f"wrote icon-{size}.png")


SW = """// MBA home service worker: caches the home page only.
// Each app folder (mba-study-guide/, mba-notebook-pwa/) has its own service worker,
// so requests for those folders are left alone here.
const CACHE = 'mba-home-%(digest)s';
const SHELL = %(shell)s;

self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL.map((p) => './' + p).concat('./'))));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      // only the MBA home's own old caches: other sites share this origin and keep theirs
      Promise.all(keys.filter((k) => k !== CACHE && k.indexOf('mba-home-') === 0).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  const scope = new URL(self.registration.scope);
  if (url.origin !== scope.origin || !url.pathname.startsWith(scope.pathname)) return;
  const rel = url.pathname.slice(scope.pathname.length);
  if (rel !== '' && SHELL.indexOf(rel) === -1) return;   // an app folder: not ours
  e.respondWith(
    caches.open(CACHE).then((c) => c.match(e.request, { ignoreSearch: true }).then((hit) =>
      hit ||
      fetch(e.request).then((res) => {
        if (res.ok) c.put(e.request, res.clone()).catch(() => {});
        return res;
      }).catch(() => c.match('./index.html'))
    ))
  );
});

self.addEventListener('message', (e) => {
  if (!e.data) return;
  if (e.data.type === 'SKIP_WAITING') self.skipWaiting();
  if (e.data.type === 'GET_VERSION' && e.ports && e.ports[0]) {
    e.ports[0].postMessage({ version: CACHE });
  }
});
"""


def make_sw():
    h = hashlib.sha1()
    for name in SHELL:
        h.update((HERE / name).read_bytes())
    digest = h.hexdigest()[:10]
    shell = "[" + ", ".join("'%s'" % p for p in SHELL) + "]"
    (HERE / "sw.js").write_text(SW % {"digest": digest, "shell": shell}, encoding="utf-8", newline="\n")
    print(f"wrote sw.js (CACHE = mba-home-{digest})")


if __name__ == "__main__":
    make_icons()
    make_sw()
