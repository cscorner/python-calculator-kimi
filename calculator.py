import tkinter as tk
from tkinter import font


class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.geometry("360x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        # State
        self.current_expression = ""
        self.display_text = tk.StringVar(value="0")

        # Colors
        self.bg_color = "#1a1a2e"
        self.display_bg = "#16213e"
        self.btn_number_bg = "#0f3460"
        self.btn_number_fg = "#e94560"
        self.btn_operator_bg = "#e94560"
        self.btn_operator_fg = "#ffffff"
        self.btn_equal_bg = "#533483"
        self.btn_clear_bg = "#c0392b"
        self.btn_func_bg = "#2d4059"

        self._setup_styles()
        self._create_display()
        self._create_buttons()
        self._bind_keys()

    def _setup_styles(self):
        self.display_font = font.Font(family="Helvetica", size=36, weight="bold")
        self.btn_font = font.Font(family="Helvetica", size=18, weight="bold")
        self.btn_font_small = font.Font(family="Helvetica", size=14, weight="bold")

    def _create_display(self):
        display_frame = tk.Frame(self.root, bg=self.bg_color, padx=15, pady=15)
        display_frame.pack(fill=tk.BOTH, expand=False)

        display = tk.Entry(
            display_frame,
            textvariable=self.display_text,
            font=self.display_font,
            bg=self.display_bg,
            fg="#ffffff",
            bd=0,
            justify=tk.RIGHT,
            state="readonly",
            readonlybackground=self.display_bg,
        )
        display.pack(fill=tk.BOTH, expand=True, ipady=15)

    def _create_rounded_button(self, parent, text, bg, fg, command, font_to_use=None, rowspan=1, colspan=1):
        btn = tk.Button(
            parent,
            text=text,
            font=font_to_use or self.btn_font,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            bd=0,
            highlightthickness=0,
            command=command,
            cursor="hand2",
        )
        return btn

    def _create_buttons(self):
        buttons_frame = tk.Frame(self.root, bg=self.bg_color, padx=15, pady=10)
        buttons_frame.pack(fill=tk.BOTH, expand=True)

        # Button layout: (row, col, text, type, [rowspan, colspan])
        buttons = [
            (0, 0, "C", "clear"), (0, 1, "DEL", "func"), (0, 2, "%", "func"), (0, 3, "÷", "operator"),
            (1, 0, "7", "number"), (1, 1, "8", "number"), (1, 2, "9", "number"), (1, 3, "×", "operator"),
            (2, 0, "4", "number"), (2, 1, "5", "number"), (2, 2, "6", "number"), (2, 3, "-", "operator"),
            (3, 0, "1", "number"), (3, 1, "2", "number"), (3, 2, "3", "number"), (3, 3, "+", "operator"),
            (4, 0, "0", "number"), (4, 1, ".", "number"), (4, 2, "=", "equal", 1, 2),
        ]

        for btn_info in buttons:
            row, col, text, btn_type = btn_info[0], btn_info[1], btn_info[2], btn_info[3]
            rspan = btn_info[4] if len(btn_info) > 4 else 1
            cspan = btn_info[5] if len(btn_info) > 5 else 1

            if btn_type == "number":
                bg, fg = self.btn_number_bg, self.btn_number_fg
            elif btn_type == "operator":
                bg, fg = self.btn_operator_bg, self.btn_operator_fg
            elif btn_type == "equal":
                bg, fg = self.btn_equal_bg, "#ffffff"
            elif btn_type == "clear":
                bg, fg = self.btn_clear_bg, "#ffffff"
            else:
                bg, fg = self.btn_func_bg, "#ffffff"

            btn = self._create_rounded_button(
                buttons_frame, text, bg, fg,
                lambda t=text: self._on_button_click(t),
                font_to_use=self.btn_font_small if text in ("C", "DEL", "%") else self.btn_font
            )

            sticky = "nsew"
            padx, pady = 4, 4
            btn.grid(row=row, column=col, rowspan=rspan, columnspan=cspan,
                     sticky=sticky, padx=padx, pady=pady, ipadx=5, ipady=10)

        # Configure grid weights
        for i in range(5):
            buttons_frame.rowconfigure(i, weight=1)
        for i in range(4):
            buttons_frame.columnconfigure(i, weight=1)

    def _on_button_click(self, char):
        if char == "C":
            self.current_expression = ""
            self.display_text.set("0")
        elif char == "DEL":
            self.current_expression = self.current_expression[:-1]
            self.display_text.set(self.current_expression if self.current_expression else "0")
        elif char == "=":
            self._calculate()
        elif char == "%":
            self._percentage()
        else:
            # Replace display symbols with Python operators
            display_char = char
            if char == "×":
                char = "*"
            elif char == "÷":
                char = "/"

            # Prevent multiple decimals in same number
            if char == ".":
                parts = self.current_expression.replace("+", "|").replace("-", "|").replace("*", "|").replace("/", "|").split("|")
                if "." in parts[-1]:
                    return

            # Prevent multiple operators in a row
            if char in "+-*/":
                if self.current_expression and self.current_expression[-1] in "+-*/":
                    self.current_expression = self.current_expression[:-1] + char
                else:
                    self.current_expression += char
            else:
                self.current_expression += char

            self.display_text.set(self.current_expression)

    def _calculate(self):
        if not self.current_expression:
            return
        try:
            # Safe evaluation - only allow numbers and operators
            result = eval(self.current_expression)
            # Format result
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)
            self.display_text.set(str(result))
            self.current_expression = str(result)
        except ZeroDivisionError:
            self.display_text.set("Error: ÷0")
            self.current_expression = ""
        except Exception:
            self.display_text.set("Error")
            self.current_expression = ""

    def _percentage(self):
        if not self.current_expression:
            return
        try:
            result = eval(self.current_expression) / 100
            self.display_text.set(str(result))
            self.current_expression = str(result)
        except Exception:
            self.display_text.set("Error")
            self.current_expression = ""

    def _bind_keys(self):
        key_map = {
            "Return": "=",
            "KP_Enter": "=",
            "BackSpace": "DEL",
            "Delete": "C",
            "Escape": "C",
            "KP_Add": "+",
            "KP_Subtract": "-",
            "KP_Multiply": "×",
            "KP_Divide": "÷",
            "KP_Decimal": ".",
            "period": ".",
        }

        for i in range(10):
            key_map[str(i)] = str(i)
            key_map[f"KP_{i}"] = str(i)

        key_map["plus"] = "+"
        key_map["minus"] = "-"
        key_map["asterisk"] = "×"
        key_map["slash"] = "÷"
        key_map["percent"] = "%"

        def on_key(event):
            key = event.keysym
            if key in key_map:
                self._on_button_click(key_map[key])
            elif key in "+-*/":
                self._on_button_click(key)
            elif key == "c" or key == "C":
                self._on_button_click("C")

        self.root.bind("<Key>", on_key)


def main():
    root = tk.Tk()
    calc = Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
