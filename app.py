import tkinter as tk
from rupy_pkg import RobotWorld, translate_rupy_to_python

def main():
    root = tk.Tk()
    root.title("RuPy 1.1 (модульная сборка)")
    root.geometry("600x300")
    lbl = tk.Label(root, text="Модули rupy_pkg готовы. Запускай RuPy.pyw для полного UI.", padx=20, pady=20)
    lbl.pack()
    _ = RobotWorld(0)
    _ = translate_rupy_to_python('напечатай("67")')
    root.mainloop()

if __name__ == "__main__":
    main()
