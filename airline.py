import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
from flight import TimeToMinutes, MinutesToTime, FlightDuration, ResetAssignments

# APUNT PER AL CONTROL DEL DIA 11: La classe Airline agrupa la flota, els vols i els aeroports.
class Airline:
    def __init__(self, name, fleet, operations, airports=None):
        self.name = name
        self.fleet = fleet
        self.operations = operations
        self.airports = airports if airports is not None else {}

# Llegeixo costs.txt per obtenir el preu del bitllet, el salari per vol i el combustible per minut (requisit V3).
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

# ALGORISME A: Assigna com a màxim 1 vol per avió.
# Condicions: que l'avió no estigui usat, que càpiguen els passatgers i que estigui a l'aeroport de sortida.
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

# ALGORISME B: Permet fer fins a 2 vols per avió sense retardar res.
# Condició clau per al 2n vol: l'aeroport d'arribada del 1r vol ha de coincidir amb la sortida del 2n,
# i entre l'arribada i la següent sortida han de passar com a mínim 120 minuts (2 hores).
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

# ALGORISME C (Novetat V3): Millora l'algorisme B permetent retardar un 2n vol fins a 180 minuts.
# Si un avió arriba a un aeroport però falten menys de 120 minuts per al següent vol (0 <= turnaround < 120),
# calculo el retard necessari (120 - turnaround) i desplaço la sortida i l'arribada del 2n vol.
def AssignFlightsAlgorithmC(airline, max_delay_minutes=180):
    ResetAssignments(airline.operations)
    aircraft_flights = {a.callsign: [] for a in airline.fleet}

    for flight in airline.operations:
        # Primer intento assignar-lo com a 1r vol del dia sense retard
        for aircraft in airline.fleet:
            assigned = aircraft_flights[aircraft.callsign]
            if len(assigned) == 0:
                if aircraft.capacity >= flight.passengers and aircraft.initial_airport == flight.departure_airport:
                    flight.assigned_aircraft = aircraft
                    assigned.append(flight)
                    break

        if flight.assigned_aircraft is not None:
            continue

        # Si no s'ha pogut, busco si pot ser el 2n vol d'algun avió (amb escala normal o aplicant retard)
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

# CÀLCUL ECONÒMIC (V3): Recordar la fórmula per a l'examen!
# Ingressos = passatgers * TICKET
# Despeses = SALARY + (durada_vol * FUELPERMINUTE) + taxa_aeroport_sortida + taxa_aeroport_arribada
# (Si un avió fa A->B i B->C, automàticament suma A, B dues vegades i C!).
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

# Aquesta funció simula A, B i C per treure la comparativa de beneficis i després deixa l'estat exactament com estava.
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

