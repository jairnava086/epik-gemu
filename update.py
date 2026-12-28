import json, urllib.request
from datetime import datetime, timezone

URL = ("https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions"
       "?locale=en-US&country=MX&allowCountries=MX")
req = urllib.request.Request(URL, headers={"User-Agent": "freebie-radar"})
data = json.load(urllib.request.urlopen(req, timeout=30))
now = datetime.now(timezone.utc)
when = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
games = []
for g in data["data"]["Catalog"]["searchStore"]["elements"]:
    for group in (g.get("promotions") or {}).get("promotionalOffers") or []:
        for o in group["promotionalOffers"]:
            free = o["discountSetting"]["discountPercentage"] == 0
            if not (free and when(o["startDate"]) <= now < when(o["endDate"])):
                continue
            maps = (g.get("catalogNs") or {}).get("mappings") or g.get("offerMappings") or []
            slug = maps[0]["pageSlug"] if maps else None
            img = next((i["url"] for i in g.get("keyImages", [])
                        if i["type"] in ("OfferImageWide", "DieselStoreFrontWide")), "")
            games.append({"title": g["title"], "end": o["endDate"], "image": img,
                          "url": f"https://store.epicgames.com/p/{slug}" if slug
                                 else "https://store.epicgames.com/free-games"})
if not games:
    raise SystemExit("No free games found; keeping the last published site")
json.dump(games, open("site/games.json", "w"))
print([g["title"] for g in games])
