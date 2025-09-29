# Proyecto: Resolución de Integrales
# Autor: Joel Báez
# Lenguaje: Python
# Librerías: Sympy, Rich
# Fecha: 2025

import sympy as sp
from rich.console import Console
from rich.table import Table

# Configuración
console = Console()
x = sp.Symbol('x')

# -------- FUNCIÓN PARA IDENTIFICAR MÉTODO ----------
def identificar_metodo(expr):
    """Detecta el método de integración sugerido según el tipo de integral"""
    if expr.has(sp.sqrt(9 - x**2)) or expr.has(sp.sqrt(x**2 + 4)) or expr.has(sp.sqrt(x**2 - 4)):
        return "Sustitución trigonométrica"
    elif expr.is_rational_function():
        return "Fracciones parciales"
    elif expr.has(sp.sin(x)) or expr.has(sp.cos(x)):
        if expr.is_polynomial(x):
            return "Posible integración por partes"
    elif expr.has(sp.exp(x)) and expr.is_polynomial(x):
        return "Integración por partes"
    else:
        return "Integración directa o método mixto"

# -------- FUNCIÓN PARA RESOLVER INTEGRALES ----------
def resolver_integral(expr):
    console.rule("[bold blue]Resolviendo Integral[/bold blue]")
    console.print(f"📘 Integral: ∫ {sp.pretty(expr)} dx", style="yellow")

    metodo = identificar_metodo(expr)
    console.print(f"\n👉 Método sugerido: [bold green]{metodo}[/bold green]\n")

    # Calcular integral
    try:
        resultado = sp.integrate(expr, x)
        console.print("✅ Resultado:", style="cyan")
        console.print(sp.pretty(resultado) + " + C\n", style="bold white on black")
    except Exception as e:
        console.print(f"❌ Error al resolver: {e}", style="red")

    console.rule("")

# -------- MENÚ INTERACTIVO ----------
def menu():
    while True:
        console.print("\n[bold cyan]=== PROYECTO INTEGRALES ===[/bold cyan]")
        console.print("1. Escribir una integral personalizada")
        console.print("2. Probar ejemplos de la guía")
        console.print("3. Salir")

        opcion = input("\n👉 Selecciona una opción: ")

        if opcion == "1":
            expr_str = input("Escribe la integral en función de x (ej: (5*x+7)/((x-1)*(x+2)) ): ")
            try:
                expr = sp.sympify(expr_str)
                resolver_integral(expr)
            except:
                console.print("❌ Expresión inválida.", style="red")

        elif opcion == "2":
            ejemplos = {
                1: 1/sp.sqrt(9 - x**2),
                2: 1/sp.sqrt(x**2 + 4),
                3: (5*x+7)/((x-1)*(x+2)),
                4: (x**2+1)/(x**2*(x-1)),
                5: x/(x**2+1)**2,
                6: sp.sin(x)/x,
                7: (x**2)*sp.exp(x)
            }
            table = Table(title="Ejemplos disponibles")
            table.add_column("Número", style="cyan")
            table.add_column("Integral", style="yellow")
            for k, v in ejemplos.items():
                table.add_row(str(k), f"∫ {v} dx")
            console.print(table)

            try:
                n = int(input("👉 Número de ejemplo: "))
                if n in ejemplos:
                    resolver_integral(ejemplos[n])
                else:
                    console.print("Ejemplo no disponible.", style="red")
            except:
                console.print("Entrada inválida.", style="red")

        elif opcion == "3":
            console.print("👋 Saliendo del programa...", style="green")
            break
        else:
            console.print("❌ Opción inválida.", style="red")

# -------- EJECUCIÓN PRINCIPAL ----------
if __name__ == "__main__":
    menu()
