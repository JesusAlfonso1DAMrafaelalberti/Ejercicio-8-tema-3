def print_titulo(t: str):
    print("=" * 80)
    print(t)
    print("=" * 80)

def print_seccion(t: str):
    print("-" * 80)
    print(t)
    print("-" * 80)

def aplicar_dano(objetivo, cantidad: int, causa: str = "impacto"):
    objetivo.recibir_dano(cantidad)
    return f"{objetivo.nombre} recibe {cantidad} de daño por {causa}. Estado: {objetivo.estado}, HP: {objetivo.hp}"
