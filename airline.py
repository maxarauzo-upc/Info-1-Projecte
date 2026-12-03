import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
from flight import TimeToMinutes, MinutesToTime, FlightDuration, ResetAssignments

class Airline:
    def __init__(self, name, fleet, operations, airports=None):
        self.name = name
        self.fleet = fleet
        self.operations = operations
        self.airports = airports if airports is not None else {}

def LoadCosts(filename="costs.txt"):
    costs = {"TICKET": 120.0, "SALARY": 1500.0, "FUELPERMINUTE": 18.5}
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 2 and parts[0].upper() in costs:
                    costs[parts[0].upper()] = float(parts[1])
    except FileNotFoundError:
        pass
    return costs

def AssignFlightsAlgorithmA(airline):
    ResetAssignments(airline.operations)
    assigned_aircrafts = set()

    for flight in airline.operations:
        for aircraft in airline.fleet:
            if aircraft.callsign not in assigned_aircrafts:
                if aircraft.capacity >= flight.passengers and aircraft.initial_airport == flight.departure_airport:
                    flight.assigned_aircraft = aircraft
                    assigned_aircrafts.add(aircraft.callsign)
                    break

def AssignFlightsAlgorithmB(airline):
    ResetAssignments(airline.operations)
    aircraft_flights = {a.callsign: [] for a in airline.fleet}

    for flight in airline.operations:
        for aircraft in airline.fleet:
            assigned = aircraft_flights[aircraft.callsign]
            if len(assigned) == 0:
                if aircraft.capacity >= flight.passengers and aircraft.initial_airport == flight.departure_airport:
                    flight.assigned_aircraft = aircraft
                    assigned.append(flight)
                    break
            elif len(assigned) == 1:
                prev = assigned[0]
                arr_prev = TimeToMinutes(prev.arrival_time)
                dep_next = TimeToMinutes(flight.departure_time)
                if dep_next < arr_prev:
                    dep_next += 24 * 60

                if (aircraft.capacity >= flight.passengers and
                    prev.arrival_airport == flight.departure_airport and
                    (dep_next - arr_prev) >= 120):
                    flight.assigned_aircraft = aircraft
                    assigned.append(flight)
                    break

def AssignFlightsAlgorithmC(airline, max_delay_minutes=180):
    ResetAssignments(airline.operations)
    aircraft_flights = {a.callsign: [] for a in airline.fleet}

    for flight in airline.operations:
        for aircraft in airline.fleet:
            assigned = aircraft_flights[aircraft.callsign]
            if len(assigned) == 0:
                if aircraft.capacity >= flight.passengers and aircraft.initial_airport == flight.departure_airport:
                    flight.assigned_aircraft = aircraft
                    assigned.append(flight)
                    break

        if flight.assigned_aircraft is not None:
            continue

        for aircraft in airline.fleet:
            assigned = aircraft_flights[aircraft.callsign]
            if len(assigned) == 1:
                prev = assigned[0]
                if aircraft.capacity >= flight.passengers and prev.arrival_airport == flight.departure_airport:
                    arr_prev = TimeToMinutes(prev.arrival_time)
                    dep_next = TimeToMinutes(flight.original_departure_time)
                    if dep_next < arr_prev:
                        dep_next += 24 * 60

                    turnaround = dep_next - arr_prev
                    if turnaround >= 120:
                        flight.assigned_aircraft = aircraft
                        assigned.append(flight)
                        break
                    elif 0 <= turnaround < 120:
                        delay = 120 - turnaround
                        if delay <= max_delay_minutes:
                            dur = FlightDuration(flight)
                            flight.delay_minutes = delay
                            flight.departure_time = MinutesToTime(dep_next + delay)
                            flight.arrival_time = MinutesToTime(dep_next + delay + dur)
                            flight.assigned_aircraft = aircraft
                            assigned.append(flight)
                            break

