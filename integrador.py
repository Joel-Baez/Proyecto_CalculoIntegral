# integrador.py
# Lógica de detección de método, integración y generación de pasos en LaTeX
import sympy as sp

x = sp.Symbol("x")

# ----------------- EJEMPLOS AMPLIADOS (20 por método) ----------------
ejemplos = {
    "Regla de la potencia": [
        "x", "x**2", "x**3", "x**4", "x**5", "x**10", "5*x**7", "3*x**2",
        "1/x", "1/x**2", "1/x**3", "x**(-1/2)", "x**(3/2)", "x**(1/3)",
        "x**(4/3)", "x**(-2/3)", "2*x+1", "7*x**6", "x**0", "x**8"
    ],
    "Fracciones parciales": [
        "(5*x+7)/((x-1)*(x+2))",
        "(x**2+1)/(x**2*(x-1))",
        "(3*x+2)/(x*(x+1))",
        "(x**2+3*x+2)/((x+1)*(x+2))",
        "(2*x+5)/(x**2-1)",
        "(4*x+1)/(x**2+2*x+1)",
        "(x**3+2)/(x*(x**2+1))",
        "(7*x-4)/(x**2-4)",
        "(x**2+5)/(x*(x-2))",
        "(x**3+2*x)/(x**2*(x+1))",
        "(x+2)/(x**2+3*x+2)",
        "(2*x+3)/(x*(x-1)*(x+2))",
        "(3*x**2+1)/(x*(x**2+1))",
        "(x**2+1)/((x-1)*(x**2+1))",
        "5/(x*(x+1)*(x+2))",
        "(x**2+4)/(x*(x**2+4))",
        "(2*x**2+3)/(x**3 - x)",
        "(x**2+6*x+5)/((x+1)*(x+5))",
        "(3*x+1)/(x**2+x)",
        "(x**2+2)/(x*(x+3))"
    ],
    "Integración trigonométrica": [
        "sin(x)", "cos(x)", "tan(x)", "sin(x)**2", "cos(x)**2", "sin(x)*cos(x)",
        "sin(x)**3", "cos(x)**3", "sin(2*x)", "cos(2*x)", "sec(x)**2", "sec(x)*tan(x)",
        "sin(x)/(1+cos(x))", "cos(x)/(1+sin(x))", "sin(x)/cos(x)", "sin(x)**4",
        "cos(x)**4", "sin(x)*cos(x)**2", "sin(3*x)", "cos(3*x)"
    ],
    "Integración por partes": [
        "x*exp(x)", "x**2*exp(x)", "x*log(x)", "x**2*log(x)", "x*sin(x)", "x*cos(x)",
        "x**2*sin(x)", "x**2*cos(x)", "exp(x)*cos(x)", "exp(x)*sin(x)",
        "x*atan(x)", "x*asin(x)", "x**3*exp(x)", "x**3*log(x)", "ln(x)", "x*(ln(x))",
        "x*(ln(x))**2", "x*sqrt(x)", "x**2*sqrt(x)", "x*E**x"
    ],
    "Sustitución trigonométrica": [
        "1/sqrt(9-x**2)", "1/sqrt(1-x**2)", "1/sqrt(x**2+4)", "1/sqrt(x**2-4)",
        "x/sqrt(16-x**2)", "1/((x**2+9)**(1/2))", "1/((x**2-1)**(1/2))",
        "x/sqrt(x**2+1)", "x**2/sqrt(25-x**2)", "1/(x*sqrt(x**2-1))",
        "x/sqrt(x**2-9)", "sqrt(9-x**2)", "x/sqrt(9-x**2)", "(x**2)/sqrt(x**2+4)",
        "x**3/sqrt(49-x**2)", "1/sqrt(x**2+1)", "x/((x**2+4)**(3/2))",
        "1/((x**2+4)**(3/2))", "1/sqrt(4-x**2)", "x**2/sqrt(4-x**2)"
    ]
}

# ----------------- HELPERS ----------------
def _latex(expr):
    try:
        return sp.latex(sp.simplify(expr))
    except Exception:
        return str(expr)

def _format_integral_latex(expr):
    return r"\int " + _latex(expr) + r"\,dx"

