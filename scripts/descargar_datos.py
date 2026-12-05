"""Descarga de OpenStreetMap los CT, transformadores y subestaciones de la provincia de Sevilla
y los guarda en data/sevilla.json para que la app busque sin depender de servidores externos."""
import json, time, urllib.parse, urllib.request, datetime, pathlib

SERVIDORES = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
CONSULTA = """[out:json][timeout:600];
area["ISO3166-2"="ES-SE"]->.a;
(nwr["power"="substation"](area.a);nwr["power"="transformer"](area.a););
out center tags;"""
CAMPOS = {"power", "substation", "transformer", "operator", "owner", "name", "ref", "description",
          "voltage", "addr:street", "addr:city", "addr:housenumber", "location", "note", "frequency"}


def descargar():
    datos = urllib.parse.urlencode({"data": CONSULTA}).encode()
    for vuelta in range(3):
        for url in SERVIDORES:
            try:
                print("Probando", url, flush=True)
                req = urllib.request.Request(url, data=datos, headers={"User-Agent": "ct-endesa-app (uso personal)"})
                with urllib.request.urlopen(req, timeout=700) as r:
                    d = json.load(r)
                if d.get("elements"):
                    return d["elements"]
                print("Respuesta vacía:", d.get("remark"), flush=True)
            except Exception as e:  # noqa: BLE001
                print("Falló:", e, flush=True)
        time.sleep(60 * (vuelta + 1))
    raise SystemExit("Ningún servidor respondió")


def main():
    elementos = []
    for e in descargar():
        lat = e.get("lat", e.get("center", {}).get("lat"))
        lon = e.get("lon", e.get("center", {}).get("lon"))
        if lat is None:
            continue
        tags = {k: v for k, v in e.get("tags", {}).items() if k in CAMPOS or k.startswith("ref:")}
        elementos.append({"id": f'{e["type"]}/{e["id"]}', "lat": round(lat, 7), "lon": round(lon, 7), "tags": tags})
    elementos.sort(key=lambda x: x["id"])
    salida = pathlib.Path(__file__).resolve().parent.parent / "data" / "sevilla.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    previo = json.loads(salida.read_text()) if salida.exists() else {}
    if previo.get("elementos") == elementos:
        print("Sin cambios"); return
    salida.write_text(json.dumps({"fecha": datetime.date.today().isoformat(), "elementos": elementos},
                                 ensure_ascii=False, separators=(",", ":")))
    print("Guardados", len(elementos), "elementos")


if __name__ == "__main__":
    main()