def CalculateFinancialMetrics(airline, costs=None):
    if costs is None:
        costs = LoadCosts("costs.txt")

    total_income = 0.0
    total_salary = 0.0
    total_fuel = 0.0
    total_taxes = 0.0
    assigned_count = 0

    for flight in airline.operations:
        if flight.assigned_aircraft is not None:
            assigned_count += 1
            total_income += flight.passengers * costs["TICKET"]
            total_salary += costs["SALARY"]
            total_fuel += FlightDuration(flight) * costs["FUELPERMINUTE"]

            dep_ap = airline.airports.get(flight.departure_airport)
            arr_ap = airline.airports.get(flight.arrival_airport)
            total_taxes += (dep_ap.tax if dep_ap else 250.0) + (arr_ap.tax if arr_ap else 250.0)

    total_expenses = total_salary + total_fuel + total_taxes
    return {
        "assigned": assigned_count,
        "income": total_income,
        "salary": total_salary,
        "fuel": total_fuel,
        "taxes": total_taxes,
        "expenses": total_expenses,
        "profit": total_income - total_expenses
    }

def EvaluateAllAlgorithmsEconomics(airline, costs=None):
    if costs is None:
        costs = LoadCosts("costs.txt")

    saved = [(f, f.assigned_aircraft, f.departure_time, f.arrival_time, f.delay_minutes) for f in airline.operations]

    AssignFlightsAlgorithmA(airline)
    res_a = CalculateFinancialMetrics(airline, costs)

    AssignFlightsAlgorithmB(airline)
    res_b = CalculateFinancialMetrics(airline, costs)

    AssignFlightsAlgorithmC(airline)
    res_c = CalculateFinancialMetrics(airline, costs)

    for f, ac, dep, arr, dly in saved:
        f.assigned_aircraft = ac
        f.departure_time = dep
        f.arrival_time = arr
        f.delay_minutes = dly

    return {"Algoritmo A": res_a, "Algoritmo B": res_b, "Algoritmo C": res_c}

def GenerateAircraftWorkplanPDF(airline, callsign, output_filename=None):
    aircraft = next((a for a in airline.fleet if a.callsign == callsign), None)
    assigned = [f for f in airline.operations if f.assigned_aircraft and f.assigned_aircraft.callsign == callsign]
    if not aircraft or not assigned:
        return None

    assigned.sort(key=lambda x: TimeToMinutes(x.departure_time))
    if output_filename is None:
        output_filename = f"Workplan_{callsign}.pdf"

    with PdfPages(output_filename) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69), facecolor='white')
        ax = fig.add_subplot(111)
        ax.axis('off')

        ax.text(0.06, 0.94, "PROJECT AEROLINEA INFORMATICA 1 — PLAN DE TRABAJO DIARIO", fontsize=13, fontweight='bold', color='#0F172A')
        ax.text(0.06, 0.91, f"Aeronave: {aircraft.callsign}  |  Modelo: {aircraft.type}  |  Capacidad: {aircraft.capacity} pax  |  Base: {aircraft.initial_airport}",
                fontsize=10, color='#334155', fontweight='bold')
        ax.plot([0.06, 0.94], [0.895, 0.895], color='#0284C7', linewidth=1.8)

        y = 0.84
        total_pax = 0
        total_mins = 0

        for idx, f in enumerate(assigned, start=1):
            dur = FlightDuration(f)
            total_pax += f.passengers
            total_mins += dur

            dep_ap = airline.airports.get(f.departure_airport)
            arr_ap = airline.airports.get(f.arrival_airport)
            dep_name = dep_ap.description if dep_ap and dep_ap.description else f.departure_airport
            arr_name = arr_ap.description if arr_ap and arr_ap.description else f.arrival_airport
            delay_txt = f" [RETRASO: +{f.delay_minutes} min | Orig: {f.original_departure_time}]" if f.delay_minutes > 0 else " [EN HORA]"

            ax.text(0.06, y, f"VUELO #{idx} — ID {f.id}{delay_txt}", fontsize=11.5, fontweight='bold', color='#0F172A')
            y -= 0.03
            ax.text(0.08, y, f"• Salida:   {f.departure_airport} ({dep_name}) — {f.departure_time}", fontsize=10, color='#1E293B')
            y -= 0.025
            ax.text(0.08, y, f"• Llegada:  {f.arrival_airport} ({arr_name}) — {f.arrival_time}", fontsize=10, color='#1E293B')
            y -= 0.025
            ax.text(0.08, y, f"• Carga:    {f.passengers} / {aircraft.capacity} pasajeros  |  Duración: {dur} min", fontsize=9.5, color='#475569')
            y -= 0.045

        ax.plot([0.06, 0.94], [y + 0.015, y + 0.015], color='#CBD5E1', linewidth=1)
        ax.text(0.06, y - 0.01, "RESUMEN OPERACIONAL DE LA JORNADA", fontsize=11, fontweight='bold', color='#0F172A')
        y -= 0.035
        ax.text(0.08, y, f"• Vuelos operados: {len(assigned)}  |  Aeropuerto final: {assigned[-1].arrival_airport}", fontsize=10, color='#1E293B')
        y -= 0.025
        ax.text(0.08, y, f"• Total pasajeros: {total_pax} pax  |  Tiempo total en vuelo: {total_mins} min", fontsize=10, color='#1E293B')
        ax.text(0.06, 0.04, "Max Arauzo Peidró — Project Aerolinea Informatica 1", fontsize=8.5, color='#64748B')

        pdf.savefig(fig)
        plt.close(fig)

    return output_filename

