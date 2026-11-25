#ADRIANA,ERIK Y SARAHI SUBEN PROYECTO TRABAJADO EN EQUIPO DURANTE LA ESCUELA CON LOS CAMBIOS SOLICITADOS 

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkfont
from datetime import date, datetime
import mysql.connector
from mysql.connector import Error

try:
    import openpyxl
except ImportError:
    openpyxl = None


DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "sistema_escolar",
    "charset": "utf8mb4",
    "use_unicode": True,
}

USUARIOS_DOCENTES_BASE = {
    "profe.maria":  {"pass": "Maria1",  "grupo": "1°", "nombre_real": "Profra. Maria Lopez - 1° Grado"},
    "profe.juan":   {"pass": "Juan2",   "grupo": "2°", "nombre_real": "Profe. Juan Perez - 2° Grado"},
    "profe.ana":    {"pass": "Ana3",    "grupo": "3°", "nombre_real": "Profra. Ana Torres - 3° Grado"},
    "profe.carlos": {"pass": "Carlos4", "grupo": "4°", "nombre_real": "Profe. Carlos Ruiz - 4° Grado"},
    "profe.laura":  {"pass": "Laura5",  "grupo": "5°", "nombre_real": "Profra. Laura Gomez - 5° Grado"},
    "profe.luis":   {"pass": "Luis6",   "grupo": "6°", "nombre_real": "Profe. Luis Hernandez - 6° Grado"},
}
USUARIOS_DOCENTES = {k: v.copy() for k, v in USUARIOS_DOCENTES_BASE.items()}

USUARIO_DIRECTOR = "director"
CONTRASENA_DIRECTOR = "Director123"
GRUPOS_VALIDOS = ["1°", "2°", "3°", "4°", "5°", "6°"]
 # Sarahi
GUINDA = "#800000"
GUINDA_OSCURO = "#570000"
GUINDA_HOVER = "#991515"
ACENTO_SUAVE = "#F9EBEB"
BLANCO = "#FFFFFF"
FONDO = "#F1F3F6"
TEXTO = "#1F2937"
TEXTO_SEC = "#6B7280"
GRIS_BORDE = "#E2E8F0"
VERDE_EXCEL = "#1B5E3A"
VERDE_EXCEL_HOVER = "#14472B"

alumnos = []
registros = []
incidencias = []
cartas_compromiso = []


def normalizar_grupo(valor):
    if valor is None:
        return ""
    limpio = str(valor).strip().replace("º", "°")
    if limpio in ["1", "2", "3", "4", "5", "6"]:
        limpio = f"{limpio}°"
    return limpio if limpio in GRUPOS_VALIDOS else ""


def conectar_servidor():
    config = DB_CONFIG.copy()
    config.pop("database", None)
    return mysql.connector.connect(**config)


def conectar_bd():
    return mysql.connector.connect(**DB_CONFIG)