# ----------------- DETECCIÓN DE MÉTODO ----------------
def identificar_metodo(expr):
    # detectar raíz cuadrada / pow 1/2
    atoms = list(expr.atoms(sp.Pow, sp.Function))
    for a in atoms:
        if isinstance(a, sp.Pow) and a.exp == sp.Rational(1,2):
            return "Sustitución trigonométrica"
        if getattr(a, 'func', None) == sp.sqrt:
            return "Sustitución trigonométrica"
    try:
        if expr.is_rational_function(x):
            return "Fracciones parciales"
    except Exception:
        pass
    if expr.has(sp.sin) or expr.has(sp.cos) or expr.has(sp.tan) or expr.has(sp.sec) or expr.has(sp.csc):
        return "Integración trigonométrica"
    # por partes heurística: presencia de log, atan, exp o producto con polinomio
    if expr.has(sp.log) or expr.has(sp.atan) or expr.has(sp.asin) or expr.has(sp.exp):
        # if product with polynomial part
        if expr.is_Mul:
            return "Integración por partes"
        if any(arg.is_polynomial(x) for arg in sp.Mul.make_args(expr)):
            return "Integración por partes"
    if expr.is_polynomial(x) or any(arg.is_polynomial(x) for arg in sp.Add.make_args(expr)):
        return "Regla de la potencia"
    return "Método mixto o directo"

# ----------------- MÉTODOS: implementación que genera pasos en LaTeX ----------------

def resolver_potencia(expr):
    pasos = []
    pasos.append("Integral original:")
    pasos.append(f"$$ {_format_integral_latex(expr)} $$")
    expr_e = sp.expand(expr)
    terms = sp.Add.make_args(expr_e)
    pasos.append("Se integra término a término aplicando la regla de la potencia:")
    integrated_terms = []
    for t in terms:
        I = sp.integrate(t, x)
        pasos.append(f"$$\\int {_latex(t)}\\,dx = {_latex(I)}$$")
        integrated_terms.append(I)
    resultado = sp.simplify(sum(integrated_terms))
    pasos.append(f"Sumando los resultados: $$ {_latex(resultado)} + C $$")
    return resultado, pasos

def resolver_fracciones_parciales(expr):
    pasos = []
    pasos.append("Integral original:")
    pasos.append(f"$$ {_format_integral_latex(expr)} $$")
    try:
        expr_t = sp.together(expr)
        pasos.append(f"Unificamos en una sola fracción: $$ {_latex(expr_t)} $$")
        aparted = sp.apart(expr_t, x)
        pasos.append(f"Descomposición en fracciones parciales: $$ {_latex(aparted)} $$")
        parts = sp.Add.make_args(aparted)
        integrated_parts = []
        for p in parts:
            I = sp.integrate(p, x)
            pasos.append(f"$$\\int {_latex(p)}\\,dx = {_latex(I)}$$")
            integrated_parts.append(I)
        resultado = sp.simplify(sum(integrated_parts))
        pasos.append(f"Resultado final: $$ {_latex(resultado)} + C $$")
        return resultado, pasos
    except Exception as e:
        pasos.append(f"No fue posible descomponer automáticamente: {e}")
        res = sp.integrate(expr, x)
        pasos.append(f"Resultado por SymPy: $$ {_latex(res)} $$")
        return res, pasos

def resolver_trig(expr):
    pasos = []
    pasos.append("Integral original:")
    pasos.append(f"$$ {_format_integral_latex(expr)} $$")
    # identidades concretas
    s = sp.expand_trig(expr)
    if _latex(s) != _latex(expr):
        pasos.append("Se aplica identidad trigonométrica para expandir/simplificar:")
        pasos.append(f"$$ {_latex(expr)} \\to {_latex(s)} $$")
    # manejar casos comunes
    if expr.has(sp.sin) and expr.has(sp.cos):
        # sin(x)*cos(x) -> 1/2 sin(2x)
        if (expr - (sp.Rational(1,2)*sp.sin(2*x))).simplify() == 0:
            pasos.append("Usamos identidad: $$\\sin x\\cos x = \\tfrac{1}{2}\\sin(2x)$$")
    if expr.has(sp.sin) and expr.has(sp.sin) and expr.has(sp.cos) == False:
        pass
    # casos sin^2 y cos^2
    if expr.has(sp.sin) and any([t.has(sp.sin) and getattr(t, 'exp', None) == 2 for t in expr.atoms(sp.Pow)]):
        pasos.append("Usamos identidad: $$\\sin^2 x = \\tfrac{1-\\cos(2x)}{2}$$")
    if expr.has(sp.cos) and any([t.has(sp.cos) and getattr(t, 'exp', None) == 2 for t in expr.atoms(sp.Pow)]):
        pasos.append("Usamos identidad: $$\\cos^2 x = \\tfrac{1+\\cos(2x)}{2}$$")
    # intentar integrar (SymPy suele manejar trig)
    try:
        res = sp.integrate(s, x)
        pasos.append(f"Integrando: $$\\int {_latex(s)}\\,dx = {_latex(res)}$$")
        return res, pasos
    except Exception as e:
        pasos.append(f"Error al integrar trigonométrica: {e}")
        res = sp.integrate(expr, x)
        pasos.append(f"Resultado (SymPy): $$ {_latex(res)} $$")
        return res, pasos