def GetEndOfDayLocations(airline):
    locations = {}
    for aircraft in airline.fleet:
        assigned = [f for f in airline.operations if f.assigned_aircraft and f.assigned_aircraft.callsign == aircraft.callsign]
        if assigned:
            assigned.sort(key=lambda x: TimeToMinutes(x.arrival_time))
            locations[aircraft.callsign] = assigned[-1].arrival_airport
        else:
            locations[aircraft.callsign] = aircraft.initial_airport
    return locations

def _calculate_hourly_flights(flights_list):
    counts = [0] * 24
    for flight in flights_list:
        dep_mins = TimeToMinutes(flight.departure_time)
        arr_mins = TimeToMinutes(flight.arrival_time)
        if arr_mins < dep_mins:
            arr_mins += 24 * 60
        for hour in range(24):
            if dep_mins < (hour + 1) * 60 and arr_mins > hour * 60:
                counts[hour] += 1
    return counts

def PlotFlightsComparison(airline):
    saved = [(f, f.assigned_aircraft, f.departure_time, f.arrival_time, f.delay_minutes) for f in airline.operations]

    sched_counts = _calculate_hourly_flights(airline.operations)
    AssignFlightsAlgorithmA(airline)
    algo_a_counts = _calculate_hourly_flights([f for f in airline.operations if f.assigned_aircraft])
    AssignFlightsAlgorithmB(airline)
    algo_b_counts = _calculate_hourly_flights([f for f in airline.operations if f.assigned_aircraft])
    AssignFlightsAlgorithmC(airline)
    algo_c_counts = _calculate_hourly_flights([f for f in airline.operations if f.assigned_aircraft])

    for f, ac, dep, arr, dly in saved:
        f.assigned_aircraft = ac
        f.departure_time = dep
        f.arrival_time = arr
        f.delay_minutes = dly

    hours_labels = [f"{h:02d}:00" for h in range(24)]
    x = np.arange(24)
    width = 0.20

    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(14, 6.5), facecolor='#0F172A')
    ax.set_facecolor('#1E293B')

    ax.bar(x - 1.5 * width, sched_counts, width, label='Programados', color='#64748B')
    ax.bar(x - 0.5 * width, algo_a_counts, width, label='Algoritmo A (1 vuelo)', color='#10B981')
    ax.bar(x + 0.5 * width, algo_b_counts, width, label='Algoritmo B (2 vuelos)', color='#38BDF8')
    ax.bar(x + 1.5 * width, algo_c_counts, width, label='Algoritmo C (Con retrasos)', color='#F59E0B')

    ax.set_xlabel('Franja Horaria (24h)', fontsize=10, fontweight='bold', color='#CBD5E1')
    ax.set_ylabel("Vuelos Simultáneos", fontsize=10, fontweight='bold', color='#CBD5E1')
    ax.set_title('COMPARATIVA DE COBERTURA HORARIA (ALGORITMOS A, B Y C)', fontsize=13, fontweight='bold', pad=16)
    ax.set_xticks(x)
    ax.set_xticklabels(hours_labels, rotation=45, ha='right', fontsize=9)
    ax.grid(True, axis='y', linestyle='--', alpha=0.2)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(facecolor='#0F172A', edgecolor='#334155', fontsize=9.5)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.90, bottom=0.14)
    plt.show()