# GENERADOR DE PDF (V3): Crea el full de ruta diari en anglès per a l'avió seleccionat fent servir PdfPages.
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
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        ax.add_patch(patches.Rectangle((0, 0), 0.018, 1, facecolor='#0284C7', edgecolor='none'))
        ax.add_patch(patches.Rectangle((0.018, 0.87), 0.982, 0.13, facecolor='#0F172A', edgecolor='none'))
        ax.text(0.055, 0.955, "DAILY AIRCRAFT FLIGHT WORKPLAN", fontsize=17, fontweight='bold', color='#FFFFFF')
        ax.text(0.055, 0.925, "Operations Control & Fleet Dispatch Schedule  |  Project Aerolinea Informatica 1",
                fontsize=9.5, color='#38BDF8', fontweight='bold')
        ax.text(0.055, 0.892, f"AIRCRAFT: {aircraft.callsign}    •    MODEL: {aircraft.type}    •    CAPACITY: {aircraft.capacity} SEATS    •    INITIAL BASE: {aircraft.initial_airport}",
                fontsize=9, color='#CBD5E1', fontweight='bold')

        ax.add_patch(patches.FancyBboxPatch((0.72, 0.90), 0.23, 0.068, boxstyle="round,pad=0.008",
                                            facecolor='#1E293B', edgecolor='#38BDF8', linewidth=1))
        ax.text(0.935, 0.948, "PREPARED BY", fontsize=7, fontweight='bold', color='#38BDF8', ha='right')
        ax.text(0.935, 0.922, "Max Arauzo Peidró", fontsize=10, fontweight='bold', color='#FFFFFF', ha='right')

        ax.text(0.055, 0.835, "1. ASSIGNED FLIGHT ITINERARY & TURNAROUND SCHEDULE", fontsize=11, fontweight='bold', color='#0F172A')
        ax.text(0.055, 0.812, f"This document details the official daily flight operations assigned to aircraft {aircraft.callsign}. "
                             "All ground turnaround intervals comply with the mandatory 120-minute minimum safety buffer.",
                fontsize=8.5, color='#475569')

        y = 0.775
        total_pax = 0
        total_mins = 0
        total_delay = 0

        for idx, f in enumerate(assigned, start=1):
            dur = FlightDuration(f)
            total_pax += f.passengers
            total_mins += dur
            total_delay += f.delay_minutes
            load_factor = (f.passengers / aircraft.capacity) * 100

            dep_ap = airline.airports.get(f.departure_airport)
            arr_ap = airline.airports.get(f.arrival_airport)
            dep_name = dep_ap.description if dep_ap and dep_ap.description else f.departure_airport
            arr_name = arr_ap.description if arr_ap and arr_ap.description else f.arrival_airport

            card_h = 0.145
            ax.add_patch(patches.FancyBboxPatch((0.055, y - card_h), 0.89, card_h, boxstyle="round,pad=0.006",
                                                facecolor='#F8FAFC', edgecolor='#CBD5E1', linewidth=1))
            accent_c = '#F59E0B' if f.delay_minutes > 0 else '#10B981'
            ax.add_patch(patches.Rectangle((0.055, y - card_h), 0.008, card_h, facecolor=accent_c, edgecolor='none'))

            status_lbl = f"DELAYED +{f.delay_minutes} MIN (Orig. Dep: {f.original_departure_time})" if f.delay_minutes > 0 else "ON SCHEDULE"
            ax.text(0.075, y - 0.025, f"LEG #{idx}  —  FLIGHT ID {f.id}", fontsize=11, fontweight='bold', color='#0F172A')
            ax.text(0.93, y - 0.025, status_lbl, fontsize=8.5, fontweight='bold', color=accent_c, ha='right')

            ax.text(0.075, y - 0.055, f"Departure:   {f.departure_airport} ({dep_name})", fontsize=9.5, fontweight='bold', color='#1E293B')
            ax.text(0.93, y - 0.055, f"ETD: {f.departure_time} UTC", fontsize=9.5, fontweight='bold', color='#0284C7', ha='right')

            ax.text(0.075, y - 0.082, f"Arrival:        {f.arrival_airport} ({arr_name})", fontsize=9.5, fontweight='bold', color='#1E293B')
            ax.text(0.93, y - 0.082, f"ETA: {f.arrival_time} UTC", fontsize=9.5, fontweight='bold', color='#0284C7', ha='right')

            ax.text(0.075, y - 0.115, f"Flight Duration: {dur} min   |   Booked Passengers: {f.passengers} / {aircraft.capacity} pax ({load_factor:.1f}% Load Factor)",
                    fontsize=8.5, color='#475569')

            if f.delay_minutes > 0:
                ax.text(0.075, y - 0.135, f"Dispatch Note: Departure rescheduled by +{f.delay_minutes} min to guarantee the 120-min ground turnaround after Leg #1.",
                        fontsize=8, style='italic', color='#B45309')

            y -= (card_h + 0.028)

            if idx < len(assigned):
                next_f = assigned[idx]
                arr_m = TimeToMinutes(f.arrival_time)
                dep_m = TimeToMinutes(next_f.departure_time)
                if dep_m < arr_m:
                    dep_m += 24 * 60
                turnaround = dep_m - arr_m

                ax.add_patch(patches.FancyBboxPatch((0.12, y - 0.036), 0.76, 0.036, boxstyle="round,pad=0.004",
                                                    facecolor='#EFF6FF', edgecolor='#93C5FD', linewidth=0.8))
                ax.text(0.50, y - 0.023, f"GROUND TURNAROUND AT {f.arrival_airport}: {turnaround} MINUTES (Refueling, Boarding & Safety Checks)",
                        fontsize=8, fontweight='bold', color='#1D4ED8', ha='center')
                y -= 0.058

        y -= 0.015
        ax.text(0.055, y, "2. DAILY OPERATIONAL SUMMARY", fontsize=11, fontweight='bold', color='#0F172A')
        y -= 0.015
        sum_h = 0.13
        ax.add_patch(patches.FancyBboxPatch((0.055, y - sum_h), 0.89, sum_h, boxstyle="round,pad=0.006",
                                            facecolor='#F1F5F9', edgecolor='#94A3B8', linewidth=1))

        ax.text(0.08, y - 0.030, f"• Total Operated Legs:  {len(assigned)} flight(s)", fontsize=9.5, fontweight='bold', color='#1E293B')
        ax.text(0.52, y - 0.030, f"• End-of-Day Overnight Base:  {assigned[-1].arrival_airport}", fontsize=9.5, fontweight='bold', color='#1E293B')

        ax.text(0.08, y - 0.062, f"• Total Airborne Time:  {total_mins} min ({total_mins/60:.2f} hrs)", fontsize=9.5, color='#334155')
        ax.text(0.52, y - 0.062, f"• Total Passengers Carried:  {total_pax} pax", fontsize=9.5, color='#334155')

        ax.text(0.08, y - 0.094, f"• Cumulative Schedule Delay:  {total_delay} min", fontsize=9.5, color='#334155')
        ax.text(0.52, y - 0.094, f"• Dispatch Status:  APPROVED FOR FLIGHT", fontsize=9.5, fontweight='bold', color='#059669')

        ax.plot([0.055, 0.945], [0.055, 0.055], color='#CBD5E1', linewidth=0.8)
        ax.text(0.055, 0.035, "Project Aerolinea Informatica 1 — Automated Flight Dispatch System", fontsize=8, color='#64748B')
        ax.text(0.945, 0.035, "Author: Max Arauzo Peidró", fontsize=8.5, fontweight='bold', color='#0F172A', ha='right')

        pdf.savefig(fig)
        plt.close(fig)

    return output_filename

# Calcula en quin aeroport acaba cada avió al final de la jornada (si no ha volat, es queda a la seva base).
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

# Compta quants avions hi ha volant simultàniament en cadascuna de les 24 hores del dia.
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

# Dibuixa el gràfic de barres comparant Programats vs Algorisme A, B i C per hores.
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

# Dibuixa sobre un pla de coordenades (Longitud, Latitud) la ruta i les fletxes de direcció de l'avió escollit.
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
        print(f"{k}: {v['assigned']} vols | Benefici: {v['profit']:.2f} €")