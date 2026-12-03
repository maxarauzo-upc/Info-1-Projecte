# APUNT PER AL CONTROL DEL DIA 11: Aquesta classe guarda tota la info de cada vol.
# Important: a la V3 guardo 'original_departure_time' i 'delay_minutes' perquè l'Algorisme C pot retardar vols
# i necessito poder restaurar l'hora original quan canvio d'algorisme!
class Flight:
    def __init__(self, flight_id, dep_time, arr_time, dep_airport, arr_airport, passengers):
        self.id = flight_id
        self.original_departure_time = dep_time
        self.original_arrival_time = arr_time
        self.departure_time = dep_time
        self.arrival_time = arr_time
        self.departure_airport = dep_airport
        self.arrival_airport = arr_airport
        self.passengers = int(passengers)
        self.assigned_aircraft = None
        self.delay_minutes = 0

# Aquesta funció passa una hora en text (ex: "14:30") a minuts totals des de mitjanit (870 min).
# La faig servir tota l'estona per poder restar hores i comprovar si hi ha 120 minuts d'escala!
def TimeToMinutes(time_str):
    parts = time_str.split(":")
    return int(parts[0]) * 60 + int(parts[1])

# Aquesta fa el camí invers: passa minuts totals a format "HH:MM" per quan calculo la nova hora amb retard a l'Algorisme C.
def MinutesToTime(total_mins):
    total_mins = total_mins % (24 * 60)
    hours = total_mins // 60
    mins = total_mins % 60
    return f"{hours:02d}:{mins:02d}"

# Calcula quant dura un vol en minuts. Si arriba passades les 00:00 (arr < dep), sumo 24*60 minuts perquè no doni negatiu.
def FlightDuration(flight):
    dep = TimeToMinutes(flight.departure_time)
    arr = TimeToMinutes(flight.arrival_time)
    if arr < dep:
        arr += 24 * 60
    return arr - dep

# Neteja totes les assignacions i retards abans d'executar un algorisme nou (A, B o C) per no barrejar resultats.
def ResetAssignments(operations):
    for f in operations:
        f.assigned_aircraft = None
        f.departure_time = f.original_departure_time
        f.arrival_time = f.original_arrival_time
        f.delay_minutes = 0

def LoadFlights(filename="Operations.txt"):
    flights = []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                parts = line.strip().split()
                if len(parts) >= 6:
                    flights.append(Flight(parts[0], parts[1], parts[2], parts[3], parts[4], int(parts[5])))
    except FileNotFoundError:
        pass
    return flights

if __name__ == "__main__":
    vols = LoadFlights("Operations.txt")
    print(f"Vols carregats: {len(vols)}")
    if vols:
        print(f"Vol {vols[0].id}: {vols[0].departure_airport}->{vols[0].arrival_airport}, Durada: {FlightDuration(vols[0])} min")