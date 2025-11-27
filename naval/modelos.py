from dataclasses import dataclass, field
from typing import Optional, List

# Estados operativos posibles
ESTADO_OK = "OK"
ESTADO_DANIADO = "Dañado"
ESTADO_HUNDIDO = "Hundido"

@dataclass
class Capitan:
    nombre: str
    rango: str

@dataclass
class SistemaArmas:
    # Inventario genérico; cada plataforma usa los que aplique
    misiles_aa: int = 0
    misiles_antibuque: int = 0
    torpedos: int = 0
    helicopteros: int = 0

    def disparar_misil_aa(self) -> bool:
        if self.misiles_aa > 0:
            self.misiles_aa -= 1
            return True
        return False

    def disparar_misil_antibuque(self) -> bool:
        if self.misiles_antibuque > 0:
            self.misiles_antibuque -= 1
            return True
        return False

    def lanzar_torpedo(self) -> bool:
        if self.torpedos > 0:
            self.torpedos -= 1
            return True
        return False

    def despegar_helicoptero(self) -> bool:
        if self.helicopteros > 0:
            self.helicopteros -= 1
            return True
        return False

@dataclass
class SistemaSensores:
    # Tipo principal y rango de detección (km para consola, px para GUI)
    tipo_principal: str = "Radar"  # o "Sonar"
    rango: float = 40.0             # consola: km; GUI: píxeles si se usa solo GUI
    # Flags de estado
    activo: bool = True
    ultimo_contacto: Optional[str] = None

    def detectar(self, distancia: float) -> bool:
        # Detecta si activo y distancia <= rango
        encontrado = self.activo and (distancia <= self.rango)
        self.ultimo_contacto = "Contacto" if encontrado else None
        return encontrado

@dataclass
class Plataforma:
    nombre: str
    pais: str
    eslora_m: float
    desplazamiento_t: float
    velocidad_nudos: float
    rol: str
    sistema_armas: SistemaArmas = field(default_factory=SistemaArmas)
    sistema_sensores: SistemaSensores = field(default_factory=SistemaSensores)
    capitan: Optional[Capitan] = None
    estado: str = ESTADO_OK
    hp: int = 100  # puntos de vida simples para simular daño

    # Posición para GUI
    x: int = 100
    y: int = 100

    def recibir_dano(self, cantidad: int):
        if self.estado == ESTADO_HUNDIDO:
            return
        self.hp = max(0, self.hp - cantidad)
        if self.hp == 0:
            self.estado = ESTADO_HUNDIDO
        elif self.hp < 50:
            self.estado = ESTADO_DANIADO
        else:
            self.estado = ESTADO_OK

    def mover(self, dx: int, dy: int):
        self.x += dx
        self.y += dy

    # Métodos que las subclases pueden utilizar/reescribir
    def info(self) -> str:
        cap = f"{self.capitan.nombre} ({self.capitan.rango})" if self.capitan else "Sin capitán"
        return (
            f"{self.nombre} [{self.pais}] - Rol: {self.rol}\n"
            f"Eslora: {self.eslora_m} m | Desplazamiento: {self.desplazamiento_t} t | Velocidad: {self.velocidad_nudos} nd\n"
            f"Estado: {self.estado} | HP: {self.hp}\n"
            f"Capitán: {cap}\n"
            f"Sensores: {self.sistema_sensores.tipo_principal} (rango {self.sistema_sensores.rango}) "
            f"| Activo: {self.sistema_sensores.activo}\n"
            f"Armas: AA={self.sistema_armas.misiles_aa}, AntiBuque={self.sistema_armas.misiles_antibuque}, "
            f"Torpedos={self.sistema_armas.torpedos}, Helos={self.sistema_armas.helicopteros}\n"
        )

class Fragata(Plataforma):
    def disparar_misil_aa(self) -> bool:
        return self.sistema_armas.disparar_misil_aa()

    def despegar_helicoptero(self) -> bool:
        return self.sistema_armas.despegar_helicoptero()

class Corbeta(Plataforma):
    def patrullar(self, costera: bool = True) -> str:
        zona = "costera" if costera else "oceánica"
        return f"{self.nombre} patrulla zona {zona}"

    def disparar_misil_antibuque(self) -> bool:
        return self.sistema_armas.disparar_misil_antibuque()

class Submarino(Plataforma):
    sumergido: bool = False

    def sumergirse(self) -> str:
        self.sumergido = True
        self.sistema_sensores.tipo_principal = "Sonar"
        return f"{self.nombre} se sumerge. Sonar activado."

    def lanzar_torpedo(self) -> bool:
        return self.sistema_armas.lanzar_torpedo()

    def detectar_contacto(self, distancia: float) -> bool:
        return self.sistema_sensores.detectar(distancia)

@dataclass
class Flota:
    nombre: str
    plataformas: List[Plataforma] = field(default_factory=list)

    def agregar(self, p: Plataforma):
        self.plataformas.append(p)

    def listado(self) -> str:
        return "\n".join([p.info() for p in self.plataformas])

    def ordenar_ataque(self) -> List[str]:
        eventos = []
        for p in self.plataformas:
            if isinstance(p, Fragata):
                ok = p.disparar_misil_aa()
                eventos.append(f"Fragata {p.nombre} dispara misil AA: {'OK' if ok else 'SIN MUNICIÓN'}")
            elif isinstance(p, Corbeta):
                ok = p.disparar_misil_antibuque()
                eventos.append(f"Corbeta {p.nombre} lanza misil antibuque: {'OK' if ok else 'SIN MUNICIÓN'}")
            elif isinstance(p, Submarino):
                ok = p.lanzar_torpedo()
                eventos.append(f"Submarino {p.nombre} lanza torpedo: {'OK' if ok else 'SIN MUNICIÓN'}")
        return eventos