def resolver_partes(expr):
    pasos = []
    pasos.append("Integral original:")
    pasos.append(f"$$ {_format_integral_latex(expr)} $$")
    # elegir u por heurística LIATE
    def liate_rank(f):
        s = str(f)
        if 'log' in s or 'ln' in s:
            return 5
        inv_trigs = ('asin','acos','atan','arcsin','arccos','arctan')
        if any(name in s for name in inv_trigs):
            return 4
        try:
            if sp.expand(f).is_polynomial(x):
                return 3
        except Exception:
            pass
        if any(t in s for t in ('sin','cos','tan','sec','csc','cot')):
            return 2
        if 'exp' in s or 'E**' in s or 'e**' in s:
            return 1
        return 0

    # si es suma, aplicar por partes a cada término que tenga producto
    if expr.is_Add:
        pasos.append("La integral es suma de términos; aplicamos por partes término a término cuando corresponda.")
        integrated_terms = []
        for term in sp.Add.make_args(expr):
            if term.is_Mul:
                res_term, pasos_term = resolver_partes(term)
                pasos.extend(pasos_term)
                integrated_terms.append(res_term)
            else:
                I = sp.integrate(term, x)
                pasos.append(f"Integrando término directo: $$\\int {_latex(term)}\\,dx = {_latex(I)}$$")
                integrated_terms.append(I)
        return sp.simplify(sum(integrated_terms)), pasos

    # si multiplicación, elegir u
    if expr.is_Mul:
        factors = list(expr.args)
    else:
        # si no es producto explícito, tratar todo como candidato
        factors = [expr]

    best = None
    best_rank = -1
    for f in factors:
        r = liate_rank(f)
        if r > best_rank:
            best_rank = r
            best = f
    if best is None:
        pasos.append("No se pudo elegir u claramente; se utiliza SymPy como fallback.")
        res = sp.integrate(expr, x)
        pasos.append(f"Resultado (SymPy): $$ {_latex(res)} $$")
        return res, pasos

    u = best
    dv = sp.simplify(expr / u)
    du = sp.diff(u, x)
    try:
        v = sp.integrate(dv, x)
    except Exception as e:
        pasos.append(f"No se pudo integrar dv para obtener v: {e}")
        res = sp.integrate(expr, x)
        pasos.append(f"Resultado (SymPy): $$ {_latex(res)} $$")
        return res, pasos

    pasos.append("Aplicamos integración por partes con elección:")
    pasos.append(f"$$u = {_latex(u)},\\quad dv = {_latex(dv)}\\,dx$$")
    pasos.append(f"Entonces $$du = {_latex(du)}\\,dx,\\quad v = {_latex(v)}$$")
    inner = sp.integrate(v*du, x)
    pasos.append(f"Calculamos $$\\int v\\,du = {_latex(inner)}$$")
    res = sp.simplify(u*v - inner)
    pasos.append(f"Resultado por partes: $$ {_latex(res)} + C $$")
    return res, pasos

