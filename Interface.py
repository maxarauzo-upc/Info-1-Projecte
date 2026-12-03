import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from aircraft import LoadAircrafts, SaveAircrafts, Aircraft
from flight import LoadFlights
from airport import LoadAirports
from airline import (Airline, LoadCosts, AssignFlightsAlgorithmA, AssignFlightsAlgorithmB,
                     AssignFlightsAlgorithmC, CalculateFinancialMetrics, EvaluateAllAlgorithmsEconomics,
                     GenerateAircraftWorkplanPDF, GetEndOfDayLocations, PlotFlightsComparison, PlotAircraftRoutes)


# APUNT PER AL CONTROL DEL DIA 11: Aquesta és la classe principal de la interfície gràfica amb Tkinter.
# Organitzo la finestra en 4 parts: capçalera, barra de botons, targetes KPI superiors i pestanyes (Notebook).
class AeroManagerExecutiveDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Project Aerolinea Informatica 1 — Max Arauzo Peidró")
        self.root.geometry("1220x800")
        self.root.minsize(1120, 720)

        self.C_BG = "#0F172A"
        self.C_SURFACE = "#1E293B"
        self.C_CARD = "#263349"
        self.C_BORDER = "#334155"
        self.C_ACCENT = "#38BDF8"
        self.C_SUCCESS = "#10B981"
        self.C_WARNING = "#F59E0B"
        self.C_DANGER = "#EF4444"
        self.C_TEXT = "#F8FAFC"
        self.C_MUTED = "#94A3B8"

        self.root.configure(bg=self.C_BG)
        self.airline = None
        self.airports = {}
        self.costs = LoadCosts("costs.txt")

        self._configure_styles()
        self._build_header()
        self._build_toolbar()
        self._build_kpi_bar()
        self._build_notebook()
        self._build_footer()

    # Aquí personalitzo l'estil de les pestanyes i les taules (Treeview) perquè tinguin un aspecte fosc professional.
    def _configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TNotebook", background=self.C_BG, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=self.C_SURFACE, foreground=self.C_MUTED,
                             padding=[18, 9], font=("Segoe UI", 10, "bold"), borderwidth=0)
        self.style.map("TNotebook.Tab",
                       background=[("selected", self.C_ACCENT)],
                       foreground=[("selected", "#0F172A")])

        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                             background="#0F172A", foreground=self.C_ACCENT, relief="flat", padding=[6, 6])
        self.style.configure("Treeview", font=("Segoe UI", 9), rowheight=29,
                             background=self.C_SURFACE, foreground=self.C_TEXT,
                             fieldbackground=self.C_SURFACE, borderwidth=0)
        self.style.map("Treeview",
                       background=[("selected", self.C_ACCENT)],
                       foreground=[("selected", "#0F172A")])

    def _build_header(self):
        header = tk.Frame(self.root, bg=self.C_SURFACE, height=78, highlightthickness=1, highlightbackground=self.C_BORDER)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        logo_loaded = False
        for ext in [".png", ".jpg", ".jpeg"]:
            logo_path = f"logo{ext}"
            if os.path.exists(logo_path):
                try:
                    img = Image.open(logo_path).resize((145, 48), Image.Resampling.LANCZOS)
                    self.logo_img = ImageTk.PhotoImage(img)
                    tk.Label(header, image=self.logo_img, bg=self.C_SURFACE).pack(side="left", padx=(24, 15), pady=12)
                    logo_loaded = True
                    break
                except Exception:
                    pass

        if not logo_loaded:
            tk.Label(header, text="EETAC • UPC", font=("Segoe UI", 16, "bold"),
                     fg=self.C_ACCENT, bg=self.C_SURFACE).pack(side="left", padx=(24, 15))

        title_box = tk.Frame(header, bg=self.C_SURFACE)
        title_box.pack(side="left", pady=14)
        tk.Label(title_box, text="PROJECT AEROLINEA INFORMATICA 1", font=("Segoe UI", 16, "bold"),
                 fg=self.C_TEXT, bg=self.C_SURFACE).pack(anchor="w")
        tk.Label(title_box, text="Sistema de Gestión de Flota, Planificación y Análisis Económico", font=("Segoe UI", 9),
                 fg=self.C_MUTED, bg=self.C_SURFACE).pack(anchor="w")

        author_box = tk.Frame(header, bg=self.C_CARD, padx=14, pady=8, highlightthickness=1, highlightbackground=self.C_BORDER)
        author_box.pack(side="right", padx=24)
        tk.Label(author_box, text="AUTOR DEL PROYECTO", font=("Segoe UI", 7, "bold"),
                 fg=self.C_ACCENT, bg=self.C_CARD).pack(anchor="e")
        tk.Label(author_box, text="Max Arauzo Peidró", font=("Segoe UI", 11, "bold"),
                 fg=self.C_TEXT, bg=self.C_CARD).pack(anchor="e")

    # Barra superior amb el desplegable d'escenaris (A o B) i els botons per executar cada algorisme.
    def _build_toolbar(self):
        bar = tk.Frame(self.root, bg=self.C_BG, pady=12)
        bar.pack(fill="x", padx=24)

        tk.Label(bar, text="ESCENARIO INICIAL:", font=("Segoe UI", 9, "bold"),
                 fg=self.C_MUTED, bg=self.C_BG).pack(side="left", padx=(0, 8))

        self.combo_pos_file = ttk.Combobox(bar, values=["AircraftInitialPositions_A.txt", "AircraftInitialPositions_B.txt"],
                                           state="readonly", width=27, font=("Segoe UI", 9))
        self.combo_pos_file.current(0)
        self.combo_pos_file.pack(side="left", padx=(0, 14))

        btn_cfg = {"font": ("Segoe UI", 9, "bold"), "relief": "flat", "padx": 12, "pady": 7, "cursor": "hand2"}

        tk.Button(bar, text="1. Cargar Datos", bg=self.C_ACCENT, fg="#0F172A",
                  command=self.load_data, **btn_cfg).pack(side="left", padx=4)

        tk.Button(bar, text="2. Algoritmo A (1 Vuelo)", bg=self.C_SUCCESS, fg="#0F172A",
                  command=self.run_algo_a, **btn_cfg).pack(side="left", padx=4)

        tk.Button(bar, text="3. Algoritmo B (2 Vuelos)", bg="#38BDF8", fg="#0F172A",
                  command=self.run_algo_b, **btn_cfg).pack(side="left", padx=4)

        tk.Button(bar, text="4. Algoritmo C (Retrasos)", bg=self.C_WARNING, fg="#0F172A",
                  command=self.run_algo_c, **btn_cfg).pack(side="left", padx=4)

        tk.Button(bar, text="💰 Calcular y Comparar Beneficios", bg="#10B981", fg="#0F172A",
                  command=self.open_and_calculate_economics, **btn_cfg).pack(side="right", padx=(4, 0))

        tk.Button(bar, text="📊 Gráfica Horaria", bg=self.C_CARD, fg=self.C_TEXT,
                  command=self.show_comparison, **btn_cfg).pack(side="right", padx=4)

    def _build_kpi_bar(self):
        kpi_frame = tk.Frame(self.root, bg=self.C_BG)
        kpi_frame.pack(fill="x", padx=24, pady=(0, 14))

        self.card_fleet = self._create_kpi_card(kpi_frame, "FLOTA OPERATIVA", "0 aviones", self.C_ACCENT)
        self.card_fleet.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.card_assigned = self._create_kpi_card(kpi_frame, "COBERTURA DE VUELOS", "0 / 0 (0%)", self.C_SUCCESS)
        self.card_assigned.pack(side="left", fill="x", expand=True, padx=6)

        self.card_delayed = self._create_kpi_card(kpi_frame, "VUELOS RETRASADOS", "0 vuelos", self.C_WARNING)
        self.card_delayed.pack(side="left", fill="x", expand=True, padx=6)

        self.card_profit = self._create_kpi_card(kpi_frame, "BENEFICIO NETO ESTIMADO", "0.00 €", "#10B981")
        self.card_profit.pack(side="left", fill="x", expand=True, padx=(6, 0))

    def _create_kpi_card(self, parent, title, value, accent_color):
        card = tk.Frame(parent, bg=self.C_CARD, highlightthickness=1, highlightbackground=self.C_BORDER)
        top_strip = tk.Frame(card, bg=accent_color, height=3)
        top_strip.pack(fill="x")
        tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), fg=self.C_MUTED, bg=self.C_CARD).pack(anchor="w", padx=14, pady=(10, 2))
        lbl_v = tk.Label(card, text=value, font=("Segoe UI", 14, "bold"), fg=self.C_TEXT, bg=self.C_CARD)
        lbl_v.pack(anchor="w", padx=14, pady=(0, 10))
        card.value_label = lbl_v
        return card

    # Aquí construeixo les 5 pestanyes principals de l'aplicació.
    def _build_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=24, pady=(0, 12))

        # Pestanya 1: Taula de vols amb filtre per estat
        f_fl = tk.Frame(self.notebook, bg=self.C_SURFACE)
        self.notebook.add(f_fl, text="  Operaciones y Asignaciones  ")

        filter_bar = tk.Frame(f_fl, bg=self.C_CARD, pady=8, padx=12)
        filter_bar.pack(fill="x")
        tk.Label(filter_bar, text="Filtrar listado:", bg=self.C_CARD, fg=self.C_TEXT, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        self.combo_filter = ttk.Combobox(filter_bar, values=["Todos los Vuelos", "Solo Asignados", "Solo NO Asignados", "Solo Retrasados"], state="readonly", width=22)
        self.combo_filter.current(0)
        self.combo_filter.pack(side="left")
        self.combo_filter.bind("<<ComboboxSelected>>", lambda e: self.update_tables())

        self.tree_fl = ttk.Treeview(f_fl, columns=("ID", "Origin", "Dest", "DepTime", "ArrTime", "Delay", "Pax", "Assigned"), show="headings")
        for col, w in [("ID", 80), ("Origin", 90), ("Dest", 90), ("DepTime", 100), ("ArrTime", 100), ("Delay", 100), ("Pax", 80), ("Assigned", 130)]:
            self.tree_fl.heading(col, text=col)
            self.tree_fl.column(col, anchor="center", width=w)
        sc_fl = ttk.Scrollbar(f_fl, orient="vertical", command=self.tree_fl.yview)
        self.tree_fl.configure(yscroll=sc_fl.set)
        self.tree_fl.pack(side="left", fill="both", expand=True)
        sc_fl.pack(side="right", fill="y")

        # Pestanya 2: Anàlisi econòmica (Ingressos, Salaris, Combustible, Taxes i Benefici Net de A, B i C)
        self.f_econ = tk.Frame(self.notebook, bg=self.C_SURFACE, padx=24, pady=20)
        self.notebook.add(self.f_econ, text="  Análisis Económico (A, B, C)  ")

        econ_header = tk.Frame(self.f_econ, bg=self.C_SURFACE)
        econ_header.pack(fill="x", pady=(0, 14))

        self.lbl_costs_info = tk.Label(econ_header, text="Carga los datos para ver los parámetros de costs.txt",
                                       font=("Segoe UI", 10, "bold"), fg=self.C_ACCENT, bg=self.C_SURFACE)
        self.lbl_costs_info.pack(side="left")

        tk.Button(econ_header, text="🔄 Recalcular Comparativa Económica", font=("Segoe UI", 9, "bold"),
                  bg=self.C_SUCCESS, fg="#0F172A", relief="flat", padx=14, pady=6, cursor="hand2",
                  command=self.update_economics_view).pack(side="right")

        self.econ_cards_frame = tk.Frame(self.f_econ, bg=self.C_SURFACE)
        self.econ_cards_frame.pack(fill="x", pady=(0, 16))
        self.algo_cards = {}
        for idx, (algo_name, color) in enumerate([("Algoritmo A", self.C_SUCCESS), ("Algoritmo B", self.C_ACCENT), ("Algoritmo C", self.C_WARNING)]):
            c = tk.Frame(self.econ_cards_frame, bg=self.C_CARD, padx=16, pady=12, highlightthickness=1, highlightbackground=self.C_BORDER)
            c.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0 if idx == 2 else 8))
            tk.Label(c, text=algo_name.upper(), font=("Segoe UI", 10, "bold"), fg=color, bg=self.C_CARD).pack(anchor="w")
            lbl_profit = tk.Label(c, text="Beneficio: 0.00 €", font=("Segoe UI", 14, "bold"), fg=self.C_TEXT, bg=self.C_CARD)
            lbl_profit.pack(anchor="w", pady=(4, 2))
            lbl_detail = tk.Label(c, text="Ingresos: 0 € | Gastos: 0 €", font=("Segoe UI", 9), fg=self.C_MUTED, bg=self.C_CARD)
            lbl_detail.pack(anchor="w")
            self.algo_cards[algo_name] = (lbl_profit, lbl_detail)

        self.tree_econ = ttk.Treeview(self.f_econ, columns=("Algoritmo", "Vuelos", "Ingresos", "Salarios", "Combustible", "Tasas", "GastosTot", "BeneficioNeto"), show="headings", height=5)
        headers_econ = {
            "Algoritmo": "Algoritmo", "Vuelos": "Vuelos Cubiertos", "Ingresos": "Ingresos (€)",
            "Salarios": "Salarios (€)", "Combustible": "Combustible (€)", "Tasas": "Tasas Aerop. (€)",
            "GastosTot": "Gastos Totales (€)", "BeneficioNeto": "BENEFICIO NETO (€)"
        }
        for col, title in headers_econ.items():
            self.tree_econ.heading(col, text=title)
            self.tree_econ.column(col, anchor="center", width=130)
        self.tree_econ.pack(fill="x", pady=6)

        # Pestanya 3: Flota d'avions
        f_ac = tk.Frame(self.notebook, bg=self.C_SURFACE)
        self.notebook.add(f_ac, text="  Flota de Aviones  ")
        self.tree_ac = ttk.Treeview(f_ac, columns=("Callsign", "Type", "Capacity", "Base"), show="headings")
        for c in ("Callsign", "Type", "Capacity", "Base"):
            self.tree_ac.heading(c, text=c)
            self.tree_ac.column(c, anchor="center")
        sc_ac = ttk.Scrollbar(f_ac, orient="vertical", command=self.tree_ac.yview)
        self.tree_ac.configure(yscroll=sc_ac.set)
        self.tree_ac.pack(side="left", fill="both", expand=True)
        sc_ac.pack(side="right", fill="y")

        # Pestanya 4: Aeroports i taxes
        f_ap = tk.Frame(self.notebook, bg=self.C_SURFACE)
        self.notebook.add(f_ap, text="  Aeropuertos y Tasas  ")
        self.tree_ap = ttk.Treeview(f_ap, columns=("Code", "Lon", "Lat", "Tax", "Description"), show="headings")
        for c in ("Code", "Lon", "Lat", "Tax", "Description"):
            self.tree_ap.heading(c, text=c)
            self.tree_ap.column(c, anchor="center")
        sc_ap = ttk.Scrollbar(f_ap, orient="vertical", command=self.tree_ap.yview)
        self.tree_ap.configure(yscroll=sc_ap.set)
        self.tree_ap.pack(side="left", fill="both", expand=True)
        sc_ap.pack(side="right", fill="y")

        # Pestanya 5: Generació de PDF per avió, mapa de rutes i fitxer de final de dia
        f_tools = tk.Frame(self.notebook, bg=self.C_SURFACE, padx=28, pady=24)
        self.notebook.add(f_tools, text="  Workplan PDF, Rutas y Fin de Día  ")

        tk.Label(f_tools, text="Plan de Trabajo Diario (PDF) y Mapa de Ruta por Aeronave", font=("Segoe UI", 12, "bold"), fg=self.C_ACCENT, bg=self.C_SURFACE).pack(anchor="w", pady=(0, 4))
        tk.Label(f_tools, text="Selecciona una aeronave con vuelos asignados para exportar su hoja de ruta diaria en PDF (en inglés) o ver su trayecto:", font=("Segoe UI", 9), fg=self.C_MUTED, bg=self.C_SURFACE).pack(anchor="w", pady=(0, 14))

        route_sub = tk.Frame(f_tools, bg=self.C_SURFACE)
        route_sub.pack(anchor="w", pady=(0, 22))
        tk.Label(route_sub, text="Aeronave:", bg=self.C_SURFACE, fg=self.C_TEXT, font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 10))
        self.combo_aircrafts = ttk.Combobox(route_sub, state="readonly", width=18, font=("Segoe UI", 9))
        self.combo_aircrafts.pack(side="left", padx=5)

        tk.Button(route_sub, text="📄 Exportar Plan de Trabajo (.PDF)", bg=self.C_WARNING, fg="#0F172A", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=14, pady=7, cursor="hand2", command=self.export_aircraft_pdf).pack(side="left", padx=12)

        tk.Button(route_sub, text="🗺️ Ver Mapa de Ruta", bg=self.C_ACCENT, fg="#0F172A", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=14, pady=7, cursor="hand2", command=self.show_route_map).pack(side="left", padx=4)

        tk.Frame(f_tools, height=1, bg=self.C_BORDER).pack(fill="x", pady=18)

        tk.Label(f_tools, text="Cierre de Operaciones (Fin de Día)", font=("Segoe UI", 12, "bold"), fg=self.C_TEXT, bg=self.C_SURFACE).pack(anchor="w", pady=(0, 4))
        tk.Label(f_tools, text="Calcula la ubicación final de cada avión tras completar sus vuelos y guarda 'aircrafts_end_of_day.txt':", font=("Segoe UI", 9), fg=self.C_MUTED, bg=self.C_SURFACE).pack(anchor="w", pady=(0, 14))

        tk.Button(f_tools, text="💾 Guardar Posiciones Finales (.TXT)", bg=self.C_CARD, fg=self.C_TEXT, font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=16, pady=8, cursor="hand2", command=self.save_end_day).pack(anchor="w")

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=self.C_SURFACE, height=28, highlightthickness=1, highlightbackground=self.C_BORDER)
        footer.pack(fill="x", side="bottom")
        tk.Label(footer, text="Project Aerolinea Informatica 1  |  Max Arauzo Peidró",
                 font=("Segoe UI", 8, "bold"), fg=self.C_MUTED, bg=self.C_SURFACE).pack(side="left", padx=24)

    # Carrega tots els txt (Aircrafts, Posicions, Operations, Airports i costs) i refresca les taules.
    def load_data(self):
        try:
            pos_file = self.combo_pos_file.get()
            ac = LoadAircrafts("Aircrafts.txt", pos_file)
            fl = LoadFlights("Operations.txt")
            ap = LoadAirports("Airports.txt")
            self.costs = LoadCosts("costs.txt")

            if not ac and not fl:
                messagebox.showwarning("Atención", "No se han encontrado los archivos de datos.")
                return

            self.airline = Airline("AeroManager", ac, fl, ap)
            self.airports = ap

            callsigns = [a.callsign for a in ac]
            self.combo_aircrafts['values'] = callsigns
            if callsigns:
                self.combo_aircrafts.current(0)

            self.lbl_costs_info.config(
                text=f"Parámetros (costs.txt):   Billete = {self.costs['TICKET']:.2f} €   |   Salario/vuelo = {self.costs['SALARY']:.2f} €   |   Combustible = {self.costs['FUELPERMINUTE']:.2f} €/min"
            )

            self.update_tables()
            self.update_economics_view()
            messagebox.showinfo("Datos Cargados", f"Escenario '{pos_file}' cargado correctamente:\n• {len(ac)} Aviones\n• {len(fl)} Vuelos\n• {len(ap)} Aeropuertos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {e}")

    # Buida i torna a omplir totes les taules de la interfície i les 4 targetes superiors cada vegada que canvia alguna dada.
    def update_tables(self):
        if not self.airline:
            return

        for r in self.tree_ac.get_children(): self.tree_ac.delete(r)
        for r in self.tree_fl.get_children(): self.tree_fl.delete(r)
        for r in self.tree_ap.get_children(): self.tree_ap.delete(r)

        for a in self.airline.fleet:
            self.tree_ac.insert("", "end", values=(a.callsign, a.type, a.capacity, a.initial_airport))

        filter_mode = self.combo_filter.get()
        assigned_count = 0
        delayed_count = 0
        for f in self.airline.operations:
            assigned = f.assigned_aircraft.callsign if f.assigned_aircraft else "NO ASIGNADO"
            delay_str = f"+{f.delay_minutes} min" if f.delay_minutes > 0 else "0 min"
            if f.assigned_aircraft:
                assigned_count += 1
            if f.delay_minutes > 0:
                delayed_count += 1

            if filter_mode == "Solo Asignados" and not f.assigned_aircraft:
                continue
            if filter_mode == "Solo NO Asignados" and f.assigned_aircraft:
                continue
            if filter_mode == "Solo Retrasados" and f.delay_minutes == 0:
                continue

            self.tree_fl.insert("", "end", values=(f.id, f.departure_airport, f.arrival_airport, f.departure_time, f.arrival_time, delay_str, f.passengers, assigned))

        for ap in self.airports.values():
            self.tree_ap.insert("", "end", values=(ap.code, ap.longitude, ap.latitude, f"{ap.tax:.2f} €", ap.description))

        total_ops = len(self.airline.operations)
        pct = (assigned_count / total_ops * 100) if total_ops > 0 else 0
        metrics = CalculateFinancialMetrics(self.airline, self.costs)

        self.card_fleet.value_label.config(text=f"{len(self.airline.fleet)} aviones")
        self.card_assigned.value_label.config(text=f"{assigned_count} / {total_ops} ({pct:.0f}%)")
        self.card_delayed.value_label.config(text=f"{delayed_count} vuelos")
        self.card_profit.value_label.config(text=f"{metrics['profit']:,.2f} €")

    def update_economics_view(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return

        for r in self.tree_econ.get_children():
            self.tree_econ.delete(r)

        results = EvaluateAllAlgorithmsEconomics(self.airline, self.costs)
        for algo_name, m in results.items():
            self.tree_econ.insert("", "end", values=(
                algo_name,
                f"{m['assigned']} / {len(self.airline.operations)}",
                f"{m['income']:,.2f} €",
                f"{m['salary']:,.2f} €",
                f"{m['fuel']:,.2f} €",
                f"{m['taxes']:,.2f} €",
                f"{m['expenses']:,.2f} €",
                f"{m['profit']:,.2f} €"
            ))
            if algo_name in self.algo_cards:
                lbl_p, lbl_d = self.algo_cards[algo_name]
                lbl_p.config(text=f"Beneficio: {m['profit']:,.2f} €")
                lbl_d.config(text=f"Vuelos: {m['assigned']}  |  Ingresos: {m['income']:,.0f} €  |  Gastos: {m['expenses']:,.0f} €")

    def open_and_calculate_economics(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        self.update_economics_view()
        self.notebook.select(self.f_econ)

    def run_algo_a(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        AssignFlightsAlgorithmA(self.airline)
        self.update_tables()
        metrics = CalculateFinancialMetrics(self.airline, self.costs)
        messagebox.showinfo("Algoritmo A", f"Asignación completada (1 vuelo/avión).\nVuelos asignados: {metrics['assigned']}\nBeneficio neto: {metrics['profit']:,.2f} €")

    def run_algo_b(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        AssignFlightsAlgorithmB(self.airline)
        self.update_tables()
        metrics = CalculateFinancialMetrics(self.airline, self.costs)
        messagebox.showinfo("Algoritmo B", f"Asignación completada (hasta 2 vuelos/avión).\nVuelos asignados: {metrics['assigned']}\nBeneficio neto: {metrics['profit']:,.2f} €")

    def run_algo_c(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        AssignFlightsAlgorithmC(self.airline)
        self.update_tables()
        metrics = CalculateFinancialMetrics(self.airline, self.costs)
        delayed = sum(1 for f in self.airline.operations if f.delay_minutes > 0)
        messagebox.showinfo("Algoritmo C", f"Asignación con retrasos completada.\nVuelos asignados: {metrics['assigned']} (Retrasados: {delayed})\nBeneficio neto: {metrics['profit']:,.2f} €")

    def show_comparison(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        PlotFlightsComparison(self.airline)

    def show_route_map(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        callsign = self.combo_aircrafts.get()
        if not callsign:
            messagebox.showwarning("Atención", "Selecciona un avión.")
            return
        PlotAircraftRoutes(self.airline, callsign)

    def export_aircraft_pdf(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        callsign = self.combo_aircrafts.get()
        if not callsign:
            messagebox.showwarning("Atención", "Selecciona un avión.")
            return
        pdf_file = GenerateAircraftWorkplanPDF(self.airline, callsign)
        if pdf_file:
            messagebox.showinfo("PDF Generado", f"Plan de trabajo exportado correctamente:\n'{pdf_file}'")
        else:
            messagebox.showwarning("Sin Vuelos", f"La aeronave {callsign} no tiene vuelos asignados hoy.")

    def save_end_day(self):
        if not self.airline:
            messagebox.showwarning("Atención", "Carga primero los datos.")
            return
        end_locs = GetEndOfDayLocations(self.airline)
        updated_fleet = [Aircraft(a.callsign, a.type, a.capacity, end_locs[a.callsign]) for a in self.airline.fleet]
        SaveAircrafts(updated_fleet, "aircrafts_end_of_day.txt")
        messagebox.showinfo("Archivo Generado", "Se ha creado 'aircrafts_end_of_day.txt'.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AeroManagerExecutiveDashboard(root)
    root.mainloop()