class Airport:
    def __init__(self, code, longitude, latitude, description="", tax=250.0):
        self.code = code
        self.longitude = float(longitude)
        self.latitude = float(latitude)
        self.description = description
        self.tax = float(tax)


def LoadAirports(filename="Airports.txt"):
    airports = {}
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in lines[1:]:
                parts = line.strip().split()
                if len(parts) >= 2:
                    code = parts[0]
                    coords = parts[1].split(",")
                    lon = float(coords[0])
                    lat = float(coords[1])

                    # Comprobamos si el último elemento es una tasa numérica
                    tax = 250.0
                    desc_parts = parts[2:]
                    if len(desc_parts) > 0:
                        try:
                            tax = float(desc_parts[-1])
                            desc_parts = desc_parts[:-1]
                        except ValueError:
                            pass
                    desc = " ".join(desc_parts)
                    airports[code] = Airport(code, lon, lat, desc, tax)
    except FileNotFoundError:
        pass
    return airports


if __name__ == "__main__":
    aps = LoadAirports("Airports.txt")
    print(f"Aeropuertos cargados: {len(aps)}")
    if "EGLL" in aps:
        print(f"Ejemplo EGLL: {aps['EGLL'].description}, Tasa: {aps['EGLL'].tax} €")