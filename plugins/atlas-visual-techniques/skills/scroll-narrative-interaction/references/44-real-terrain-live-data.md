# 44 · Real 3D terrain fused with live public data

**Says:** the terrain comes from real public elevation data, not a photo or a generative model. On top
of it run several live public sources at once (flights, ships, trains, weather satellite, tides,
earthquakes), each on its own cycle, all in the same scene. The place feels alive because it *is*
changing while the visitor watches.
**Tier:** strong · ~1.0 MB · draws only when scroll changes · WebGL.

## How it works
Real terrain (elevation plus land cover from a public source) is the fixed base. On top, one layer
per live source, each with its own refresh rate, all anchored to the terrain's geographic coordinates.

## Recipe (the Andes and this month's earthquakes)
1. Terrain from public elevation (**NOAA** relief, USGS 3DEP, NOAA Terrain Tiles), not a painted
   heightmap or photo, so the place is measurable. The demo used 400×500 points with 12× vertical
   exaggeration.
2. **Elevation in two 8-bit channels** (a 16-bit PNG becomes 8 bits in the browser).
3. Each live source is its own layer, with its own refresh frequency and a **visible credit**. Here
   the USGS feed of the last 30 days of earthquakes is placed at real depth.
4. Anchor everything to the same lat/lon to scene transform, so a new layer only needs latitude and
   longitude.
5. A **section cut** with the camera looking along the trench reveals the earthquakes drawing the Nazca
   plate diving under the continent. The subduction is only visible in a cut.

```js
const toScene = (lat, lon, depthKm = 0) => new THREE.Vector3(
  (lon - lon0) * kx, -depthKm * kz * exaggeration, -(lat - lat0) * ky);
async function layer(name, url, every, draw){
  try { const r = await fetch(url); draw(await r.json()); setStatus(name, 'live', new Date()); }
  catch { setStatus(name, 'no data right now'); }      // never block the whole scene
  setTimeout(() => layer(name, url, every, draw), every);
}
layer('USGS earthquakes (30 days)', 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.geojson', 10*60e3, drawQuakes);
```

## Pitfalls
- Live public sources go down or lag. The scene needs a per-layer "no data right now" state, never a
  frozen experience.
- Citing each layer's source on the page prevents the question "is this real or decorative?", which
  kills the credibility of everything else.
- Each public source has its own rate limit, so throttle per layer.

## Accessibility
The terrain is navigated by scroll, so offer shortcuts to jump straight to a section without relying
only on continuous scroll.

## Don't use when
The data isn't geographic. That is family 42 (position as category, not real place).

## References
Pit Stop "Highway 1 live": California coast from USGS 3DEP/NOAA elevation and USGS NLCD land cover,
Overture Maps buildings, scroll to drive. On top it has nine independent public sources, each credited:
aircraft (adsb.lol), ships (aisstream.io), trains (Amtraker), NOAA GOES-West via NASA GIBS, iNaturalist
sightings, NOAA tides and buoys, Launch Library 2 rocket launches, NWS alerts, USGS quakes and CHP
traffic incidents.
