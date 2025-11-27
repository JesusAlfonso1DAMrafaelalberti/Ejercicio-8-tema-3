import tkinter as tk
from tkinter import ttk, messagebox
import math
import os

# Sonidos: intentar cargar pygame si disponible
try:
    import pygame
    pygame.mixer.init()
    HAS_PYGAME = True
except Exception:
    HAS_PYGAME = False

from naval.modelos import (
    Fragata, Corbeta, Submarino, SistemaArmas, SistemaSensores,
    Capitan, Flota, ESTADO_OK, ESTADO_DANIADO, ESTADO_HUNDIDO
)

SOUND_DIR = "sounds"

def load_sound(name):
    if not HAS_PYGAME:
        return None
    path = os.path.join(SOUND_DIR, name)
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    return None

SOUNDS = {
    "misil_aa": load_sound("misil_aa.wav"),
    "misil_ab": load_sound("misil_antibuque.wav"),
    "torpedo": load_sound("torpedo.wav"),
    "ping": load_sound("sonar_ping.wav"),
    "deteccion": load_sound("deteccion.wav"),
    "explosion": load_sound("explosion.wav"),
}

def play(sound_key):
    s = SOUNDS.get(sound_key)
    if s:
        s.play()
    else:
        # si no hay sonido, no hacemos nada (evitamos errores)
        pass

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador Flota Naval")
        self.geometry("1000x600")
        self.resizable(False, False)

        # Estado y datos
        self.canvas = tk.Canvas(self, width=800, height=600, bg="#0e1a2b")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH)

        side = tk.Frame(self, width=200, height=600, bg="#f6f7fb")
        side.pack(side=tk.RIGHT, fill=tk.Y)

        self.info_text = tk.Text(side, width=28, height=22)
        self.info_text.pack(pady=6)

        self.btns = tk.Frame(side)
        self.btns.pack(fill=tk.X, padx=6, pady=4)

        # Crear objetos de dominio
        self.fragata = Fragata(
            nombre="Fragata F-110", pais="España",
            eslora_m=145.0, desplazamiento_t=6100.0,
            velocidad_nudos=28.0, rol="Defensa aérea",
            x=120, y=180
        )
        self.fragata.capitan = Capitan("Carlos Ruiz", "Capitán de Fragata")
        self.fragata.sistema_armas = SistemaArmas(misiles_aa=10, misiles_antibuque=6, torpedos=0, helicopteros=1)
        self.fragata.sistema_sensores = SistemaSensores(tipo_principal="Radar", rango=150.0)  # px

        self.corbeta = Corbeta(
            nombre="Corbeta C-80", pais="España",
            eslora_m=95.0, desplazamiento_t=2500.0,
            velocidad_nudos=26.0, rol="Escolta",
            x=300, y=120
        )
        self.corbeta.sistema_armas = SistemaArmas(misiles_aa=4, misiles_antibuque=4, torpedos=0, helicopteros=0)
        self.corbeta.sistema_sensores = SistemaSensores(tipo_principal="Radar", rango=150.0)

        self.submarino = Submarino(
            nombre="Submarino S-80", pais="España",
            eslora_m=81.0, desplazamiento_t=3000.0,
            velocidad_nudos=20.0, rol="Ataque",
            x=500, y=280
        )
        self.submarino.sistema_armas = SistemaArmas(misiles_aa=0, misiles_antibuque=0, torpedos=6, helicopteros=0)
        self.submarino.sistema_sensores = SistemaSensores(tipo_principal="Sonar", rango=150.0)

        self.flota = Flota(nombre="Flota Española")
        self.flota.agregar(self.fragata)
        self.flota.agregar(self.corbeta)
        self.flota.agregar(self.submarino)

        # Dibujar iconos en canvas
        self.items = {}
        self.draw_icons()

        # Controles
        self.build_buttons()

        # Mostrar info inicial
        self.update_info()

    def draw_icons(self):
        # Fragata: rectángulo azul
        fid = self.canvas.create_rectangle(
            self.fragata.x-20, self.fragata.y-10, self.fragata.x+20, self.fragata.y+10,
            fill="#2b6cb0", outline="#cbd5e0", width=2
        )
        self.canvas.create_text(self.fragata.x, self.fragata.y-16, text="Fragata", fill="white")
        self.items["fragata"] = fid

        # Corbeta: rectángulo verde
        cid = self.canvas.create_rectangle(
            self.corbeta.x-18, self.corbeta.y-9, self.corbeta.x+18, self.corbeta.y+9,
            fill="#2f855a", outline="#cbd5e0", width=2
        )
        self.canvas.create_text(self.corbeta.x, self.corbeta.y-16, text="Corbeta", fill="white")
        self.items["corbeta"] = cid

        # Submarino: óvalo gris
        sid = self.canvas.create_oval(
            self.submarino.x-16, self.submarino.y-10, self.submarino.x+16, self.submarino.y+10,
            fill="#718096", outline="#cbd5e0", width=2
        )
        self.canvas.create_text(self.submarino.x, self.submarino.y-16, text="Submarino", fill="white")
        self.items["submarino"] = sid

    def build_buttons(self):
        # Movimiento
        ttk.Button(self.btns, text="Mover Fragata", command=lambda: self.move(self.fragata, 20, 0)).grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ttk.Button(self.btns, text="Mover Corbeta", command=lambda: self.move(self.corbeta, -20, 0)).grid(row=0, column=1, sticky="ew", padx=2, pady=2)
        ttk.Button(self.btns, text="Mover Submarino", command=lambda: self.move(self.submarino, 0, 20)).grid(row=0, column=2, sticky="ew", padx=2, pady=2)

        # Sensores
        ttk.Button(self.btns, text="Escanear sensores", command=self.scan_sensores).grid(row=1, column=0, columnspan=3, sticky="ew", padx=2, pady=2)

        # Armas (lanzar según tipo elegido en combobox)
        self.objetivo_var = tk.StringVar(value="corbeta")
        ttk.Label(self.btns, text="Objetivo:").grid(row=2, column=0, padx=2, pady=2)
        ttk.Combobox(self.btns, textvariable=self.objetivo_var, values=["fragata", "corbeta", "submarino"], state="readonly").grid(row=2, column=1, padx=2, pady=2)
        ttk.Button(self.btns, text="Lanzar arma", command=self.lanzar_arma).grid(row=2, column=2, sticky="ew", padx=2, pady=2)

        # Sonido de ataque
        ttk.Button(self.btns, text="Reproducir sonido de ataque", command=lambda: play("deteccion")).grid(row=3, column=0, columnspan=3, sticky="ew", padx=2, pady=2)

        # Simular daño
        ttk.Button(self.btns, text="Simular daño al objetivo", command=self.simular_dano).grid(row=4, column=0, columnspan=3, sticky="ew", padx=2, pady=2)

        # Flota
        ttk.Button(self.btns, text="Mostrar estado de la Flota", command=self.mostrar_flota).grid(row=5, column=0, columnspan=3, sticky="ew", padx=2, pady=2)
        ttk.Button(self.btns, text="Ordenar ataque", command=self.ordenar_ataque).grid(row=6, column=0, columnspan=3, sticky="ew", padx=2, pady=2)

    def update_info(self):
        self.info_text.delete("1.0", tk.END)
        for p in [self.fragata, self.corbeta, self.submarino]:
            self.info_text.insert(tk.END, p.info() + "\n")

    def move(self, p, dx, dy):
        p.mover(dx, dy)
        tag = "fragata" if isinstance(p, Fragata) else ("corbeta" if isinstance(p, Corbeta) else "submarino")
        item = self.items[tag]
        # actualizar posición en canvas
        bbox = self.canvas.bbox(item)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        self.canvas.coords(item, p.x - w/2, p.y - h/2, p.x + w/2, p.y + h/2)
        # mover el texto asociado buscando el texto más cercano por coordenadas (simplificado)
        self.canvas.create_text(p.x, p.y-16, text=tag.capitalize(), fill="white")
        self.update_info()

    def scan_sensores(self):
        # Si dos plataformas están a menos de 150 px -> detectar
        pairs = [
            (self.fragata, self.corbeta),
            (self.fragata, self.submarino),
            (self.corbeta, self.submarino)
        ]
        eventos = []
        for a, b in pairs:
            d = self.dist(a, b)
            if a.sistema_sensores.detectar(d) or b.sistema_sensores.detectar(d):
                eventos.append(f"Detección entre {a.nombre} y {b.nombre} a {int(d)} px")
                play("ping")
        if eventos:
            messagebox.showinfo("Sensores", "\n".join(eventos))
        else:
            messagebox.showinfo("Sensores", "Sin contactos en rango.")
        self.update_info()

    def dist(self, a, b) -> float:
        return math.hypot(a.x - b.x, a.y - b.y)

    def get_objetivo(self):
        key = self.objetivo_var.get()
        return {"fragata": self.fragata, "corbeta": self.corbeta, "submarino": self.submarino}[key]

    def lanzar_arma(self):
        # Seleccionar atacante automáticamente según tipo de arma: usamos Fragata primero, luego Corbeta, luego Submarino
        # Para que sea flexible, disparamos según el tipo (el objetivo viene del combobox)
        objetivo = self.get_objetivo()
        eventos = []

        # Elegimos atacante distinto del objetivo siguiendo orden: Fragata -> Corbeta -> Submarino
        atacantes = [self.fragata, self.corbeta, self.submarino]
        atacante = next((p for p in atacantes if p is not objetivo), None)
        if atacante is None:
            return

        if isinstance(atacante, Fragata):
            ok = atacante.disparar_misil_aa()
            eventos.append(f"{atacante.nombre} dispara misil AA: {'OK' if ok else 'SIN MUNICIÓN'}")
            if ok:
                self.animar_proyectil(atacante, objetivo, color="#63b3ed")
                objetivo.recibir_dano(25)
                play("misil_aa")
                play("explosion")
        elif isinstance(atacante, Corbeta):
            ok = atacante.disparar_misil_antibuque()
            eventos.append(f"{atacante.nombre} lanza misil antibuque: {'OK' if ok else 'SIN MUNICIÓN'}")
            if ok:
                self.animar_proyectil(atacante, objetivo, color="#68d391")
                objetivo.recibir_dano(30)
                play("misil_ab")
                play("explosion")
        elif isinstance(atacante, Submarino):
            ok = atacante.lanzar_torpedo()
            eventos.append(f"{atacante.nombre} lanza torpedo: {'OK' if ok else 'SIN MUNICIÓN'}")
            if ok:
                self.animar_proyectil(atacante, objetivo, color="#a0aec0")
                objetivo.recibir_dano(40)
                play("torpedo")
                play("explosion")

        self.update_info()
        messagebox.showinfo("Arma", "\n".join(eventos))

    def animar_proyectil(self, origen, destino, color="#ffffff"):
        # Línea que avanza desde origen hacia destino
        x0, y0 = origen.x, origen.y
        x1, y1 = destino.x, destino.y
        steps = 20
        for i in range(1, steps + 1):
            xi = x0 + (x1 - x0) * i / steps
            yi = y0 + (y1 - y0) * i / steps
            line = self.canvas.create_line(x0, y0, xi, yi, fill=color, width=2)
            self.canvas.update()
            self.after(20)
            self.canvas.delete(line)

    def simular_dano(self):
        objetivo = self.get_objetivo()
        objetivo.recibir_dano(35)
        play("explosion")
        self.update_info()
        messagebox.showinfo("Daño", f"{objetivo.nombre} recibe daño. Estado: {objetivo.estado}, HP: {objetivo.hp}")

    def mostrar_flota(self):
        info = self.flota.listado()
        top = tk.Toplevel(self)
        top.title("Estado de la Flota")
        text = tk.Text(top, width=100, height=30)
        text.pack(fill=tk.BOTH, expand=True)
        text.insert(tk.END, info)

    def ordenar_ataque(self):
        eventos = self.flota.ordenar_ataque()
        # aplicar daños simples a objetivos aleatorios: aquí usamos el más cercano a cada atacante
        for p in [self.fragata, self.corbeta, self.submarino]:
            objetivo = self.objetivo_mas_cercano(p)
            if objetivo and objetivo is not p:
                # daño según atacante
                dano = 25 if isinstance(p, Fragata) else (30 if isinstance(p, Corbeta) else 40)
                objetivo.recibir_dano(dano)
        self.update_info()
        # sonido general (una secuencia corta si existen)
        play("misil_aa"); play("misil_ab"); play("torpedo"); play("explosion")
        messagebox.showinfo("Orden de Ataque", "\n".join(eventos))

    def objetivo_mas_cercano(self, atacante):
        candidatos = [self.fragata, self.corbeta, self.submarino]
        candidatos = [c for c in candidatos if c is not atacante]
        if not candidatos:
            return None
        return min(candidatos, key=lambda c: self.dist(atacante, c))

if __name__ == "__main__":
    app = App()
    app.mainloop()
