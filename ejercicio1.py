from naval.modelos import (
    Fragata, Corbeta, Submarino, SistemaArmas, SistemaSensores,
    Capitan, Flota
)
from naval.utils import print_titulo, print_seccion, aplicar_dano

def crear_objetos_iniciales():
    # Fragata española
    fragata = Fragata(
        nombre="Fragata F-110",
        pais="España",
        eslora_m=145.0,
        desplazamiento_t=6100.0,
        velocidad_nudos=28.0,
        rol="Defensa aérea"
    )
    fragata.sistema_armas = SistemaArmas(misiles_aa=16, misiles_antibuque=8, torpedos=0, helicopteros=1)
    fragata.sistema_sensores = SistemaSensores(tipo_principal="Radar", rango=40.0)
    fragata.capitan = Capitan(nombre="Carlos Ruiz", rango="Capitán de Fragata")

    # Corbeta española
    corbeta = Corbeta(
        nombre="Corbeta C-80",
        pais="España",
        eslora_m=95.0,
        desplazamiento_t=2500.0,
        velocidad_nudos=26.0,
        rol="Escolta"
    )
    corbeta.sistema_armas = SistemaArmas(misiles_aa=8, misiles_antibuque=4, torpedos=0, helicopteros=0)
    corbeta.sistema_sensores = SistemaSensores(tipo_principal="Radar", rango=35.0)

    # Submarino español
    submarino = Submarino(
        nombre="Submarino S-80",
        pais="España",
        eslora_m=81.0,
        desplazamiento_t=3000.0,
        velocidad_nudos=20.0,
        rol="Ataque"
    )
    submarino.sistema_armas = SistemaArmas(misiles_aa=0, misiles_antibuque=0, torpedos=6, helicopteros=0)
    submarino.sistema_sensores = SistemaSensores(tipo_principal="Sonar", rango=50.0)

    return fragata, corbeta, submarino

def imprimir_info(plataformas):
    for p in plataformas:
        print(p.info())

def simular_acciones(fragata, corbeta, submarino):
    eventos = []

    # Fragata: dispara misil AA y despega helicóptero
    eventos.append(f"Fragata dispara AA: {'OK' if fragata.disparar_misil_aa() else 'SIN MUNICIÓN'}")
    eventos.append(f"Fragata despega helicóptero: {'OK' if fragata.despegar_helicoptero() else 'SIN HELICÓPTEROS'}")

    # Corbeta: patrulla
    eventos.append(corbeta.patrullar(costera=True))

    # Submarino: se sumerge, detecta contacto y lanza torpedo
    eventos.append(submarino.sumergirse())
    # simulamos un contacto a 30 km (menor que su rango 50)
    deteccion = submarino.detectar_contacto(distancia=30.0)
    eventos.append(f"Submarino detecta contacto: {'Sí' if deteccion else 'No'}")
    eventos.append(f"Submarino lanza torpedo: {'OK' if submarino.lanzar_torpedo() else 'SIN MUNICIÓN'}")

    return eventos

def cambios_post_acciones(fragata, corbeta, submarino):
    eventos = []
    # Alguno recibe daño
    eventos.append(aplicar_dano(corbeta, cantidad=35, causa="explosión cercana"))
    # Cambiar valores de sensores y armas
    fragata.sistema_sensores.rango = 42.0  # mejora radar
    fragata.sistema_armas.misiles_aa += 2  # reaprovisionamiento
    submarino.sistema_sensores.activo = True
    eventos.append("Se ajusta radar de la Fragata a 42.0 y se añaden 2 AA.")
    return eventos

def main():
    print_titulo("EJERCICIO 1 - Consola: Creación de objetos, composición y simulación")
    fragata, corbeta, submarino = crear_objetos_iniciales()

    flota = Flota(nombre="Flota Española")
    flota.agregar(fragata)
    flota.agregar(corbeta)
    flota.agregar(submarino)

    print_seccion("Información inicial de las plataformas")
    imprimir_info([fragata, corbeta, submarino])

    print_seccion("Simulación de acciones")
    for e in simular_acciones(fragata, corbeta, submarino):
        print("•", e)

    print_seccion("Cambios tras acciones")
    for e in cambios_post_acciones(fragata, corbeta, submarino):
        print("•", e)

    print_seccion("Información final de las plataformas")
    imprimir_info([fragata, corbeta, submarino])

    print_seccion("Listado de la Flota")
    print(flota.listado())

    print_seccion("Ordenar Ataque (Flota)")
    for e in flota.ordenar_ataque():
        print("•", e)

if __name__ == "__main__":
    main()
