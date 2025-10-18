import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

gabrielle_track = gpd.read_file("C:\\Users\\ivand\\Desktop\\al072025_best_track\\AL072025_lin.shp")

def parse_hurdat2(file_path):
    records = []
    with open(file_path, "r") as f:
        cyclone_id, cyclone_name, cyclone_num = None, None, None
        for line in f:
            parts = [p.strip() for p in line.split(",")]
            
            # Cabecera del ciclón
            if len(parts) == 4:
                cyclone_id = parts[0]
                cyclone_name = parts[1]
                cyclone_num = parts[2]
                continue
            
            # Línea de datos de trayectoria
            if len(parts) >= 8:
                date = parts[0]
                time = parts[1]
                record = {
                    "cyclone_id": cyclone_id,       # AL011851
                    "cyclone_name": cyclone_name,   # UNNAMED o nombre real
                    "cyclone_num": cyclone_num,     # número de ciclón
                    "date": date,
                    "time": time,
                    "record_identifier": parts[2],
                    "status": parts[3],  # HU = hurricane, TS = tropical storm, etc.
                    "lat": parts[4],
                    "lon": parts[5],
                    "max_wind": parts[6],
                    "min_pressure": parts[7] if parts[7] != "-999" else None,
                }
                records.append(record)
    
    df = pd.DataFrame(records)
    
    # Crear columna datetime
    df["datetime"] = pd.to_datetime(df["date"] + df["time"], format="%Y%m%d%H%M", errors="coerce")
    
    # Convertir lat/lon a numérico
    def convert_coord(coord):
        if coord.endswith("N"):
            return float(coord[:-1])
        elif coord.endswith("S"):
            return -float(coord[:-1])
        elif coord.endswith("E"):
            return float(coord[:-1])
        elif coord.endswith("W"):
            return -float(coord[:-1])
        return None
    
    df["lat"] = df["lat"].apply(convert_coord)
    df["lon"] = df["lon"].apply(convert_coord)
    
    return df

# Uso
file_path = "C:\\Users\\ivand\\Desktop\\HURDAT2_1851_2024.txt"
df = parse_hurdat2(file_path)

print(df.head())

# ...existing code...

# Filtrar por huracanes y tormentas tropicales
huracanes = df[df["status"] == "HU"]
tormentas = df[df["status"] == "TS"]

plt.figure(figsize=(12, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

# Fondo atractivo: agregar imágenes de relieve y océanos
ax.stock_img()  # Imagen de fondo natural
ax.add_feature(cfeature.LAND, zorder=0, edgecolor='black')
ax.add_feature(cfeature.OCEAN, zorder=0)
ax.add_feature(cfeature.COASTLINE)
ax.add_feature(cfeature.BORDERS, linestyle=':')

ax.set_extent([-100, 5, 0, 50], crs=ccrs.PlateCarree())

# Graficar trayectorias de huracanes
for cid in huracanes["cyclone_id"].unique():
    track = huracanes[huracanes["cyclone_id"] == cid]
    ax.plot(track["lon"], track["lat"], color="red", linewidth=1, alpha=0.4, label="Huracán" if cid == huracanes["cyclone_id"].unique()[0] else "")

# Graficar trayectorias de tormentas tropicales
for cid in tormentas["cyclone_id"].unique():
    track = tormentas[tormentas["cyclone_id"] == cid]
    ax.plot(track["lon"], track["lat"], color="blue", linewidth=1, alpha=0.3, label="Tormenta Tropical" if cid == tormentas["cyclone_id"].unique()[0] else "")

# Graficar la trayectoria de Gabrielle
gabrielle_track.plot(ax=ax, color="magenta", markersize=50, zorder=10, label = "Gabrielle", linewidth=2)

plt.title("Trayectorias de ciclones: Huracanes (rojo), Tormentas Tropicales (azul), Gabrielle (magenta)\nDatos de HURDAT2 (1851-2024). Fuente: NOAA", fontsize=14, fontweight='bold')
plt.legend()
plt.figtext(0.7, 0.2, "Mapa creado por Iván Domínguez Fuentes", ha="center", fontsize=10)
plt.tight_layout()
plt.savefig("cyclone_tracks_gabrielle.png", dpi=300)
plt.show()
