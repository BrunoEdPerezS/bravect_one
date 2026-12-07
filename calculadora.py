"""
Calculadora científica con interfaz gráfica (Tkinter).

Solo usa la librería estándar de Python. Para ejecutar:

    python calculadora.py
"""

import ast
import math
import operator
import tkinter as tk


# ---------------------------------------------------------------------------
# Evaluación segura de expresiones (sin usar eval)
# ---------------------------------------------------------------------------

class ErrorCalculo(Exception):
    """Error controlado al evaluar una expresión."""


BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

CONSTANTES = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}


def _factorial(x):
    """Factorial con validaciones (acepta números enteros no negativos)."""
    if x != int(x):
        raise ValueError("El factorial necesita un entero")
    if x < 0:
        raise ValueError("El factorial no admite negativos")
    return math.factorial(int(x))


# ---------------------------------------------------------------------------
# Interfaz gráfica
# ---------------------------------------------------------------------------

class Calculadora:
    # Paleta de colores (tema oscuro)
    BG = "#1e1e2e"
    PANEL = "#11111b"
    NUM_BG = "#313244"
    NUM_FG = "#cdd6f4"
    OP_BG = "#fab387"
    OP_FG = "#1e1e2e"
    FUNC_BG = "#45475a"
    FUNC_FG = "#cdd6f4"
    CLEAR_BG = "#f38ba8"
    CLEAR_FG = "#1e1e2e"
    EQ_BG = "#a6e3a1"
    EQ_FG = "#1e1e2e"
    EXPR_FG = "#cdd6f4"
    RESULT_FG = "#a6e3a1"
    TITLE_FG = "#cdd6f4"

    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora Científica")
        self.root.configure(bg=self.BG)
        self.root.geometry("380x620")
        self.root.minsize(340, 560)

        # Estado
        self.expresion = ""
        self.modo = "DEG"  # DEG o RAD

        self.expr_var = tk.StringVar(value="")
        self.result_var = tk.StringVar(value="")
        self.modo_var = tk.StringVar(value=self.modo)

        self._construir_ui()
        self.root.bind("<KeyPress>", self._on_key)
        self.actualizar()

    # -- Construcción de la interfaz ----------------------------------------

    def _construir_ui(self):
        # Cabecera con el título y el botón DEG/RAD
        cabecera = tk.Frame(self.root, bg=self.BG)
        cabecera.pack(fill="x", padx=12, pady=(12, 4))

        titulo = tk.Label(
            cabecera,
            text="Calculadora Científica",
            bg=self.BG,
            fg=self.TITLE_FG,
            font=("Segoe UI", 12, "bold"),
        )
        titulo.pack(side="left")

        self.boton_modo = tk.Button(
            cabecera,
            textvariable=self.modo_var,
            command=self.toggle_modo,
            bg=self.FUNC_BG,
            fg=self.FUNC_FG,
            activebackground=self.FUNC_BG,
            activeforeground=self.FUNC_FG,
            relief="flat",
            bd=0,
            padx=12,
            pady=4,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.boton_modo.pack(side="right")

        # Pantalla
        pantalla = tk.Frame(self.root, bg=self.PANEL)
        pantalla.pack(fill="x", padx=12, pady=6)

        self.entrada = tk.Entry(
            pantalla,
            textvariable=self.expr_var,
            state="readonly",
            readonlybackground=self.PANEL,
            fg=self.EXPR_FG,
            justify="right",
            relief="flat",
            bd=0,
            font=("Consolas", 26),
            takefocus=0,
        )
        self.entrada.pack(fill="x", padx=10, pady=(12, 0))

        self.resultado_label = tk.Label(
            pantalla,
            textvariable=self.result_var,
            bg=self.PANEL,
            fg=self.RESULT_FG,
            anchor="e",
            font=("Segoe UI", 14),
        )
        self.resultado_label.pack(fill="x", padx=12, pady=(2, 10))

        # Teclado de botones
        teclado = tk.Frame(self.root, bg=self.BG)
        teclado.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        for col in range(4):
            teclado.columnconfigure(col, weight=1)
        for fila in range(9):
            teclado.rowconfigure(fila, weight=1)

        def ins(token):
            return lambda: self.insertar(token)

        filas = [
            [
                ("C", self.limpiar, "clear", 1),
                ("\u232b", self.borrar, "clear", 1),
                ("(", ins("("), "func", 1),
                (")", ins(")"), "func", 1),
            ],
            [
                ("sin", ins("sin("), "func", 1),
                ("cos", ins("cos("), "func", 1),
                ("tan", ins("tan("), "func", 1),
                ("\u221a", ins("\u221a("), "func", 1),
            ],
            [
                ("ln", ins("ln("), "func", 1),
                ("log", ins("log("), "func", 1),
                ("x\u00b2", ins("^2"), "func", 1),
                ("x\u02b8", ins("^"), "func", 1),
            ],
            [
                ("\u03c0", ins("\u03c0"), "func", 1),
                ("e", ins("e"), "func", 1),
                ("n!", ins("fact("), "func", 1),
                ("1/x", ins("inv("), "func", 1),
            ],
            [
                ("7", ins("7"), "num", 1),
                ("8", ins("8"), "num", 1),
                ("9", ins("9"), "num", 1),
                ("\u00f7", ins("\u00f7"), "op", 1),
            ],
            [
                ("4", ins("4"), "num", 1),
                ("5", ins("5"), "num", 1),
                ("6", ins("6"), "num", 1),
                ("\u00d7", ins("\u00d7"), "op", 1),
            ],
            [
                ("1", ins("1"), "num", 1),
                ("2", ins("2"), "num", 1),
                ("3", ins("3"), "num", 1),
                ("\u2212", ins("\u2212"), "op", 1),
            ],
            [
                ("\u00b1", self.cambiar_signo, "func", 1),
                ("0", ins("0"), "num", 1),
                (".", ins("."), "num", 1),
                ("+", ins("+"), "op", 1),
            ],
            [
                ("%", ins("/100"), "func", 1),
                ("=", self.resultado, "eq", 3),
            ],
        ]

        estilos = {
            "num": (self.NUM_BG, self.NUM_FG),
            "op": (self.OP_BG, self.OP_FG),
            "func": (self.FUNC_BG, self.FUNC_FG),
            "clear": (self.CLEAR_BG, self.CLEAR_FG),
            "eq": (self.EQ_BG, self.EQ_FG),
        }

        for r, fila in enumerate(filas):
            col = 0
            for texto, comando, estilo, colspan in fila:
                bg, fg = estilos[estilo]
                boton = tk.Button(
                    teclado,
                    text=texto,
                    command=comando,
                    bg=bg,
                    fg=fg,
                    activebackground=bg,
                    activeforeground=fg,
                    relief="flat",
                    bd=0,
                    font=("Segoe UI", 15, "bold"),
                    cursor="hand2",
                )
                boton.grid(
                    row=r,
                    column=col,
                    columnspan=colspan,
                    sticky="nsew",
                    padx=3,
                    pady=3,
                )
                col += colspan

    # -- Lógica de la calculadora -------------------------------------------

    def insertar(self, token):
        self.expresion += token
        self.actualizar()

    def limpiar(self):
        self.expresion = ""
        self.actualizar()

    def borrar(self):
        self.expresion = self.expresion[:-1]
        self.actualizar()

    def cambiar_signo(self):
        if not self.expresion:
            return
        if self.expresion.startswith("-(") and self.expresion.endswith(")"):
            self.expresion = self.expresion[2:-1]
        elif self.expresion.startswith("-"):
            self.expresion = self.expresion[1:]
        else:
            self.expresion = "-(" + self.expresion + ")"
        self.actualizar()

    def toggle_modo(self):
        self.modo = "RAD" if self.modo == "DEG" else "DEG"
        self.modo_var.set(self.modo)
        self.actualizar()

    def actualizar(self):
        """Actualiza la pantalla y muestra una vista previa del resultado."""
        self.expr_var.set(self.expresion)
        if not self.expresion.strip():
            self.result_var.set("")
            return
        try:
            valor = self.evaluar(self.expresion)
            self.result_var.set(self._formatear(valor))
        except Exception:
            # Durante la escritura, los errores no se muestran.
            self.result_var.set("")

    def resultado(self):
        if not self.expresion.strip():
            return
        try:
            valor = self.evaluar(self.expresion)
            texto = self._formatear(valor)
        except Exception as exc:  # noqa: BLE001 - se traduce a mensaje amigable
            self.result_var.set(self._mensaje_error(exc))
            return
        self.expresion = texto
        self.expr_var.set(texto)
        self.result_var.set(texto)

    # -- Evaluador ----------------------------------------------------------

    def _normalizar(self, texto):
        reemplazos = {
            "\u03c0": "pi",   # π
            "\u00d7": "*",    # ×
            "\u00f7": "/",    # ÷
            "\u2212": "-",    # −
            "^": "**",
            "\u221a": "sqrt",  # √
            ",": ".",
        }
        for viejo, nuevo in reemplazos.items():
            texto = texto.replace(viejo, nuevo)
        return texto

    def _funciones(self):
        if self.modo == "DEG":
            a_rad = math.radians
        else:
            a_rad = lambda x: x  # noqa: E731 - conversión identidad

        def trig(func):
            return lambda x: func(a_rad(x))

        return {
            "sqrt": math.sqrt,
            "sin": trig(math.sin),
            "cos": trig(math.cos),
            "tan": trig(math.tan),
            "ln": math.log,
            "log": math.log10,
            "exp": math.exp,
            "fact": _factorial,
            "inv": lambda x: 1.0 / x,
            "abs": abs,
        }

    def evaluar(self, expresion):
        normalizada = self._normalizar(expresion)
        try:
            arbol = ast.parse(normalizada, mode="eval")
        except SyntaxError:
            raise ErrorCalculo("Expresión incompleta")
        return self._eval_nodo(arbol.body, self._funciones())

    def _eval_nodo(self, nodo, funciones):
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
            return nodo.value

        if isinstance(nodo, ast.BinOp) and type(nodo.op) in BIN_OPS:
            izquierda = self._eval_nodo(nodo.left, funciones)
            derecha = self._eval_nodo(nodo.right, funciones)
            if isinstance(nodo.op, ast.Pow):
                if (
                    isinstance(izquierda, (int, float))
                    and isinstance(derecha, (int, float))
                    and abs(derecha) > 1000
                    and abs(izquierda) > 1
                ):
                    raise ErrorCalculo("Resultado demasiado grande")
            try:
                return BIN_OPS[type(nodo.op)](izquierda, derecha)
            except ZeroDivisionError:
                raise ErrorCalculo("División por cero")
            except OverflowError:
                raise ErrorCalculo("Resultado demasiado grande")

        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in UNARY_OPS:
            return UNARY_OPS[type(nodo.op)](self._eval_nodo(nodo.operand, funciones))

        if isinstance(nodo, ast.Name):
            if nodo.id in CONSTANTES:
                return CONSTANTES[nodo.id]
            raise ErrorCalculo("Símbolo no permitido")

        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
            nombre = nodo.func.id
            if nombre not in funciones:
                raise ErrorCalculo("Función no permitida")
            if nodo.keywords:
                raise ErrorCalculo("Argumentos no permitidos")
            argumentos = [self._eval_nodo(a, funciones) for a in nodo.args]
            try:
                return funciones[nombre](*argumentos)
            except ZeroDivisionError:
                raise ErrorCalculo("División por cero")
            except (ValueError, OverflowError):
                raise ErrorCalculo("Error matemático")

        raise ErrorCalculo("Expresión no válida")

    # -- Utilidades ---------------------------------------------------------

    def _formatear(self, valor):
        if isinstance(valor, bool):
            return str(valor)
        if isinstance(valor, int):
            return str(valor)
        if isinstance(valor, float):
            if math.isfinite(valor) and valor.is_integer() and abs(valor) < 1e15:
                return str(int(valor))
            return f"{valor:.12g}"
        return str(valor)

    def _mensaje_error(self, exc):
        if isinstance(exc, ErrorCalculo):
            return f"Error: {exc}"
        if isinstance(exc, ZeroDivisionError):
            return "Error: división por cero"
        if isinstance(exc, (ValueError, OverflowError)):
            return "Error matemático"
        if isinstance(exc, SyntaxError):
            return "Error: expresión incompleta"
        return "Error"

    # -- Teclado físico -----------------------------------------------------

    def _on_key(self, event):
        if event.state & 0x4:  # Ignorar combinaciones con Ctrl
            return None

        tecla = event.keysym
        caracter = event.char

        if tecla == "Return" or caracter == "=":
            self.resultado()
        elif tecla == "Escape":
            self.limpiar()
        elif tecla == "BackSpace":
            self.borrar()
        elif caracter in "0123456789.+-*/()":
            self.insertar(caracter)
        elif caracter in "xX":
            self.insertar("\u00d7")
        elif caracter == "^":
            self.insertar("^")
        else:
            return None
        return "break"


def main():
    root = tk.Tk()
    Calculadora(root)
    root.mainloop()


if __name__ == "__main__":
    main()