def resolver_trig_substitution(expr):
    pasos = []
    pasos.append("Integral original:")
    pasos.append(f"$$ {_format_integral_latex(expr)} $$")
    # buscar sqrt patrones
    t = sp.symbols('t')
    a = sp.Wild('a', exclude=[x, t])
    # recorrer átomos
    for atom in expr.atoms(sp.Pow, sp.Function):
        base = None
        if isinstance(atom, sp.Pow) and atom.exp == sp.Rational(1,2):
            base = atom.base
        elif getattr(atom, 'func', None) == sp.sqrt:
            base = atom.args[0]
        if base is None:
            continue
        # intentar patrones: a^2 - x^2, x^2 + a^2, x^2 - a^2
        m1 = base.match(a**2 - x**2)
        m2 = base.match(x**2 + a**2)
        m3 = base.match(x**2 - a**2)
        try:
            if m1:
                a_val = sp.simplify(m1[a])
                pasos.append(f"Detected form $$\\sqrt{{a^2 - x^2}}$$ with $$a = {_latex(a_val)}$$.")
                pasos.append("Sustitución: $$x = a\\sin t$$, $$dx = a\\cos t\\,dt$$.")
                x_sub = a_val*sp.sin(t)
                dx_dt = sp.diff(x_sub, t)
                new_expr = sp.simplify(sp.simplify(expr.subs(x, x_sub)) * dx_dt)
                pasos.append(f"Transformación a variable t: $$ \\int {_latex(new_expr)}\\,dt $$")
                res_t = sp.integrate(new_expr, t)
                pasos.append(f"Integrando en t: $$ {_latex(res_t)} $$")
                pasos.append("Volvemos a x con $$t = \\arcsin(x/a)$$.")
                res_x = sp.simplify(res_t.subs(t, sp.asin(x/a_val)))
                pasos.append(f"Resultado en x: $$ {_latex(res_x)} + C $$")
                return res_x, pasos
            if m2:
                a_val = sp.simplify(m2[a])
                pasos.append(f"Detected form $$\\sqrt{{x^2 + a^2}}$$ with $$a = {_latex(a_val)}$$.")
                pasos.append("Sustitución: $$x = a\\tan t$$, $$dx = a\\sec^2 t\\,dt$$.")
                x_sub = a_val*sp.tan(t)
                dx_dt = sp.diff(x_sub, t)
                new_expr = sp.simplify(sp.simplify(expr.subs(x, x_sub)) * dx_dt)
                pasos.append(f"Transformación a t: $$ \\int {_latex(new_expr)}\\,dt $$")
                res_t = sp.integrate(new_expr, t)
                pasos.append(f"Integrando en t: $$ {_latex(res_t)} $$")
                pasos.append("Volver a x con $$t = \\arctan(x/a)$$.")
                res_x = sp.simplify(res_t.subs(t, sp.atan(x/a_val)))
                pasos.append(f"Resultado en x: $$ {_latex(res_x)} + C $$")
                return res_x, pasos
            if m3:
                a_val = sp.simplify(m3[a])
                pasos.append(f"Detected form $$\\sqrt{{x^2 - a^2}}$$ with $$a = {_latex(a_val)}$$.")
                pasos.append("Sustitución: $$x = a\\sec t$$, $$dx = a\\sec t\\tan t\\,dt$$.")
                x_sub = a_val*sp.sec(t)
                dx_dt = sp.diff(x_sub, t)
                new_expr = sp.simplify(sp.simplify(expr.subs(x, x_sub)) * dx_dt)
                pasos.append(f"Transformación a t: $$ \\int {_latex(new_expr)}\\,dt $$")
                res_t = sp.integrate(new_expr, t)
                pasos.append(f"Integrando en t: $$ {_latex(res_t)} $$")
                pasos.append("Volvemos a x con la inversa de la sustitución (expresa t en función de x).")
                # intentar sustitución de vuelta con acosh o asec si es posible; si no, fallback
                try:
                    inv = sp.acos(a_val/x)  # sometimes usable
                    res_x = sp.simplify(res_t.subs(t, inv))
                    pasos.append(f"Resultado en x: $$ {_latex(res_x)} + C $$")
                    return res_x, pasos
                except Exception:
                    pasos.append("No se obtuvo una expresión simple al volver a x. Se presenta resultado simbólico de SymPy.")
                    res_x = sp.simplify(sp.integrate(expr, x))
                    pasos.append(f"Resultado (SymPy): $$ {_latex(res_x)} + C $$")
                    return res_x, pasos
        except Exception:
            continue

    # si no se detectó patrón estándar
    pasos.append("No se detectó una forma estándar para sustitución trigonométrica.")
    res = sp.integrate(expr, x)
    pasos.append(f"Resultado (SymPy): $$ {_latex(res)} + C $$")
    return res, pasos

# ----------------- FUNCIÓN PRINCIPAL -----------------
def resolver_integral(expr_str):
    try:
        expr = sp.sympify(expr_str)
    except Exception as e:
        return {"error": f"Error al parsear la expresión: {e}"}

    metodo = identificar_metodo(expr)
    pasos = []
    resultado = None

    try:
        if metodo == "Regla de la potencia":
            resultado, pasos = resolver_potencia(expr)
        elif metodo == "Fracciones parciales":
            resultado, pasos = resolver_fracciones_parciales(expr)
        elif metodo == "Integración trigonométrica":
            resultado, pasos = resolver_trig(expr)
        elif metodo == "Integración por partes":
            resultado, pasos = resolver_partes(expr)
        elif metodo == "Sustitución trigonométrica":
            resultado, pasos = resolver_trig_substitution(expr)
        else:
            # fallback general
            pasos.append("Método mixto/fallback: se usa SymPy.integrate() y se explican pasos básicos.")
            pasos.append(f"Integral original: $$ {_format_integral_latex(expr)} $$")
            resultado = sp.integrate(expr, x)
            pasos.append(f"Resultado (SymPy): $$ {_latex(resultado)} + C $$")
    except Exception as e:
        try:
            resultado = sp.integrate(expr, x)
            pasos.append(f"Error en heurístico: {e}. Resultado por SymPy: $$ {_latex(resultado)} + C $$")
        except Exception as e2:
            return {"error": f"No se pudo integrar: {e2}"}

    try:
        resultado_s = sp.simplify(resultado)
    except Exception:
        resultado_s = resultado

    salida = {
        "expr_latex": _latex(expr),
        "metodo": metodo,
        "pasos": pasos,
        "resultado_latex": _latex(resultado_s) + " + C"
    }
    return salida
