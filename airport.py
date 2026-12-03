# APUNT PER AL CONTROL DEL DIA 11: Aquesta classe representa cada aeroport.
# Guardo el codi ICAO, la longitud, la latitud, el nom i la taxa aeroportuària (tax) que em demanen a la V3.
class Airport:
    def __init__(self, code, longitude, latitude, description="", tax=250.0):
        self.code = code
        self.longitude = float(longitude)
        self.latitude = float(latitude)
        self.description = description
        self.tax = float(tax)


# Aquesta funció llegeix el fitxer Airports.txt i em retorna un diccionari {codi: objecte Airport}.
# M'he d'enrecordar que comença a llegir des de la línia 1 (lines[1:]) per saltar-me la capçalera!
def LoadAirports(filename="Airports.txt"):
    airports = {}
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in lines[1:]:
                parts = line.strip().split()
                if len(parts) >= 2:
                    code = parts[0]
                    # Separo longitud i latitud perquè al txt venen juntes separades per una coma
                    coords = parts[1].split(",")
                    lon = float(coords[0])
                    lat = float(coords[1])

                    # Comprovo si l'últim element de la línia és un número per agafar-lo com a taxa; si no, poso 250 € per defecte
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


# Bloc de proves (Test): em serveix per comprovar que el fitxer llegeix bé els aeroports sense obrir la interfície.
if __name__ == "__main__":
    aps = LoadAirports("Airports.txt")
    print(f"Aeroports carregats: {len(aps)}")
    if "EGLL" in aps:
        print(f"Exemple EGLL: {aps['EGLL'].description}, Taxa: {aps['EGLL'].tax} €")