def PlotAircraftRoutes(airline, callsign):
    assigned = [f for f in airline.operations if f.assigned_aircraft and f.assigned_aircraft.callsign == callsign]
    if not assigned:
        return

    assigned.sort(key=lambda x: TimeToMinutes(x.departure_time))

    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(11, 6.5), facecolor='#0F172A')
    ax.set_facecolor('#1E293B')

    all_lons = [ap.longitude for ap in airline.airports.values()]
    all_lats = [ap.latitude for ap in airline.airports.values()]
    ax.scatter(all_lons, all_lats, color='#475569', s=28, alpha=0.7, zorder=1, label='Red de Aeropuertos')
    for ap in airline.airports.values():
        ax.text(ap.longitude, ap.latitude - 0.35, ap.code, color='#94A3B8', fontsize=7.5, ha='center', zorder=1)

    colors = ['#10B981', '#F59E0B', '#38BDF8']
    route_lons, route_lats = [], []

    for idx, f in enumerate(assigned):
        dep = airline.airports.get(f.departure_airport)
        arr = airline.airports.get(f.arrival_airport)
        if dep and arr:
            route_lons.extend([dep.longitude, arr.longitude])
            route_lats.extend([dep.latitude, arr.latitude])
            color = colors[idx % len(colors)]

            ax.plot([dep.longitude, arr.longitude], [dep.latitude, arr.latitude], color=color, linewidth=2.5, zorder=3,
                    label=f"Vuelo {idx+1}: {dep.code} → {arr.code} ({f.departure_time}-{f.arrival_time})")

            mid_lon = (dep.longitude + arr.longitude) / 2
            mid_lat = (dep.latitude + arr.latitude) / 2
            ax.annotate('', xy=(mid_lon + (arr.longitude - dep.longitude)*0.05, mid_lat + (arr.latitude - dep.latitude)*0.05),
                        xytext=(mid_lon, mid_lat), arrowprops=dict(arrowstyle="->", color=color, lw=2.5), zorder=4)

            ax.scatter([dep.longitude, arr.longitude], [dep.latitude, arr.latitude], color=color, s=110, edgecolors='white', linewidth=1.2, zorder=5)
            ax.annotate(f"{dep.code} ({f.departure_time})", xy=(dep.longitude, dep.latitude), xytext=(0, 10 if idx == 0 else -18),
                        textcoords="offset points", ha='center', fontsize=8.5, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0F172A', edgecolor=color, alpha=0.9), zorder=6)
            ax.annotate(f"{arr.code} ({f.arrival_time})", xy=(arr.longitude, arr.latitude), xytext=(0, 10 if idx == 1 else -18),
                        textcoords="offset points", ha='center', fontsize=8.5, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0F172A', edgecolor=color, alpha=0.9), zorder=6)

    if route_lons and route_lats:
        margin_x = max(2.5, (max(route_lons) - min(route_lons)) * 0.3)
        margin_y = max(2.0, (max(route_lats) - min(route_lats)) * 0.3)
        ax.set_xlim(min(route_lons) - margin_x, max(route_lons) + margin_x)
        ax.set_ylim(min(route_lats) - margin_y, max(route_lats) + margin_y)

    ax.set_title(f"MAPA DE RUTA OPERACIONAL — AERONAVE {callsign}", fontsize=13, fontweight='bold', color='#38BDF8', pad=14)
    ax.set_xlabel("Longitud (º)", fontsize=9.5, color='#CBD5E1')
    ax.set_ylabel("Latitud (º)", fontsize=9.5, color='#CBD5E1')
    ax.grid(True, linestyle=':', alpha=0.25, color='#64748B')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(facecolor='#0F172A', edgecolor='#334155', fontsize=9, loc='upper right')
    fig.subplots_adjust(left=0.08, right=0.96, top=0.90, bottom=0.11)
    plt.show()

if __name__ == "__main__":
    from aircraft import LoadAircrafts
    from flight import LoadFlights
    from airport import LoadAirports

    flota = LoadAircrafts("Aircrafts.txt", "AircraftInitialPositions_A.txt")
    vols = LoadFlights("Operations.txt")
    aps = LoadAirports("Airports.txt")
    al = Airline("TestAirline", flota, vols, aps)

    res = EvaluateAllAlgorithmsEconomics(al)
    for k, v in res.items():
        print(f"{k}: {v['assigned']} vuelos | Beneficio: {v['profit']:.2f} €")