def inicializar_base_datos():
    con = conectar_servidor()
    try:
        cur = con.cursor()
        cur.execute(
            "CREATE DATABASE IF NOT EXISTS sistema_escolar "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        con.commit()
        cur.close()
    finally:
        con.close()

    con = conectar_bd()
    try:
        cur = con.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS docentes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            usuario VARCHAR(100) NOT NULL UNIQUE,
            contrasena VARCHAR(100) NOT NULL,
            grupo VARCHAR(10) NOT NULL,
            nombre_real VARCHAR(200) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("""CREATE TABLE IF NOT EXISTS alumnos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(200) NOT NULL,
            grupo VARCHAR(10) NOT NULL,
            UNIQUE KEY uq_alumno_grupo (nombre, grupo)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("""CREATE TABLE IF NOT EXISTS registros (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fecha VARCHAR(10) NOT NULL,
            nombre VARCHAR(200) NOT NULL,
            grupo VARCHAR(10) NOT NULL,
            estado VARCHAR(20) NOT NULL,
            docente VARCHAR(100),
            UNIQUE KEY uq_asistencia_dia (fecha, nombre, grupo)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("""CREATE TABLE IF NOT EXISTS incidencias (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fecha VARCHAR(10),
            nombre VARCHAR(200),
            grupo VARCHAR(10),
            descripcion TEXT,
            docente VARCHAR(100)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("""CREATE TABLE IF NOT EXISTS cartas_compromiso (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fecha VARCHAR(10),
            nombre VARCHAR(200),
            grupo VARCHAR(10),
            tutor VARCHAR(200),
            contenido TEXT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")

        for u, d in USUARIOS_DOCENTES_BASE.items():
            cur.execute(
                "INSERT IGNORE INTO docentes (usuario, contrasena, grupo, nombre_real) "
                "VALUES (%s, %s, %s, %s)",
                (u, d["pass"], d["grupo"], d["nombre_real"])
            )

        con.commit()
        cur.close()
    finally:
        con.close()


def cargar_base_datos():
    global alumnos, registros, incidencias, cartas_compromiso, USUARIOS_DOCENTES
    con = conectar_bd()
    try:
        cur = con.cursor(dictionary=True)

        cur.execute("SELECT usuario, contrasena, grupo, nombre_real FROM docentes ORDER BY grupo, usuario")
        filas_docentes = cur.fetchall()
        if filas_docentes:
            USUARIOS_DOCENTES = {
                f["usuario"]: {
                    "pass": f["contrasena"],
                    "grupo": f["grupo"],
                    "nombre_real": f["nombre_real"],
                }
                for f in filas_docentes
            }

        cur.execute("SELECT nombre, grupo FROM alumnos ORDER BY grupo, nombre")
        alumnos = cur.fetchall()
        cur.execute("SELECT fecha, nombre, grupo, estado, docente FROM registros")
        registros = cur.fetchall()
        cur.execute("SELECT fecha, nombre, grupo, descripcion, docente FROM incidencias")
        incidencias = cur.fetchall()
        cur.execute("SELECT fecha, nombre, grupo, tutor, contenido FROM cartas_compromiso")
        cartas_compromiso = cur.fetchall()
        cur.close()
    finally:
        con.close()


def guardar_base_datos():
    con = conectar_bd()
    try:
        cur = con.cursor()

        cur.execute("DELETE FROM docentes")
        if USUARIOS_DOCENTES:
            cur.executemany(
                "INSERT INTO docentes (usuario, contrasena, grupo, nombre_real) VALUES (%s, %s, %s, %s)",
                [
                    (u, d["pass"], d["grupo"], d["nombre_real"])
                    for u, d in USUARIOS_DOCENTES.items()
                ]
            )

        cur.execute("DELETE FROM alumnos")
        if alumnos:
            cur.executemany(
                "INSERT INTO alumnos(nombre, grupo) VALUES (%s, %s)",
                [(a["nombre"], a["grupo"]) for a in alumnos]
            )
        cur.execute("DELETE FROM registros")
        if registros:
            cur.executemany(
                "INSERT INTO registros(fecha,nombre,grupo,estado,docente) VALUES(%s,%s,%s,%s,%s)",
                [(r["fecha"], r["nombre"], r["grupo"], r["estado"], r.get("docente", "")) for r in registros]
            )
        cur.execute("DELETE FROM incidencias")
        if incidencias:
            cur.executemany(
                "INSERT INTO incidencias(fecha,nombre,grupo,descripcion,docente) VALUES(%s,%s,%s,%s,%s)",
                [(i["fecha"], i["nombre"], i["grupo"], i["descripcion"], i.get("docente", "")) for i in incidencias]
            )
        cur.execute("DELETE FROM cartas_compromiso")
        if cartas_compromiso:
            cur.executemany(
                "INSERT INTO cartas_compromiso(fecha,nombre,grupo,tutor,contenido) VALUES(%s,%s,%s,%s,%s)",
                [(c["fecha"], c["nombre"], c["grupo"], c["tutor"], c["contenido"]) for c in cartas_compromiso]
            )
        con.commit()
        cur.close()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def leer_filas_excel(titulo_dialogo):
    if openpyxl is None:
        messagebox.showerror(
            "Falta librería openpyxl",
            "Para leer archivos Excel (.xlsx) instala openpyxl ejecutando:\n\npip install openpyxl"
        )
        return None

    ruta = filedialog.askopenfilename(
        title=titulo_dialogo,
        filetypes=[("Archivos de Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
    )
    if not ruta:
        return None

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    filas = []
    for row in ws.iter_rows(values_only=True):
        if row is None or all(celda is None or str(celda).strip() == "" for celda in row):
            continue
        filas.append([str(celda).strip() if celda is not None else "" for celda in row])
    wb.close()
    return filas


def contar_faltas(nombre, grupo):
    return sum(1 for r in registros
               if r["nombre"] == nombre and r["grupo"] == grupo and r["estado"] == "Falta")


def nivel_alerta(faltas):
    if faltas == 1:
        return "Amarillo", "#FFF4C2", "#7A5B00"
    if 2 <= faltas <= 3:
        return "Naranja", "#FFE3C2", "#9A4700"
    if faltas > 3:
        return "Rojo", "#FFD6D6", "#991B1B"
    return "Sin alerta", BLANCO, TEXTO


try:
    inicializar_base_datos()
    cargar_base_datos()
except Error as e:
    aviso = tk.Tk()
    aviso.withdraw()
    messagebox.showerror(
        "Error de conexión con MySQL",
        "No fue posible conectar con MySQL.\n\n"
        "Verifica que MySQL Server esté iniciado y que los datos de DB_CONFIG "
        "(host, puerto, usuario y contraseña) sean correctos.\n\n"
        f"Detalle: {e}\n\n"
        "Instala el conector con: pip install mysql-connector-python"
    )
    aviso.destroy()
    raise SystemExit(1)

usuario_actual = ""
rol_actual = ""
grupo_actual = ""
nombre_real_actual = ""

root = tk.Tk()
root.title("Sistema de Asistencia Escolar - 6 Grupos | Base de datos y KPI")
root.configure(bg=FONDO)
panel_contenido = None
es_pantalla_completa = True


def safe_configure(widget, **kwargs):
    try:
        if widget is not None and widget.winfo_exists():
            widget.configure(**kwargs)
    except tk.TclError:
        pass


def obtener_escala():
    ancho = max(800, root.winfo_width() if root.winfo_width() > 1 else root.winfo_screenwidth())
    alto = max(600, root.winfo_height() if root.winfo_height() > 1 else root.winfo_screenheight())
    escala = min(ancho / 1366, alto / 768)
    return max(0.88, min(1.38, escala))


def tam_fuente(base):
    return max(9, int(round(base * obtener_escala())))


def aplicar_estilos_adaptativos():
    escala = obtener_escala()
    familias = set(tkfont.families())
    fuente_base = "Segoe UI" if "Segoe UI" in familias else "Arial"
    estilo.configure(
        "Treeview",
        background=BLANCO,
        foreground=TEXTO,
        rowheight=max(32, int(round(36 * escala))),
        fieldbackground=BLANCO,
        borderwidth=0,
        font=(fuente_base, tam_fuente(10))
    )
    estilo.map("Treeview", background=[("selected", ACENTO_SUAVE)], foreground=[("selected", GUINDA)])
    estilo.configure(
        "Treeview.Heading",
        background=GUINDA,
        foreground=BLANCO,
        relief="flat",
        font=(fuente_base, tam_fuente(10), "bold")
    )
    estilo.map("Treeview.Heading", background=[("active", GUINDA_HOVER)])
    estilo.configure(
        "TCombobox",
        padding=max(5, int(6 * escala)),
        font=(fuente_base, tam_fuente(11))
    )


def configurar_pantalla_completa(activar=True):
    global es_pantalla_completa
    es_pantalla_completa = activar
    root.attributes("-fullscreen", activar)
    if not activar:
        w = max(960, int(root.winfo_screenwidth() * 0.86))
        h = max(640, int(root.winfo_screenheight() * 0.86))
        x = max(0, (root.winfo_screenwidth() - w) // 2)
        y = max(0, (root.winfo_screenheight() - h) // 2)
        root.geometry(f"{w}x{h}+{x}+{y}")
    aplicar_estilos_adaptativos()


def alternar_pantalla_completa(event=None):
    configurar_pantalla_completa(not es_pantalla_completa)


def salir_pantalla_completa(event=None):
    if es_pantalla_completa:
        configurar_pantalla_completa(False)


estilo = ttk.Style()
estilo.theme_use("clam")
aplicar_estilos_adaptativos()


def fecha_hoy():
    return date.today().strftime("%d/%m/%Y")


def limpiar_ventana():
    for w in root.winfo_children():
        w.destroy()


def crear_tarjeta(parent, padx=22, pady=20):
    return tk.Frame(
        parent, bg=BLANCO, padx=padx, pady=pady,
        highlightbackground=GRIS_BORDE, highlightthickness=1
    )


def crear_entrada(parent, show=None, width=None):
    kw = {"font": ("Arial", tam_fuente(11)), "relief": "solid", "bd": 1, "bg": BLANCO, "fg": TEXTO, "insertbackground": GUINDA}
    if show:
        kw["show"] = show
    if width:
        kw["width"] = width
    return tk.Entry(parent, **kw)


def crear_boton(parent, texto, comando, color=GUINDA, hover=None):
    if hover is None:
        hover = VERDE_EXCEL_HOVER if color == VERDE_EXCEL else (GUINDA_HOVER if color == GUINDA else GUINDA_OSCURO)
    btn = tk.Button(
        parent, text=texto, command=comando, bg=color, fg=BLANCO,
        activebackground=hover, activeforeground=BLANCO, relief="flat",
        cursor="hand2", font=("Arial", tam_fuente(10), "bold"),
        padx=max(14, int(20 * obtener_escala())),
        pady=max(8, int(11 * obtener_escala())),
        bd=0
    )
    btn.bind("<Enter>", lambda e: safe_configure(btn, bg=hover))
    btn.bind("<Leave>", lambda e: safe_configure(btn, bg=color))
    return btn


def vincular_scroll_rueda(canvas, widget_objetivo):
    def _on_mousewheel(event):
        try:
            if not canvas.winfo_exists():
                return
            if event.delta:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                canvas.yview_scroll(-3, "units")
            elif event.num == 5:
                canvas.yview_scroll(3, "units")
        except tk.TclError:
            pass

    def _bind_to_mousewheel(e):
        root.bind_all("<MouseWheel>", _on_mousewheel)
        root.bind_all("<Button-4>", _on_mousewheel)
        root.bind_all("<Button-5>", _on_mousewheel)

    def _unbind_from_mousewheel(e):
        try:
            root.unbind_all("<MouseWheel>")
            root.unbind_all("<Button-4>")
            root.unbind_all("<Button-5>")
        except tk.TclError:
            pass

    widget_objetivo.bind("<Enter>", _bind_to_mousewheel)
    widget_objetivo.bind("<Leave>", _unbind_from_mousewheel)


def preparar_pagina(titulo, subtitulo=""):
    for w in panel_contenido.winfo_children():
        w.destroy()
    wrap_ancho = max(450, int(root.winfo_width() * 0.72))

    cab = tk.Frame(panel_contenido, bg=FONDO)
    cab.pack(fill="x", pady=(0, 16))

    lbl_titulo = tk.Label(
        cab, text=titulo, bg=FONDO, fg=GUINDA,
        font=("Arial", tam_fuente(22), "bold"), wraplength=wrap_ancho, justify="left"
    )
    lbl_titulo.pack(anchor="w")

    if subtitulo:
        lbl_sub = tk.Label(
            cab, text=subtitulo, bg=FONDO, fg=TEXTO_SEC,
            font=("Arial", tam_fuente(11)), wraplength=wrap_ancho, justify="left"
        )
        lbl_sub.pack(anchor="w", pady=(4, 0))
        panel_contenido.bind("<Configure>", lambda e: (
            safe_configure(lbl_titulo, wraplength=max(320, e.width - 40)),
            safe_configure(lbl_sub, wraplength=max(320, e.width - 40))
        ), add="+")
    else:
        panel_contenido.bind("<Configure>", lambda e: safe_configure(lbl_titulo, wraplength=max(320, e.width - 40)), add="+")


def crear_tabla(parent, columnas, encabezados, altura=10):
    contenedor = crear_tarjeta(parent, padx=12, pady=12)
    contenedor.pack(fill="both", expand=True, pady=(6, 16))
    tabla = ttk.Treeview(contenedor, columns=columnas, show="headings", height=altura)
    ancho_col = max(130, int(175 * obtener_escala()))
    for c, t in zip(columnas, encabezados):
        tabla.heading(c, text=t)
        tabla.column(c, width=ancho_col, minwidth=95, anchor="w", stretch=True)
    sy = ttk.Scrollbar(contenedor, orient="vertical", command=tabla.yview)
    sx = ttk.Scrollbar(contenedor, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
    tabla.grid(row=0, column=0, sticky="nsew")
    sy.grid(row=0, column=1, sticky="ns")
    sx.grid(row=1, column=0, sticky="ew")
    contenedor.grid_rowconfigure(0, weight=1)
    contenedor.grid_columnconfigure(0, weight=1)
    return tabla


def exportar_txt(nombre, contenido):
    ruta = filedialog.asksaveasfilename(title="Guardar archivo", defaultextension=".txt", initialfile=nombre, filetypes=[("Archivo de texto", "*.txt")])
    if not ruta:
        return
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)
        messagebox.showinfo("Guardado", "Archivo guardado correctamente.")
    except OSError as e:
        messagebox.showerror("Error", f"No se pudo guardar:\n{e}")


def alumnos_ordenados():
    return sorted(alumnos, key=lambda a: (a["grupo"].lower(), a["nombre"].lower()))


def alumnos_de_mi_grupo():
    if rol_actual == "director":
        return alumnos_ordenados()
    return [a for a in alumnos_ordenados() if a["grupo"] == grupo_actual]


def mostrar_login():
    limpiar_ventana()
    marco_fondo = tk.Frame(root, bg=FONDO)
    marco_fondo.pack(fill="both", expand=True, padx=24, pady=24)

    cont = crear_tarjeta(marco_fondo, padx=40, pady=38)
    cont.place(relx=0.5, rely=0.5, anchor="center")

    tk.Frame(cont, bg=GUINDA, height=5).pack(fill="x", pady=(0, 18))
    tk.Label(cont, text="SISTEMA DE\nASISTENCIA ESCOLAR", bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(20), "bold"), justify="center").pack(pady=(0, 6))
    tk.Label(cont, text="6 Docentes  •  1° a 6° Grado", bg=BLANCO, fg=TEXTO_SEC, font=("Arial", tam_fuente(11))).pack(pady=(0, 24))

    tk.Label(cont, text="Usuario", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).pack(anchor="w", pady=(0, 5))
    eu = crear_entrada(cont, width=32)
    eu.pack(ipady=8, pady=(0, 16), fill="x")

    tk.Label(cont, text="Contraseña", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).pack(anchor="w", pady=(0, 5))
    ec = crear_entrada(cont, show="•", width=32)
    ec.pack(ipady=8, pady=(0, 24), fill="x")

    def ingresar(event=None):
        global usuario_actual, rol_actual, grupo_actual, nombre_real_actual
        u = eu.get().strip()
        p = ec.get()
        if u in USUARIOS_DOCENTES and USUARIOS_DOCENTES[u]["pass"] == p:
            usuario_actual = u
            rol_actual = "docente"
            grupo_actual = USUARIOS_DOCENTES[u]["grupo"]
            nombre_real_actual = USUARIOS_DOCENTES[u]["nombre_real"]
            mostrar_sistema()
        elif u == USUARIO_DIRECTOR and p == CONTRASENA_DIRECTOR:
            usuario_actual = u
            rol_actual = "director"
            grupo_actual = "Todos"
            nombre_real_actual = "Director General"
            mostrar_sistema()
        else:
            messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.\nEj: profe.maria / Maria1")

    crear_boton(cont, "Iniciar sesión", ingresar).pack(fill="x", ipady=2)
    tk.Label(cont, text="Ej: profe.maria / Maria1  |  director / Director123", bg=BLANCO, fg="#9CA3AF", font=("Arial", tam_fuente(9))).pack(pady=(16, 0))
    tk.Label(cont, text="F11: Pantalla completa  •  Esc: Ventana", bg=BLANCO, fg="#9CA3AF", font=("Arial", tam_fuente(8))).pack(pady=(4, 0))
    eu.focus_set()
    ec.bind("<Return>", ingresar)


def mostrar_sistema():
    global panel_contenido
    limpiar_ventana()
    princ = tk.Frame(root, bg=FONDO)
    princ.pack(fill="both", expand=True)

    ancho_menu = max(225, min(310, int(root.winfo_width() * 0.20)))
    menu = tk.Frame(princ, bg=GUINDA, width=ancho_menu, padx=14, pady=18)
    menu.pack(side="left", fill="y")
    menu.pack_propagate(False)

    area = tk.Frame(princ, bg=FONDO)
    area.pack(side="right", fill="both", expand=True)

    enc = crear_tarjeta(area, padx=22, pady=14)
    enc.pack(fill="x", padx=20, pady=(16, 12))
    tk.Label(enc, text="Sistema de Asistencia Escolar", bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(16), "bold")).pack(anchor="w")
    lbl_info = tk.Label(
        enc, text=f"{nombre_real_actual}  •  Usuario: {usuario_actual}  •  Grupo: {grupo_actual}",
        bg=BLANCO, fg=TEXTO_SEC, font=("Arial", tam_fuente(10), "bold"),
        wraplength=max(400, root.winfo_width() - ancho_menu - 90), justify="left"
    )
    lbl_info.pack(anchor="w", pady=(4, 0))
    enc.bind("<Configure>", lambda e: safe_configure(lbl_info, wraplength=max(300, e.width - 50)))

    lienzo = tk.Canvas(area, bg=FONDO, highlightthickness=0)
    scroll = ttk.Scrollbar(area, orient="vertical", command=lienzo.yview)
    lienzo.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y", padx=(0, 6), pady=(0, 16))
    lienzo.pack(side="left", fill="both", expand=True, padx=(20, 4), pady=(0, 16))

    panel_contenido = tk.Frame(lienzo, bg=FONDO, padx=4, pady=6)
    vp = lienzo.create_window((0, 0), window=panel_contenido, anchor="nw")
    panel_contenido.bind("<Configure>", lambda e: safe_configure(lienzo, scrollregion=lienzo.bbox("all")))
    lienzo.bind("<Configure>", lambda e: lienzo.itemconfigure(vp, width=e.width))
    vincular_scroll_rueda(lienzo, area)

    tk.Label(menu, text="MENÚ", bg=GUINDA, fg=BLANCO, font=("Arial", tam_fuente(17), "bold")).pack(pady=(4, 6), anchor="w", padx=8)
    badge = tk.Label(menu, text=f"GRUPO {grupo_actual}", bg=GUINDA_OSCURO, fg="#FFD6D6", font=("Arial", tam_fuente(10), "bold"), padx=10, pady=4)
    badge.pack(anchor="w", padx=8, pady=(0, 8))
    tk.Label(
        menu, text=nombre_real_actual, bg=GUINDA, fg="#F9FAFB",
        font=("Arial", tam_fuente(9)), wraplength=max(160, ancho_menu - 42), justify="left"
    ).pack(anchor="w", padx=8, pady=(0, 16))

    if rol_actual == "docente":
        opciones = [("Inicio", mostrar_inicio), (f"Mi Grupo: {grupo_actual}", mostrar_asistencia), ("Incidencias", mostrar_incidencias)]
    else:
        opciones = [
            ("Inicio", mostrar_inicio),
            ("Usuarios y Contraseñas", mostrar_usuarios),
            ("Registrar alumnos", mostrar_registro_alumnos),
            ("Lista de alumnos", mostrar_lista_alumnos),
            ("Reporte general", mostrar_reporte_general),
            ("Indicadores KPI", mostrar_kpis),
            ("Reportes completos", mostrar_reportes_completos),
            ("Cartas compromiso", mostrar_cartas),
        ]

    for txt, fun in opciones:
        b = tk.Button(
            menu, text=f"  {txt}", command=fun, bg=GUINDA, fg=BLANCO,
            activebackground=GUINDA_HOVER, activeforeground=BLANCO, relief="flat",
            anchor="w", padx=10, pady=max(8, int(11 * obtener_escala())),
            font=("Arial", tam_fuente(10), "bold"), cursor="hand2", bd=0
        )
        b.pack(fill="x", pady=2)
        b.bind("<Enter>", lambda e, btn=b: safe_configure(btn, bg=GUINDA_HOVER))
        b.bind("<Leave>", lambda e, btn=b: safe_configure(btn, bg=GUINDA))

    tk.Frame(menu, bg="#A64D4D", height=1).pack(fill="x", pady=14, padx=8)

    crear_boton(menu, "Cerrar sesión", cerrar_sesion, "#450000", GUINDA_HOVER).pack(fill="x", pady=6, padx=4)
    mostrar_inicio()


def cerrar_sesion():
    global usuario_actual, rol_actual, grupo_actual, nombre_real_actual
    if messagebox.askyesno("Cerrar sesión", "¿Deseas cerrar sesión?"):
        usuario_actual = ""
        rol_actual = ""
        grupo_actual = ""
        nombre_real_actual = ""
        mostrar_login()


def mostrar_inicio():
    preparar_pagina(f"Inicio - {grupo_actual}", f"Bienvenido {nombre_real_actual}.")
    if rol_actual == "docente":
        card = crear_tarjeta(panel_contenido, padx=26, pady=24)
        card.pack(fill="x", pady=(0, 18))
        tk.Label(card, text=f"Grupo {grupo_actual}", bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(18), "bold")).pack(anchor="w")
        lbl_desc = tk.Label(
            card, text=f"Solo puedes ver y pasar lista a los alumnos del grupo {grupo_actual}.",
            bg=BLANCO, fg=TEXTO_SEC, font=("Arial", tam_fuente(11)), wraplength=600, justify="left"
        )
        lbl_desc.pack(anchor="w", pady=(6, 18))
        card.bind("<Configure>", lambda e: safe_configure(lbl_desc, wraplength=max(280, e.width - 50)))
        tk.Label(card, text=str(len(alumnos_de_mi_grupo())), bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(38), "bold")).pack(anchor="w")
        tk.Label(card, text="Alumnos en tu grupo", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(11))).pack(anchor="w")
        crear_boton(panel_contenido, f"Pasar lista {grupo_actual}", mostrar_asistencia).pack(anchor="w", pady=10)
    else:
        lbl_dir = tk.Label(
            panel_contenido, text="Eres Director. Puedes registrar alumnos, cargar datos desde Excel y consultar métricas de cada grado.",
            bg=FONDO, fg=TEXTO_SEC, font=("Arial", tam_fuente(11)), wraplength=700, justify="left"
        )
        lbl_dir.pack(anchor="w", pady=(0, 14))
        panel_contenido.bind("<Configure>", lambda e: safe_configure(lbl_dir, wraplength=max(320, e.width - 40)), add="+")
        grid = tk.Frame(panel_contenido, bg=FONDO)
        grid.pack(fill="x", pady=6)
        for i, g in enumerate(GRUPOS_VALIDOS):
            c = len([a for a in alumnos if a["grupo"] == g])
            col = crear_tarjeta(grid, padx=20, pady=18)
            col.grid(row=i//3, column=i%3, sticky="nsew", padx=8, pady=8)
            tk.Frame(col, bg=GUINDA, height=3).pack(fill="x", pady=(0, 10))
            tk.Label(col, text=f"Grupo {g}", bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(15), "bold")).pack(anchor="w")
            tk.Label(col, text=f"{c} alumnos registrados", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(11))).pack(anchor="w", pady=(6, 0))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)
        grid.grid_columnconfigure(2, weight=1)


def mostrar_usuarios():
    if rol_actual != "director":
        return
    preparar_pagina(
        "Usuarios y Contraseñas",
        "Cada docente entra y ve únicamente su grupo asignado. "
        "Excel docentes: columnas [usuario, contraseña, grupo, nombre_real]."
    )
    tabla = crear_tabla(panel_contenido, ("usuario", "contrasena", "grupo", "nombre"), ("Usuario", "Contraseña", "Grupo Asignado", "Nombre Real"), altura=8)

    def refrescar_tabla_docentes():
        tabla.delete(*tabla.get_children())
        for u, d in USUARIOS_DOCENTES.items():
            tabla.insert("", "end", values=(u, d["pass"], d["grupo"], d["nombre_real"]))

    refrescar_tabla_docentes()

    tabla2 = crear_tabla(panel_contenido, ("usuario", "contrasena", "rol"), ("Usuario Director", "Contraseña", "Rol"), altura=2)
    tabla2.insert("", "end", values=(USUARIO_DIRECTOR, CONTRASENA_DIRECTOR, "Director - Ve todo"))

    def carga_masiva_docentes():
        filas = leer_filas_excel("Seleccionar Excel de docentes")
        if filas is None:
            return
        if not filas:
            messagebox.showwarning("Archivo vacío", "El archivo Excel no contiene datos.")
            return

        primera = [c.lower() for c in filas[0]]
        inicio = 1 if primera and primera[0] in ("usuario", "user", "login") else 0

        agregados = 0
        actualizados = 0
        omitidos = 0

        for fila in filas[inicio:]:
            if len(fila) < 3:
                omitidos += 1
                continue
            usuario_doc = fila[0].strip()
            contrasena_doc = fila[1].strip()
            grupo_doc = normalizar_grupo(fila[2])
            nombre_doc = fila[3].strip() if len(fila) >= 4 and fila[3].strip() else f"Docente ({grupo_doc}) - {usuario_doc}"

            if not usuario_doc or not contrasena_doc or not grupo_doc:
                omitidos += 1
                continue

            if usuario_doc in USUARIOS_DOCENTES:
                actualizados += 1
            else:
                agregados += 1

            USUARIOS_DOCENTES[usuario_doc] = {
                "pass": contrasena_doc,
                "grupo": grupo_doc,
                "nombre_real": nombre_doc,
            }

        if agregados == 0 and actualizados == 0:
            messagebox.showwarning(
                "Sin registros válidos",
                "No se encontraron filas válidas.\n"
                "Verifica que las columnas sean: usuario | contraseña | grupo (1° a 6°) | nombre_real."
            )
            return

        guardar_base_datos()
        refrescar_tabla_docentes()
        messagebox.showinfo(
            "Carga masiva de docentes completada",
            f"Docentes nuevos: {agregados}\n"
            f"Docentes actualizados: {actualizados}\n"
            f"Filas omitidas: {omitidos}"
        )

    def exportar_usuarios():
        lineas = ["USUARIOS DEL SISTEMA DE ASISTENCIA\n"]
        for u, d in USUARIOS_DOCENTES.items():
            lineas.append(f"Usuario: {u} | Pass: {d['pass']} | Grupo: {d['grupo']} | Nombre: {d['nombre_real']}")
        lineas.append(f"\nDirector: {USUARIO_DIRECTOR} | Pass: {CONTRASENA_DIRECTOR}")
        exportar_txt("usuarios_y_contrasenas.txt", "\n".join(lineas))

    barra_acciones = tk.Frame(panel_contenido, bg=FONDO)
    barra_acciones.pack(fill="x", pady=10)
    crear_boton(barra_acciones, "Carga masiva docentes (Excel)", carga_masiva_docentes, VERDE_EXCEL).pack(side="left", padx=(0, 12))
    crear_boton(barra_acciones, "Exportar usuarios a TXT", exportar_usuarios).pack(side="left")


def mostrar_registro_alumnos():
    if rol_actual != "director":
        messagebox.showwarning("Permisos", "Solo el director puede registrar alumnos.")
        return
    preparar_pagina(
        "Registrar alumnos",
        "Asigna cada alumno a un grupo de 1° a 6°. "
        "Excel alumnos: columnas [nombre_completo, grupo]."
    )
    form = crear_tarjeta(panel_contenido, padx=24, pady=22)
    form.pack(fill="x", pady=(0, 18))

    tk.Label(form, text="Nombre completo del alumno", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
    en = crear_entrada(form)
    en.grid(row=1, column=0, columnspan=2, sticky="ew", ipady=8, pady=(0, 16))

    tk.Label(form, text="Grupo asignado", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 6))
    eg = ttk.Combobox(form, values=GRUPOS_VALIDOS, state="readonly", font=("Arial", tam_fuente(11)))
    eg.grid(row=3, column=0, columnspan=2, sticky="ew", ipady=4, pady=(0, 20))
    eg.set("1°")

    form.grid_columnconfigure(0, weight=1)
    form.grid_columnconfigure(1, weight=1)

    tabla = crear_tabla(panel_contenido, ("nombre", "grupo"), ("Nombre del Alumno", "Grupo Asignado"), altura=10)

    def act():
        tabla.delete(*tabla.get_children())
        for a in alumnos_ordenados():
            tabla.insert("", "end", values=(a["nombre"], a["grupo"]))

    def guardar():
        n = en.get().strip()
        g = eg.get().strip()
        if not n or not g:
            messagebox.showwarning("Campos incompletos", "Escribe el nombre completo y el grupo.")
            return
        existe = any(a["nombre"].casefold() == n.casefold() and a["grupo"] == g for a in alumnos)
        if existe:
            messagebox.showwarning("Alumno existente", "Ese alumno ya está registrado en ese grupo.")
            return
        alumnos.append({"nombre": n, "grupo": g})
        guardar_base_datos()
        en.delete(0, "end")
        act()
        messagebox.showinfo("Registro exitoso", f"{n} asignado a {g} correctamente.")

    def carga_masiva_alumnos():
        filas = leer_filas_excel("Seleccionar Excel de alumnos")
        if filas is None:
            return
        if not filas:
            messagebox.showwarning("Archivo vacío", "El archivo Excel no contiene datos.")
            return

        primera = [c.lower() for c in filas[0]]
        inicio = 1 if primera and primera[0] in ("nombre", "nombre completo", "alumno", "estudiante") else 0

        agregados = 0
        duplicados = 0
        omitidos = 0

        for fila in filas[inicio:]:
            if len(fila) < 2:
                omitidos += 1
                continue
            nombre_al = fila[0].strip()
            grupo_al = normalizar_grupo(fila[1])

            if not nombre_al or not grupo_al:
                omitidos += 1
                continue

            existe = any(
                a["nombre"].casefold() == nombre_al.casefold() and a["grupo"] == grupo_al
                for a in alumnos
            )
            if existe:
                duplicados += 1
                continue

            alumnos.append({"nombre": nombre_al, "grupo": grupo_al})
            agregados += 1

        if agregados > 0:
            guardar_base_datos()
            act()

        messagebox.showinfo(
            "Carga masiva de alumnos completada",
            f"Alumnos agregados: {agregados}\n"
            f"Duplicados omitidos: {duplicados}\n"
            f"Filas inválidas/omitidas: {omitidos}"
        )

    crear_boton(form, "Guardar alumno", guardar).grid(row=4, column=0, sticky="ew", padx=(0, 8))
    crear_boton(form, "Carga masiva alumnos (Excel)", carga_masiva_alumnos, VERDE_EXCEL).grid(row=4, column=1, sticky="ew", padx=(8, 0))
    act()


def mostrar_asistencia():
    if rol_actual != "docente":
        messagebox.showwarning("Permisos", "Solo docentes pueden pasar lista.")
        return
    preparar_pagina(f"Registrar asistencia - Grupo {grupo_actual}", f"Marca Presente, Falta o Retardo para alumnos de {grupo_actual}.")
    controles = crear_tarjeta(panel_contenido, padx=18, pady=14)
    controles.pack(fill="x", pady=(0, 14))

    tk.Label(controles, text="Fecha (DD/MM/AAAA):", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).pack(side="left", padx=(0, 8))
    entrada_fecha = crear_entrada(controles, width=14)
    entrada_fecha.insert(0, fecha_hoy())
    entrada_fecha.pack(side="left", padx=(0, 22), ipady=5)

    tk.Label(controles, text="Buscar alumno:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).pack(side="left", padx=(0, 8))
    busqueda = crear_entrada(controles, width=24)
    busqueda.pack(side="left", ipady=5)

    marco_tabla = crear_tarjeta(panel_contenido, padx=12, pady=12)
    marco_tabla.pack(fill="both", expand=True, pady=(0, 14))
    lienzo = tk.Canvas(marco_tabla, bg=BLANCO, highlightthickness=0, height=max(320, int(root.winfo_height() * 0.45)))
    barra = ttk.Scrollbar(marco_tabla, orient="vertical", command=lienzo.yview)
    lienzo.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)
    interior = tk.Frame(lienzo, bg=BLANCO)
    vi = lienzo.create_window((0, 0), window=interior, anchor="nw")
    interior.bind("<Configure>", lambda e: safe_configure(lienzo, scrollregion=lienzo.bbox("all")))
    lienzo.bind("<Configure>", lambda e: lienzo.itemconfigure(vi, width=e.width))
    vincular_scroll_rueda(lienzo, marco_tabla)

    encabezado = tk.Frame(interior, bg=GUINDA)
    encabezado.pack(fill="x", pady=(0, 4))
    for col, peso in enumerate([5, 1, 1, 1]):
        encabezado.grid_columnconfigure(col, weight=peso, minsize=70 if col else 200)
    for col, txt in enumerate(["Nombre completo", "Presente", "Falta", "Retardo"]):
        tk.Label(encabezado, text=txt, bg=GUINDA, fg=BLANCO, font=("Arial", tam_fuente(10), "bold"), padx=8, pady=12).grid(row=0, column=col, sticky="nsew")

    variables = {}
    etiquetas_nombre = []

    def construir_filas():
        for w in interior.winfo_children():
            if w is not encabezado:
                w.destroy()
        variables.clear()
        etiquetas_nombre.clear()
        texto_busqueda = busqueda.get().strip().casefold()
        lista = [a for a in alumnos_de_mi_grupo() if texto_busqueda in a["nombre"].casefold()]
        if not lista:
            tk.Label(interior, text=f"No hay alumnos en {grupo_actual}.", bg=BLANCO, fg=TEXTO_SEC, pady=24, font=("Arial", tam_fuente(11))).pack(fill="x")
            return
        wrap_nom = max(220, int(lienzo.winfo_width() * 0.45))
        for idx, a in enumerate(lista):
            clave = (a["nombre"], a["grupo"])
            cf = BLANCO if idx % 2 == 0 else "#F8FAFC"
            fila = tk.Frame(interior, bg=cf)
            fila.pack(fill="x", pady=2)
            for c, p in enumerate([5, 1, 1, 1]):
                fila.grid_columnconfigure(c, weight=p, minsize=70 if c else 200)
            faltas = contar_faltas(a["nombre"], a["grupo"])
            _, color_alerta, color_texto = nivel_alerta(faltas)
            texto_nombre = f'{a["nombre"]}  •  Faltas: {faltas}'
            lbl = tk.Label(
                fila, text=texto_nombre, bg=color_alerta if faltas else cf,
                fg=color_texto if faltas else TEXTO, anchor="w", wraplength=wrap_nom,
                padx=10, pady=10, font=("Arial", tam_fuente(10), "bold" if faltas else "normal")
            )
            lbl.grid(row=0, column=0, sticky="nsew")
            etiquetas_nombre.append(lbl)
            var = tk.StringVar(value="Sin marcar")
            variables[clave] = var
            for c, est in enumerate(["Presente", "Falta", "Retardo"], start=1):
                tk.Radiobutton(fila, variable=var, value=est, bg=cf, activebackground=cf, selectcolor=ACENTO_SUAVE, cursor="hand2").grid(row=0, column=c, sticky="nsew")

    def al_redimensionar_lienzo(e):
        try:
            if not lienzo.winfo_exists():
                return
            lienzo.itemconfigure(vi, width=e.width)
            nuevo_wrap = max(200, int(e.width * 0.45))
            for lbl in list(etiquetas_nombre):
                safe_configure(lbl, wraplength=nuevo_wrap)
        except tk.TclError:
            pass

    lienzo.bind("<Configure>", al_redimensionar_lienzo, add="+")

    def cargar_existentes():
        try:
            fecha = datetime.strptime(entrada_fecha.get().strip(), "%d/%m/%Y").strftime("%d/%m/%Y")
        except ValueError:
            return
        for clave, var in variables.items():
            enc = next((r for r in reversed(registros) if r["fecha"] == fecha and r["nombre"] == clave[0] and r["grupo"] == clave[1]), None)
            var.set(enc["estado"] if enc else "Sin marcar")

    def guardar_asistencia():
        try:
            fecha = datetime.strptime(entrada_fecha.get().strip(), "%d/%m/%Y").strftime("%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Fecha invalida", "Usa el formato DD/MM/AAAA.")
            return
        if not variables:
            messagebox.showwarning("Sin alumnos", "No hay alumnos en tu grupo.")
            return
        sin = sum(v.get() == "Sin marcar" for v in variables.values())
        if sin and not messagebox.askyesno("Incompleto", f"Hay {sin} sin marcar. ¿Continuar?"):
            return
        guard = 0
        for clave, var in variables.items():
            est = var.get()
            if est == "Sin marcar":
                continue
            registros[:] = [r for r in registros if not (r["fecha"] == fecha and r["nombre"] == clave[0] and r["grupo"] == clave[1])]
            registros.append({"fecha": fecha, "nombre": clave[0], "grupo": clave[1], "estado": est, "docente": usuario_actual})
            guard += 1
        if guard > 0:
            guardar_base_datos()
        if guard == 0:
            messagebox.showwarning("Sin marcar", "Marca al menos uno.")
            return
        messagebox.showinfo("Guardado", f"Asistencia de {guard} alumnos de {grupo_actual} guardada.")

    busqueda.bind("<KeyRelease>", lambda e: (construir_filas(), cargar_existentes()))
    entrada_fecha.bind("<FocusOut>", lambda e: cargar_existentes())
    acciones = tk.Frame(panel_contenido, bg=FONDO)
    acciones.pack(fill="x", pady=(0, 12))
    crear_boton(acciones, "Todos presentes", lambda: [v.set("Presente") for v in variables.values()], VERDE_EXCEL).pack(side="left", padx=(0, 10))
    crear_boton(acciones, "Limpiar selección", lambda: [v.set("Sin marcar") for v in variables.values()], "#64748B", "#475569").pack(side="left")
    crear_boton(panel_contenido, f"Guardar asistencia {grupo_actual}", guardar_asistencia).pack(fill="x", pady=(0, 10))
    construir_filas()
    cargar_existentes()


def mostrar_incidencias():
    if rol_actual != "docente":
        messagebox.showwarning("Permisos", "Solo docentes.")
        return
    preparar_pagina(f"Registrar incidencias - Grupo {grupo_actual}", f"Solo incidencias de tu grupo {grupo_actual}.")
    if not alumnos_de_mi_grupo():
        tk.Label(panel_contenido, text=f"No hay alumnos en {grupo_actual}. Pide al director que registre.", bg=FONDO, fg=TEXTO_SEC, font=("Arial", tam_fuente(11))).pack(anchor="w")
        return
    form = crear_tarjeta(panel_contenido, padx=24, pady=22)
    form.pack(fill="x", pady=(0, 18))

    tk.Label(form, text="Alumno:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=0, column=0, sticky="w", pady=6)
    ops = [f'{a["nombre"]} | {a["grupo"]}' for a in alumnos_de_mi_grupo()]
    sel = ttk.Combobox(form, values=ops, state="readonly", font=("Arial", tam_fuente(11)))
    sel.grid(row=0, column=1, sticky="ew", padx=8, pady=6)
    sel.current(0)

    tk.Label(form, text="Descripción:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=1, column=0, sticky="nw", pady=6)
    desc = tk.Text(form, height=4, wrap="word", relief="solid", bd=1, bg=BLANCO, fg=TEXTO, insertbackground=GUINDA, font=("Arial", tam_fuente(11)))
    desc.grid(row=1, column=1, sticky="ew", padx=8, pady=6)
    form.grid_columnconfigure(1, weight=1)

    tabla = crear_tabla(panel_contenido, ("fecha", "nombre", "grupo", "descripcion"), ("Fecha", "Alumno", "Grupo", "Descripción"), altura=8)

    def act():
        tabla.delete(*tabla.get_children())
        for inc in reversed([i for i in incidencias if i["grupo"] == grupo_actual]):
            tabla.insert("", "end", values=(inc["fecha"], inc["nombre"], inc["grupo"], inc["descripcion"]))

    def guardar():
        txt = desc.get("1.0", "end").strip()
        if not sel.get() or not txt:
            messagebox.showwarning("Incompleto", "Selecciona alumno y escribe incidencia.")
            return
        n, g = sel.get().split(" | ", 1)
        incidencias.append({"fecha": fecha_hoy(), "nombre": n, "grupo": g, "descripcion": txt, "docente": usuario_actual})
        guardar_base_datos()
        desc.delete("1.0", "end")
        act()
        messagebox.showinfo("Guardado", "Incidencia registrada.")

    crear_boton(form, "Guardar incidencia", guardar).grid(row=2, column=0, columnspan=2, sticky="ew", pady=12)
    act()


def mostrar_reporte_general():
    if rol_actual != "director":
        return
    preparar_pagina("Reporte general - Director", "Resumen por grupos y registros del sistema.")
    conteos = [("Total alumnos", len(alumnos)), ("Registros de asistencia", len(registros)), ("Incidencias", len(incidencias)), ("Cartas compromiso", len(cartas_compromiso))]
    for g in GRUPOS_VALIDOS:
        conteos.append((f"Alumnos {g}", len([a for a in alumnos if a["grupo"] == g])))
    for et, cant in conteos:
        f = crear_tarjeta(panel_contenido, padx=20, pady=14)
        f.pack(fill="x", pady=5)
        tk.Label(f, text=et, bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(11))).pack(side="left")
        tk.Label(f, text=str(cant), bg=BLANCO, fg=GUINDA, font=("Arial", tam_fuente(14), "bold")).pack(side="right")


def mostrar_lista_alumnos():
    if rol_actual != "director":
        return
    preparar_pagina("Lista de alumnos", "Consulta de todos los grupos con nivel de alerta por faltas.")
    tabla = crear_tabla(
        panel_contenido, ("nombre", "grupo", "faltas", "alerta"),
        ("Nombre completo", "Grupo", "Total de faltas", "Nivel de alerta"), altura=15
    )
    tabla.tag_configure("amarillo", background="#FFF4C2", foreground="#7A5B00")
    tabla.tag_configure("naranja", background="#FFE3C2", foreground="#9A4700")
    tabla.tag_configure("rojo", background="#FFD6D6", foreground="#991B1B")
    tabla.tag_configure("normal", background=BLANCO, foreground=TEXTO)
    for a in alumnos_ordenados():
        faltas = contar_faltas(a["nombre"], a["grupo"])
        nivel, _, _ = nivel_alerta(faltas)
        tag = {"Amarillo": "amarillo", "Naranja": "naranja", "Rojo": "rojo"}.get(nivel, "normal")
        tabla.insert("", "end", values=(a["nombre"], a["grupo"], faltas, nivel), tags=(tag,))


def mostrar_kpis():
    if rol_actual != "director":
        return
    preparar_pagina("Indicadores KPI de asistencia", "Resumen general y alertas por número acumulado de faltas.")
    total_alumnos = len(alumnos)
    total_presentes = sum(r["estado"] == "Presente" for r in registros)
    total_faltas = sum(r["estado"] == "Falta" for r in registros)
    total_retardos = sum(r["estado"] == "Retardo" for r in registros)
    alumnos_amarillos = alumnos_naranjas = alumnos_rojos = 0
    for a in alumnos:
        n = contar_faltas(a["nombre"], a["grupo"])
        if n == 1:
            alumnos_amarillos += 1
        elif 2 <= n <= 3:
            alumnos_naranjas += 1
        elif n > 3:
            alumnos_rojos += 1

    tarjetas = [
        ("Alumnos registrados", total_alumnos, GUINDA),
        ("Asistencias registradas", total_presentes, "#1E7E48"),
        ("Faltas acumuladas", total_faltas, "#B91C1C"),
        ("Retardos", total_retardos, "#B45309"),
        ("Alertas amarillas", alumnos_amarillos, "#8A6D00"),
        ("Alertas naranjas", alumnos_naranjas, "#C2410C"),
        ("Alertas rojas", alumnos_rojos, "#991B1B"),
    ]
    marco = tk.Frame(panel_contenido, bg=FONDO)
    marco.pack(fill="x", pady=4)
    for i, (titulo, valor, color) in enumerate(tarjetas):
        tarjeta = crear_tarjeta(marco, padx=18, pady=16)
        tarjeta.grid(row=i//2, column=i%2, sticky="nsew", padx=6, pady=6)
        tk.Label(tarjeta, text=titulo, bg=BLANCO, fg=TEXTO_SEC, font=("Arial", tam_fuente(10), "bold"), wraplength=320).pack(anchor="w")
        tk.Label(tarjeta, text=str(valor), bg=BLANCO, fg=color, font=("Arial", tam_fuente(26), "bold")).pack(anchor="w", pady=(6, 0))
    marco.grid_columnconfigure(0, weight=1)
    marco.grid_columnconfigure(1, weight=1)

    tk.Label(panel_contenido, text="Porcentaje de asistencia por grupo", bg=FONDO, fg=GUINDA, font=("Arial", tam_fuente(14), "bold")).pack(anchor="w", pady=(18, 6))
    tabla = crear_tabla(
        panel_contenido, ("grupo", "alumnos", "presentes", "faltas", "retardos", "porcentaje"),
        ("Grupo", "Alumnos", "Presentes", "Faltas", "Retardos", "Asistencia %"), altura=7
    )
    for grupo in GRUPOS_VALIDOS:
        lista = [a for a in alumnos if a["grupo"] == grupo]
        regs = [r for r in registros if r["grupo"] == grupo]
        presentes = sum(r["estado"] == "Presente" for r in regs)
        faltas_g = sum(r["estado"] == "Falta" for r in regs)
        retardos = sum(r["estado"] == "Retardo" for r in regs)
        total = len(regs)
        porcentaje = (presentes / total * 100) if total else 0
        tabla.insert("", "end", values=(grupo, len(lista), presentes, faltas_g, retardos, f"{porcentaje:.1f}%"))

    tk.Label(panel_contenido, text="Alumnos que requieren seguimiento", bg=FONDO, fg=GUINDA, font=("Arial", tam_fuente(14), "bold")).pack(anchor="w", pady=(12, 6))
    alertas = crear_tabla(panel_contenido, ("nombre", "grupo", "faltas", "nivel"), ("Alumno", "Grupo", "Faltas", "Alerta"), altura=8)
    alertas.tag_configure("amarillo", background="#FFF4C2", foreground="#7A5B00")
    alertas.tag_configure("naranja", background="#FFE3C2", foreground="#9A4700")
    alertas.tag_configure("rojo", background="#FFD6D6", foreground="#991B1B")
    for a in alumnos_ordenados():
        faltas = contar_faltas(a["nombre"], a["grupo"])
        nivel, _, _ = nivel_alerta(faltas)
        if faltas:
            tag = {"Amarillo": "amarillo", "Naranja": "naranja", "Rojo": "rojo"}.get(nivel)
            alertas.insert("", "end", values=(a["nombre"], a["grupo"], faltas, nivel), tags=(tag,))
    if not any(contar_faltas(a["nombre"], a["grupo"]) for a in alumnos):
        tk.Label(panel_contenido, text="No hay alumnos con faltas registradas.", bg=FONDO, fg="#1E7E48", font=("Arial", tam_fuente(10), "bold")).pack(anchor="w", pady=8)


def mostrar_reportes_completos():
    if rol_actual != "director":
        return
    preparar_pagina("Reportes completos", "Historial de asistencia e incidencias de todos los docentes.")
    tk.Label(panel_contenido, text="Asistencia", bg=FONDO, fg=GUINDA, font=("Arial", tam_fuente(13), "bold")).pack(anchor="w", pady=(8, 0))
    tabla_a = crear_tabla(panel_contenido, ("fecha", "nombre", "grupo", "estado", "docente"), ("Fecha", "Alumno", "Grupo", "Estado", "Docente"), altura=7)
    for r in reversed(registros):
        tabla_a.insert("", "end", values=(r["fecha"], r["nombre"], r["grupo"], r["estado"], r["docente"]))
    tk.Label(panel_contenido, text="Incidencias", bg=FONDO, fg=GUINDA, font=("Arial", tam_fuente(13), "bold")).pack(anchor="w", pady=(12, 0))
    tabla_i = crear_tabla(panel_contenido, ("fecha", "nombre", "grupo", "descripcion"), ("Fecha", "Alumno", "Grupo", "Descripción"), altura=7)
    for inc in reversed(incidencias):
        tabla_i.insert("", "end", values=(inc["fecha"], inc["nombre"], inc["grupo"], inc["descripcion"]))


def mostrar_cartas():
    if rol_actual != "director":
        return
    preparar_pagina("Cartas compromiso para tutor", "Genera cartas para cualquier grupo.")
    if not alumnos:
        tk.Label(panel_contenido, text="No hay alumnos registrados.", bg=FONDO, fg=TEXTO_SEC, font=("Arial", tam_fuente(11))).pack(anchor="w")
        return
    form = crear_tarjeta(panel_contenido, padx=24, pady=22)
    form.pack(fill="x", pady=(0, 18))

    tk.Label(form, text="Alumno:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=0, column=0, sticky="w", pady=6)
    ops = [f'{a["nombre"]} | {a["grupo"]}' for a in alumnos_ordenados()]
    sel = ttk.Combobox(form, values=ops, state="readonly", font=("Arial", tam_fuente(11)))
    sel.grid(row=0, column=1, sticky="ew", padx=8, pady=6)
    sel.current(0)

    tk.Label(form, text="Nombre del tutor:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=1, column=0, sticky="w", pady=6)
    et = crear_entrada(form)
    et.grid(row=1, column=1, sticky="ew", padx=8, pady=6, ipady=4)

    tk.Label(form, text="Motivo:", bg=BLANCO, fg=TEXTO, font=("Arial", tam_fuente(10), "bold")).grid(row=2, column=0, sticky="nw", pady=6)
    em = tk.Text(form, height=4, wrap="word", relief="solid", bd=1, bg=BLANCO, fg=TEXTO, insertbackground=GUINDA, font=("Arial", tam_fuente(11)))
    em.grid(row=2, column=1, sticky="ew", padx=8, pady=6)
    form.grid_columnconfigure(1, weight=1)

    tabla = crear_tabla(panel_contenido, ("fecha", "nombre", "grupo", "tutor"), ("Fecha", "Alumno", "Grupo", "Tutor"), altura=7)

    def act():
        tabla.delete(*tabla.get_children())
        for c in reversed(cartas_compromiso):
            tabla.insert("", "end", values=(c["fecha"], c["nombre"], c["grupo"], c["tutor"]))

    def gen():
        if not sel.get():
            return
        tut = et.get().strip()
        mot = em.get("1.0", "end").strip()
        if not tut or not mot:
            messagebox.showwarning("Incompleto", "Escribe tutor y motivo")
            return
        n, g = sel.get().split(" | ", 1)
        contenido = (
            f"CARTA COMPROMISO PARA TUTOR\nSISTEMA DE ASISTENCIA ESCOLAR\n\n"
            f"Fecha: {fecha_hoy()}\nNombre del alumno: {n}\nGrupo: {g}\nNombre del tutor: {tut}\n\n"
            f"Motivo:\n{mot}\n\nFirma del tutor: __________________________\n\nFirma de dirección: _______________________\n"
        )
        cartas_compromiso.append({"fecha": fecha_hoy(), "nombre": n, "grupo": g, "tutor": tut, "contenido": contenido})
        guardar_base_datos()
        act()
        exportar_txt(f"carta_compromiso_{n.replace(' ', '_')}.txt", contenido)

    crear_boton(form, "Generar y guardar carta", gen).grid(row=3, column=0, columnspan=2, sticky="ew", pady=12)
    act()


def al_redimensionar(event):
    if event.widget is root:
        aplicar_estilos_adaptativos()


root.bind("<Configure>", al_redimensionar)
root.bind("<F11>", alternar_pantalla_completa)
root.bind("<Escape>", salir_pantalla_completa)

configurar_pantalla_completa(True)
root.state('zoomed')
mostrar_login()
root.mainloop()