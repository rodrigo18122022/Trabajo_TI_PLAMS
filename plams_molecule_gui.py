import math
import os
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

try:
    from PIL import Image, ImageDraw
except ModuleNotFoundError:
    Image = None

try:
    from scm.plams import Molecule, Atom, Bond
except ModuleNotFoundError:
    Molecule = None
    Atom = None
    Bond = None


ATOMIC_WEIGHTS = {
    "H": 1.008,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "F": 18.998,
    "Cl": 35.45,
}

EXPORT_SCALE = 2

ATOM_COLORS = {
    "H": "#f8fafc",
    "C": "#334155",
    "N": "#2563eb",
    "O": "#dc2626",
    "F": "#16a34a",
    "Cl": "#22c55e",
}

TEXT_COLORS = {
    "H": "#0f172a",
    "C": "#ffffff",
    "N": "#ffffff",
    "O": "#ffffff",
    "F": "#ffffff",
    "Cl": "#0f172a",
}

MOLECULE_DESCRIPTIONS = {
    "Agua": "Molécula polar simple formada por oxígeno e hidrógeno.",
    "Metano": "Hidrocarburo simple con un carbono central y cuatro hidrógenos.",
    "Dióxido de carbono": "Molécula lineal con dos enlaces dobles carbono-oxígeno.",
    "Amoniaco": "Compuesto nitrogenado con tres enlaces N-H.",
    "Etanol": "Alcohol orgánico usado comúnmente como solvente y combustible.",
    "Benceno": "Anillo aromático de seis carbonos con enlaces alternados.",
    "Metanol": "Alcohol simple formado por un grupo metilo y un grupo hidroxilo.",
    "Eteno": "Alqueno simple con doble enlace carbono-carbono.",
    "Etino": "Alquino simple con triple enlace carbono-carbono representado en 2D.",
    "Formaldehído": "Molécula orgánica pequeña con un grupo carbonilo.",
    "Peróxido de hidrógeno": "Molécula con enlace oxígeno-oxígeno y dos hidrógenos.",
    "Ácido clorhídrico": "Molécula diatómica formada por hidrógeno y cloro.",
    "Oxígeno molecular": "Molécula diatómica con doble enlace entre oxígenos.",
    "Nitrógeno molecular": "Molécula diatómica con triple enlace entre nitrógenos.",
    "Hidrógeno molecular": "Molécula diatómica formada por dos átomos de hidrógeno.",
    "Flúor molecular": "Molécula diatómica formada por dos átomos de flúor.",
    "Cloro molecular": "Molécula diatómica formada por dos átomos de cloro.",
    "Monóxido de carbono": "Molécula lineal formada por carbono y oxígeno.",
    "Cianuro de hidrógeno": "Molécula lineal con enlace triple carbono-nitrógeno.",
    "Propano": "Hidrocarburo orgánico de tres carbonos.",
    "Acetona": "Compuesto orgánico con grupo carbonilo central.",
    "Ácido acético": "Ácido orgánico simple presente en el vinagre.",
}

MOLECULE_CATEGORIES = {
    "Agua": "Inorgánica",
    "Metano": "Orgánica",
    "Dióxido de carbono": "Inorgánica",
    "Amoniaco": "Inorgánica",
    "Etanol": "Orgánica",
    "Benceno": "Orgánica",
    "Metanol": "Orgánica",
    "Eteno": "Orgánica",
    "Etino": "Orgánica",
    "Formaldehído": "Orgánica",
    "Peróxido de hidrógeno": "Inorgánica",
    "Ácido clorhídrico": "Inorgánica",
    "Oxígeno molecular": "Diatómica",
    "Nitrógeno molecular": "Diatómica",
    "Hidrógeno molecular": "Diatómica",
    "Flúor molecular": "Diatómica",
    "Cloro molecular": "Diatómica",
    "Monóxido de carbono": "Inorgánica",
    "Cianuro de hidrógeno": "Inorgánica",
    "Propano": "Orgánica",
    "Acetona": "Orgánica",
    "Ácido acético": "Orgánica",
}

CATEGORY_ORDER = ["Todas", "Orgánica", "Inorgánica", "Diatómica"]


class MoleculeFactory:
    """Crea moléculas simples usando objetos de PLAMS."""

    @staticmethod
    def create_atom(symbol, x, y, z=0.0):
        return Atom(symbol=symbol, coords=(x, y, z))

    @staticmethod
    def add_bond(molecule, atom1, atom2, order=1):
        molecule.add_bond(Bond(atom1, atom2, order=order))

    @staticmethod
    def water():
        mol = Molecule()
        o = MoleculeFactory.create_atom("O", 0.0, 0.0)
        h1 = MoleculeFactory.create_atom("H", -0.75, -0.55)
        h2 = MoleculeFactory.create_atom("H", 0.75, -0.55)
        for atom in [o, h1, h2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, o, h1)
        MoleculeFactory.add_bond(mol, o, h2)
        return mol

    @staticmethod
    def methane():
        mol = Molecule()
        c = MoleculeFactory.create_atom("C", 0.0, 0.0)
        hydrogens = [
            MoleculeFactory.create_atom("H", 0.0, 1.15),
            MoleculeFactory.create_atom("H", 1.05, -0.35),
            MoleculeFactory.create_atom("H", -1.05, -0.35),
            MoleculeFactory.create_atom("H", 0.0, -1.15),
        ]
        for atom in [c] + hydrogens:
            mol.add_atom(atom)
        for h in hydrogens:
            MoleculeFactory.add_bond(mol, c, h)
        return mol

    @staticmethod
    def carbon_dioxide():
        mol = Molecule()
        o1 = MoleculeFactory.create_atom("O", -1.2, 0.0)
        c = MoleculeFactory.create_atom("C", 0.0, 0.0)
        o2 = MoleculeFactory.create_atom("O", 1.2, 0.0)
        for atom in [o1, c, o2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, o1, c, order=2)
        MoleculeFactory.add_bond(mol, c, o2, order=2)
        return mol

    @staticmethod
    def ammonia():
        mol = Molecule()
        n = MoleculeFactory.create_atom("N", 0.0, 0.0)
        hydrogens = [
            MoleculeFactory.create_atom("H", 0.0, 1.05),
            MoleculeFactory.create_atom("H", -0.9, -0.55),
            MoleculeFactory.create_atom("H", 0.9, -0.55),
        ]
        for atom in [n] + hydrogens:
            mol.add_atom(atom)
        for h in hydrogens:
            MoleculeFactory.add_bond(mol, n, h)
        return mol

    @staticmethod
    def ethanol():
        mol = Molecule()
        c1 = MoleculeFactory.create_atom("C", -1.2, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.0, 0.0)
        o = MoleculeFactory.create_atom("O", 1.2, 0.0)
        h_o = MoleculeFactory.create_atom("H", 1.95, 0.55)
        h_atoms = [
            MoleculeFactory.create_atom("H", -1.75, 0.9),
            MoleculeFactory.create_atom("H", -1.75, -0.9),
            MoleculeFactory.create_atom("H", -1.75, 0.0),
            MoleculeFactory.create_atom("H", 0.0, 1.0),
            MoleculeFactory.create_atom("H", 0.0, -1.0),
        ]
        for atom in [c1, c2, o, h_o] + h_atoms:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c1, c2)
        MoleculeFactory.add_bond(mol, c2, o)
        MoleculeFactory.add_bond(mol, o, h_o)
        for h in h_atoms[:3]:
            MoleculeFactory.add_bond(mol, c1, h)
        for h in h_atoms[3:]:
            MoleculeFactory.add_bond(mol, c2, h)
        return mol

    @staticmethod
    def benzene():
        mol = Molecule()
        carbons = []
        hydrogens = []
        for i in range(6):
            angle = 2 * math.pi * i / 6
            carbons.append(MoleculeFactory.create_atom("C", math.cos(angle), math.sin(angle)))
            hydrogens.append(MoleculeFactory.create_atom("H", 1.55 * math.cos(angle), 1.55 * math.sin(angle)))
        for atom in carbons + hydrogens:
            mol.add_atom(atom)
        for i in range(6):
            order = 2 if i % 2 == 0 else 1
            MoleculeFactory.add_bond(mol, carbons[i], carbons[(i + 1) % 6], order=order)
            MoleculeFactory.add_bond(mol, carbons[i], hydrogens[i])
        return mol

    @staticmethod
    def methanol():
        mol = Molecule()
        c = MoleculeFactory.create_atom("C", -0.65, 0.0)
        o = MoleculeFactory.create_atom("O", 0.75, 0.0)
        h_o = MoleculeFactory.create_atom("H", 1.45, 0.55)
        hydrogens = [
            MoleculeFactory.create_atom("H", -1.2, 0.9),
            MoleculeFactory.create_atom("H", -1.2, -0.9),
            MoleculeFactory.create_atom("H", -1.35, 0.0),
        ]
        for atom in [c, o, h_o] + hydrogens:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c, o)
        MoleculeFactory.add_bond(mol, o, h_o)
        for h in hydrogens:
            MoleculeFactory.add_bond(mol, c, h)
        return mol

    @staticmethod
    def ethene():
        mol = Molecule()
        c1 = MoleculeFactory.create_atom("C", -0.65, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.65, 0.0)
        h_atoms = [
            MoleculeFactory.create_atom("H", -1.25, 0.75),
            MoleculeFactory.create_atom("H", -1.25, -0.75),
            MoleculeFactory.create_atom("H", 1.25, 0.75),
            MoleculeFactory.create_atom("H", 1.25, -0.75),
        ]
        for atom in [c1, c2] + h_atoms:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c1, c2, order=2)
        MoleculeFactory.add_bond(mol, c1, h_atoms[0])
        MoleculeFactory.add_bond(mol, c1, h_atoms[1])
        MoleculeFactory.add_bond(mol, c2, h_atoms[2])
        MoleculeFactory.add_bond(mol, c2, h_atoms[3])
        return mol

    @staticmethod
    def ethyne():
        mol = Molecule()
        h1 = MoleculeFactory.create_atom("H", -1.65, 0.0)
        c1 = MoleculeFactory.create_atom("C", -0.55, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.55, 0.0)
        h2 = MoleculeFactory.create_atom("H", 1.65, 0.0)
        for atom in [h1, c1, c2, h2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, h1, c1)
        MoleculeFactory.add_bond(mol, c1, c2, order=3)
        MoleculeFactory.add_bond(mol, c2, h2)
        return mol

    @staticmethod
    def formaldehyde():
        mol = Molecule()
        c = MoleculeFactory.create_atom("C", 0.0, 0.0)
        o = MoleculeFactory.create_atom("O", 1.2, 0.0)
        h1 = MoleculeFactory.create_atom("H", -0.7, 0.75)
        h2 = MoleculeFactory.create_atom("H", -0.7, -0.75)
        for atom in [c, o, h1, h2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c, o, order=2)
        MoleculeFactory.add_bond(mol, c, h1)
        MoleculeFactory.add_bond(mol, c, h2)
        return mol

    @staticmethod
    def hydrogen_peroxide():
        mol = Molecule()
        h1 = MoleculeFactory.create_atom("H", -1.45, 0.45)
        o1 = MoleculeFactory.create_atom("O", -0.65, 0.0)
        o2 = MoleculeFactory.create_atom("O", 0.65, 0.0)
        h2 = MoleculeFactory.create_atom("H", 1.45, -0.45)
        for atom in [h1, o1, o2, h2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, h1, o1)
        MoleculeFactory.add_bond(mol, o1, o2)
        MoleculeFactory.add_bond(mol, o2, h2)
        return mol

    @staticmethod
    def hydrochloric_acid():
        mol = Molecule()
        h = MoleculeFactory.create_atom("H", -0.6, 0.0)
        cl = MoleculeFactory.create_atom("Cl", 0.6, 0.0)
        for atom in [h, cl]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, h, cl)
        return mol

    @staticmethod
    def oxygen():
        mol = Molecule()
        o1 = MoleculeFactory.create_atom("O", -0.6, 0.0)
        o2 = MoleculeFactory.create_atom("O", 0.6, 0.0)
        for atom in [o1, o2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, o1, o2, order=2)
        return mol

    @staticmethod
    def nitrogen():
        mol = Molecule()
        n1 = MoleculeFactory.create_atom("N", -0.6, 0.0)
        n2 = MoleculeFactory.create_atom("N", 0.6, 0.0)
        for atom in [n1, n2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, n1, n2, order=3)
        return mol

    @staticmethod
    def hydrogen():
        mol = Molecule()
        h1 = MoleculeFactory.create_atom("H", -0.55, 0.0)
        h2 = MoleculeFactory.create_atom("H", 0.55, 0.0)
        for atom in [h1, h2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, h1, h2)
        return mol

    @staticmethod
    def fluorine():
        mol = Molecule()
        f1 = MoleculeFactory.create_atom("F", -0.65, 0.0)
        f2 = MoleculeFactory.create_atom("F", 0.65, 0.0)
        for atom in [f1, f2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, f1, f2)
        return mol

    @staticmethod
    def chlorine():
        mol = Molecule()
        cl1 = MoleculeFactory.create_atom("Cl", -0.75, 0.0)
        cl2 = MoleculeFactory.create_atom("Cl", 0.75, 0.0)
        for atom in [cl1, cl2]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, cl1, cl2)
        return mol

    @staticmethod
    def carbon_monoxide():
        mol = Molecule()
        c = MoleculeFactory.create_atom("C", -0.6, 0.0)
        o = MoleculeFactory.create_atom("O", 0.6, 0.0)
        for atom in [c, o]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c, o, order=3)
        return mol

    @staticmethod
    def hydrogen_cyanide():
        mol = Molecule()
        h = MoleculeFactory.create_atom("H", -1.5, 0.0)
        c = MoleculeFactory.create_atom("C", -0.45, 0.0)
        n = MoleculeFactory.create_atom("N", 0.75, 0.0)
        for atom in [h, c, n]:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, h, c)
        MoleculeFactory.add_bond(mol, c, n, order=3)
        return mol

    @staticmethod
    def propane():
        mol = Molecule()
        c1 = MoleculeFactory.create_atom("C", -1.2, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.0, 0.0)
        c3 = MoleculeFactory.create_atom("C", 1.2, 0.0)
        hydrogens = [
            MoleculeFactory.create_atom("H", -1.75, 0.85),
            MoleculeFactory.create_atom("H", -1.75, -0.85),
            MoleculeFactory.create_atom("H", -1.85, 0.0),
            MoleculeFactory.create_atom("H", 0.0, 0.95),
            MoleculeFactory.create_atom("H", 0.0, -0.95),
            MoleculeFactory.create_atom("H", 1.75, 0.85),
            MoleculeFactory.create_atom("H", 1.75, -0.85),
            MoleculeFactory.create_atom("H", 1.85, 0.0),
        ]
        for atom in [c1, c2, c3] + hydrogens:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c1, c2)
        MoleculeFactory.add_bond(mol, c2, c3)
        for h in hydrogens[:3]:
            MoleculeFactory.add_bond(mol, c1, h)
        for h in hydrogens[3:5]:
            MoleculeFactory.add_bond(mol, c2, h)
        for h in hydrogens[5:]:
            MoleculeFactory.add_bond(mol, c3, h)
        return mol

    @staticmethod
    def acetone():
        mol = Molecule()
        c1 = MoleculeFactory.create_atom("C", -1.25, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.0, 0.0)
        c3 = MoleculeFactory.create_atom("C", 1.25, 0.0)
        o = MoleculeFactory.create_atom("O", 0.0, 1.15)
        hydrogens = [
            MoleculeFactory.create_atom("H", -1.8, 0.85),
            MoleculeFactory.create_atom("H", -1.8, -0.85),
            MoleculeFactory.create_atom("H", -1.9, 0.0),
            MoleculeFactory.create_atom("H", 1.8, 0.85),
            MoleculeFactory.create_atom("H", 1.8, -0.85),
            MoleculeFactory.create_atom("H", 1.9, 0.0),
        ]
        for atom in [c1, c2, c3, o] + hydrogens:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c1, c2)
        MoleculeFactory.add_bond(mol, c2, c3)
        MoleculeFactory.add_bond(mol, c2, o, order=2)
        for h in hydrogens[:3]:
            MoleculeFactory.add_bond(mol, c1, h)
        for h in hydrogens[3:]:
            MoleculeFactory.add_bond(mol, c3, h)
        return mol

    @staticmethod
    def acetic_acid():
        mol = Molecule()
        c1 = MoleculeFactory.create_atom("C", -1.1, 0.0)
        c2 = MoleculeFactory.create_atom("C", 0.1, 0.0)
        o1 = MoleculeFactory.create_atom("O", 0.75, 0.9)
        o2 = MoleculeFactory.create_atom("O", 0.9, -0.65)
        h_o = MoleculeFactory.create_atom("H", 1.6, -0.3)
        h_atoms = [
            MoleculeFactory.create_atom("H", -1.65, 0.85),
            MoleculeFactory.create_atom("H", -1.65, -0.85),
            MoleculeFactory.create_atom("H", -1.8, 0.0),
        ]
        for atom in [c1, c2, o1, o2, h_o] + h_atoms:
            mol.add_atom(atom)
        MoleculeFactory.add_bond(mol, c1, c2)
        MoleculeFactory.add_bond(mol, c2, o1, order=2)
        MoleculeFactory.add_bond(mol, c2, o2)
        MoleculeFactory.add_bond(mol, o2, h_o)
        for h in h_atoms:
            MoleculeFactory.add_bond(mol, c1, h)
        return mol


class MoleculeAnalyzer:
    """Obtiene datos básicos de una molécula PLAMS."""

    @staticmethod
    def atom_counts(molecule):
        counts = {}
        for atom in molecule:
            counts[atom.symbol] = counts.get(atom.symbol, 0) + 1
        return counts

    @staticmethod
    def formula(molecule):
        counts = MoleculeAnalyzer.atom_counts(molecule)
        ordered_symbols = []
        if "C" in counts:
            ordered_symbols.append("C")
        if "H" in counts:
            ordered_symbols.append("H")
        for symbol in sorted(counts.keys()):
            if symbol not in ordered_symbols:
                ordered_symbols.append(symbol)

        formula_parts = []
        for symbol in ordered_symbols:
            number = counts[symbol]
            formula_parts.append(symbol if number == 1 else f"{symbol}{number}")
        return "".join(formula_parts)

    @staticmethod
    def molecular_weight(molecule):
        return sum(ATOMIC_WEIGHTS.get(atom.symbol, 0.0) for atom in molecule)

    @staticmethod
    def center_of_geometry(molecule):
        atoms = list(molecule)
        if not atoms:
            return (0.0, 0.0, 0.0)
        x = sum(atom.coords[0] for atom in atoms) / len(atoms)
        y = sum(atom.coords[1] for atom in atoms) / len(atoms)
        z = sum(atom.coords[2] for atom in atoms) / len(atoms)
        return (x, y, z)

    @staticmethod
    def bond_count(molecule):
        return len(molecule.bonds)

    @staticmethod
    def bond_type_summary(molecule):
        summary = {1: 0, 2: 0, 3: 0}
        for bond in molecule.bonds:
            summary[int(bond.order)] = summary.get(int(bond.order), 0) + 1
        return summary


class MoleculeCard(tk.Frame):
    """Tarjeta visual para seleccionar moléculas."""

    def __init__(self, parent, app, name):
        super().__init__(parent, bg="#f8fafc", highlightbackground="#dbe3ef", highlightthickness=1, bd=0)
        self.app = app
        self.name = name
        self.formula = ""
        self.category = MOLECULE_CATEGORIES.get(name, "General")
        self.configure(cursor="hand2")
        self.build_card()
        self.bind_all_widgets()

    def build_card(self):
        self.inner = tk.Frame(self, bg="#f8fafc", padx=10, pady=8)
        self.inner.pack(fill=tk.BOTH, expand=True)

        top = tk.Frame(self.inner, bg="#f8fafc")
        top.pack(fill=tk.X)

        self.icon = tk.Canvas(top, width=52, height=52, bg="#f8fafc", highlightthickness=0)
        self.icon.pack(side=tk.LEFT, padx=(0, 12))
        self.draw_icon()

        text_area = tk.Frame(top, bg="#f8fafc")
        text_area.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.name_label = tk.Label(
            text_area,
            text=self.name,
            bg="#f8fafc",
            fg="#0f172a",
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        )
        self.name_label.pack(fill=tk.X)

        formula = self.get_formula_preview()
        self.formula_label = tk.Label(
            text_area,
            text=f"{formula} · {self.category}",
            bg="#f8fafc",
            fg="#64748b",
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.formula_label.pack(fill=tk.X, pady=(1, 0))

    def draw_icon(self):
        self.icon.delete("all")
        category = self.category

        if category == "Orgánica":
            # Icono tipo anillo/cadena: más centrado y con margen para que no se corte.
            points = [(12, 28), (19, 16), (33, 16), (40, 28), (33, 40), (19, 40)]
            for i in range(len(points)):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % len(points)]
                self.icon.create_line(x1, y1, x2, y2, fill="#64748b", width=3, capstyle=tk.ROUND)
            for x, y in points:
                self.icon.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#334155", outline="#1e293b")

        elif category == "Diatómica":
            # Icono de dos átomos unidos, centrado dentro del espacio disponible.
            self.icon.create_line(16, 26, 36, 26, fill="#64748b", width=4, capstyle=tk.ROUND)
            self.icon.create_oval(8, 18, 24, 34, fill="#2563eb", outline="#1d4ed8", width=2)
            self.icon.create_oval(28, 18, 44, 34, fill="#dc2626", outline="#991b1b", width=2)

        else:
            # Icono inorgánico tipo átomo central con satélites, sin salir del contenedor.
            self.icon.create_oval(18, 18, 34, 34, fill="#dc2626", outline="#991b1b", width=2)
            for x, y in [(12, 12), (40, 12), (12, 40), (40, 40)]:
                self.icon.create_line(26, 26, x, y, fill="#64748b", width=2)
                self.icon.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#f8fafc", outline="#334155")

    def get_formula_preview(self):
        if Molecule is None:
            return "Sin PLAMS"
        try:
            mol = self.app.molecule_options[self.name]()
            return MoleculeAnalyzer.formula(mol)
        except Exception:
            return "-"

    def bind_all_widgets(self):
        widgets = [self, self.inner, self.icon, self.name_label, self.formula_label]
        for widget in widgets:
            widget.bind("<Button-1>", lambda event: self.app.select_molecule_by_name(self.name))
            widget.bind("<Enter>", lambda event: self.set_hover(True))
            widget.bind("<Leave>", lambda event: self.set_hover(False))

    def set_hover(self, hover):
        if self.app.current_name == self.name:
            return
        bg = "#eef6ff" if hover else "#f8fafc"
        self.apply_bg(bg)

    def set_selected(self, selected):
        if selected:
            self.configure(highlightbackground="#2563eb", highlightthickness=2)
            self.apply_bg("#dbeafe")
        else:
            self.configure(highlightbackground="#dbe3ef", highlightthickness=1)
            self.apply_bg("#f8fafc")

    def apply_bg(self, color):
        self.configure(bg=color)
        for widget in [self.inner, self.icon, self.name_label, self.formula_label]:
            widget.configure(bg=color)
        self.draw_icon()


class PLAMSGuiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PLAMS Molecule Studio")
        self.root.geometry("1440x860")
        self.root.minsize(1220, 720)
        self.root.configure(bg="#eef2f7")
        self.root.tk.call("tk", "scaling", 1.45)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.current_molecule = None
        self.current_name = "Agua"
        self.status_text = tk.StringVar(value="Listo para trabajar")
        self.search_text = tk.StringVar(value="")
        self.selected_category = tk.StringVar(value="Todas")

        self.zoom_factor = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.drag_start_x = None
        self.drag_start_y = None

        self.molecule_cards = {}

        self.molecule_options = {
            "Agua": MoleculeFactory.water,
            "Metano": MoleculeFactory.methane,
            "Dióxido de carbono": MoleculeFactory.carbon_dioxide,
            "Amoniaco": MoleculeFactory.ammonia,
            "Etanol": MoleculeFactory.ethanol,
            "Benceno": MoleculeFactory.benzene,
            "Metanol": MoleculeFactory.methanol,
            "Eteno": MoleculeFactory.ethene,
            "Etino": MoleculeFactory.ethyne,
            "Formaldehído": MoleculeFactory.formaldehyde,
            "Peróxido de hidrógeno": MoleculeFactory.hydrogen_peroxide,
            "Ácido clorhídrico": MoleculeFactory.hydrochloric_acid,
            "Oxígeno molecular": MoleculeFactory.oxygen,
            "Nitrógeno molecular": MoleculeFactory.nitrogen,
            "Hidrógeno molecular": MoleculeFactory.hydrogen,
            "Flúor molecular": MoleculeFactory.fluorine,
            "Cloro molecular": MoleculeFactory.chlorine,
            "Monóxido de carbono": MoleculeFactory.carbon_monoxide,
            "Cianuro de hidrógeno": MoleculeFactory.hydrogen_cyanide,
            "Propano": MoleculeFactory.propane,
            "Acetona": MoleculeFactory.acetone,
            "Ácido acético": MoleculeFactory.acetic_acid,
        }

        self.filtered_molecules = list(self.molecule_options.keys())

        self.configure_styles()
        self.build_ui()
        self.refresh_molecule_cards()
        self.select_molecule_by_name("Agua")

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Main.TFrame", background="#eef2f7")
        style.configure("Card.TFrame", background="#ffffff", relief="flat")
        style.configure("Sidebar.TFrame", background="#ffffff")
        style.configure("Header.TLabel", background="#eef2f7", foreground="#0f172a", font=("Segoe UI", 26, "bold"))
        style.configure("Subheader.TLabel", background="#eef2f7", foreground="#475569", font=("Segoe UI", 11))
        style.configure("CardTitle.TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 13, "bold"))
        style.configure("CardText.TLabel", background="#ffffff", foreground="#475569", font=("Segoe UI", 11))
        style.configure("Hint.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 10))
        style.configure("MetricTitle.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 9))
        style.configure("MetricValue.TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 17, "bold"))
        style.configure("Footer.TLabel", background="#e2e8f0", foreground="#334155", font=("Segoe UI", 10))

        style.configure("Primary.TButton", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 11, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])

        style.configure("Secondary.TButton", background="#e2e8f0", foreground="#0f172a", font=("Segoe UI", 10), padding=(12, 8), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#cbd5e1")])

        style.configure("Search.TEntry", padding=(8, 6), fieldbackground="#f8fafc", foreground="#0f172a")
        style.configure("Category.TRadiobutton", background="#ffffff", foreground="#334155", font=("Segoe UI", 9), padding=(2, 2))

    def build_ui(self):
        main = ttk.Frame(self.root, style="Main.TFrame", padding=18)
        main.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(main, style="Main.TFrame")
        header.pack(fill=tk.X, pady=(0, 14))

        ttk.Label(header, text="PLAMS Molecule Studio", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Aplicación de prueba para analizar, visualizar y exportar moléculas usando la librería PLAMS.",
            style="Subheader.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        body = ttk.Frame(main, style="Main.TFrame")
        body.pack(fill=tk.BOTH, expand=True)

        self.build_sidebar(body)
        self.build_visual_panel(body)
        self.build_info_panel(body)

        # Se eliminó la barra inferior de estado para dejar más espacio útil en la interfaz.

    def build_sidebar(self, parent):
        sidebar = ttk.Frame(parent, style="Sidebar.TFrame", padding=14)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))
        sidebar.configure(width=340)
        sidebar.pack_propagate(False)

        ttk.Label(sidebar, text="Biblioteca molecular", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(sidebar, text="Busca, filtra y selecciona una estructura.", style="CardText.TLabel", wraplength=250).pack(anchor="w", pady=(2, 10))

        search = ttk.Entry(sidebar, textvariable=self.search_text, style="Search.TEntry")
        search.pack(fill=tk.X, pady=(0, 10))
        search.bind("<KeyRelease>", lambda event: self.refresh_molecule_cards())

        category_frame = ttk.Frame(sidebar, style="Sidebar.TFrame")
        category_frame.pack(fill=tk.X, pady=(0, 10))
        for category in CATEGORY_ORDER:
            rb = ttk.Radiobutton(
                category_frame,
                text=category,
                value=category,
                variable=self.selected_category,
                style="Category.TRadiobutton",
                command=self.refresh_molecule_cards,
            )
            rb.pack(side=tk.LEFT, padx=(0, 6))

        self.card_canvas = tk.Canvas(sidebar, bg="#ffffff", highlightthickness=0, width=260)
        self.card_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        card_scrollbar = ttk.Scrollbar(sidebar, orient=tk.VERTICAL, command=self.card_canvas.yview)
        card_scrollbar.place(in_=self.card_canvas, relx=1.0, rely=0, relheight=1.0, anchor="ne")

        self.card_container = tk.Frame(self.card_canvas, bg="#ffffff")
        self.card_window = self.card_canvas.create_window((0, 0), window=self.card_container, anchor="nw")
        self.card_canvas.configure(yscrollcommand=card_scrollbar.set)

        self.card_container.bind("<Configure>", self.update_card_scroll_region)
        self.card_canvas.bind("<Configure>", self.update_card_width)
        self.card_canvas.bind("<MouseWheel>", self.scroll_cards)

        actions = ttk.Frame(sidebar, style="Sidebar.TFrame")
        actions.pack(fill=tk.X, pady=(14, 0))

        ttk.Button(actions, text="Centrar vista", style="Primary.TButton", command=self.reset_view).pack(fill=tk.X, pady=(0, 7))
        ttk.Button(actions, text="Exportar gráfico", style="Secondary.TButton", command=self.export_canvas_image).pack(fill=tk.X, pady=(0, 7))
        ttk.Button(actions, text="Exportar XYZ", style="Secondary.TButton", command=self.export_xyz).pack(fill=tk.X)



    def build_visual_panel(self, parent):
        visual_card = ttk.Frame(parent, style="Card.TFrame", padding=14)
        visual_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))

        top = ttk.Frame(visual_card, style="Card.TFrame")
        top.pack(fill=tk.X, pady=(0, 8))

        self.visual_title = ttk.Label(top, text="Vista molecular 2D", style="CardTitle.TLabel")
        self.visual_title.pack(side=tk.LEFT)

        self.visual_formula = ttk.Label(top, text="", style="CardText.TLabel")
        self.visual_formula.pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(visual_card, bg="#fbfdff", highlightthickness=1, highlightbackground="#dbe3ef", cursor="fleur")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw_molecule())
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", self.on_mousewheel_linux)
        self.canvas.bind("<Button-5>", self.on_mousewheel_linux)
        self.canvas.bind("<ButtonPress-1>", self.start_pan)
        self.canvas.bind("<B1-Motion>", self.pan_view)
        self.canvas.bind("<ButtonRelease-1>", self.end_pan)
        self.canvas.bind("<Double-Button-1>", lambda event: self.reset_view())

        legend = ttk.Frame(visual_card, style="Card.TFrame")
        legend.pack(fill=tk.X, pady=(10, 0))
        self.build_atom_legend(legend)

    def build_atom_legend(self, parent):
        ttk.Label(parent, text="Leyenda: ", style="CardText.TLabel").pack(side=tk.LEFT)
        for symbol in ["H", "C", "N", "O", "F", "Cl"]:
            item = tk.Frame(parent, bg="#ffffff")
            item.pack(side=tk.LEFT, padx=(4, 10))
            dot = tk.Canvas(item, width=16, height=16, bg="#ffffff", highlightthickness=0)
            dot.pack(side=tk.LEFT)
            dot.create_oval(2, 2, 14, 14, fill=ATOM_COLORS[symbol], outline="#334155")
            ttk.Label(item, text=symbol, style="CardText.TLabel").pack(side=tk.LEFT, padx=(3, 0))

    def build_info_panel(self, parent):
        panel = ttk.Frame(parent, style="Card.TFrame", padding=14)
        panel.pack(side=tk.RIGHT, fill=tk.Y)
        panel.configure(width=345)
        panel.pack_propagate(False)

        ttk.Label(panel, text="Información molecular", style="CardTitle.TLabel").pack(anchor="w")
        self.description_label = ttk.Label(panel, text="", style="CardText.TLabel", wraplength=305, justify="left")
        self.description_label.pack(anchor="w", pady=(4, 14))

        metrics_grid = ttk.Frame(panel, style="Card.TFrame")
        metrics_grid.pack(fill=tk.X)

        self.metric_formula = self.create_metric_card(metrics_grid, "Fórmula", "-")
        self.metric_atoms = self.create_metric_card(metrics_grid, "Átomos", "-")
        self.metric_bonds = self.create_metric_card(metrics_grid, "Enlaces", "-")
        self.metric_weight = self.create_metric_card(metrics_grid, "Masa aprox.", "-")

        ttk.Separator(panel).pack(fill=tk.X, pady=14)

        ttk.Label(panel, text="Detalle técnico", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 7))
        self.detail_box = tk.Text(
            panel,
            height=17,
            wrap="word",
            bg="#f8fafc",
            fg="#0f172a",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#dbe3ef",
            font=("Consolas", 11),
            padx=10,
            pady=10,
        )
        self.detail_box.pack(fill=tk.BOTH, expand=True)
        self.detail_box.configure(state="disabled")

    def create_metric_card(self, parent, title, value):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=(0, 0, 0, 10))
        frame.pack(fill=tk.X)
        ttk.Label(frame, text=title, style="MetricTitle.TLabel").pack(anchor="w")
        label = ttk.Label(frame, text=value, style="MetricValue.TLabel")
        label.pack(anchor="w")
        return label

    def update_card_scroll_region(self, event=None):
        self.card_canvas.configure(scrollregion=self.card_canvas.bbox("all"))

    def update_card_width(self, event=None):
        self.card_canvas.itemconfigure(self.card_window, width=self.card_canvas.winfo_width() - 14)

    def scroll_cards(self, event):
        self.card_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def refresh_molecule_cards(self):
        search = self.search_text.get().strip().lower()
        category = self.selected_category.get()

        self.filtered_molecules = []
        for name in self.molecule_options.keys():
            matches_search = search in name.lower()
            matches_category = category == "Todas" or MOLECULE_CATEGORIES.get(name) == category
            if matches_search and matches_category:
                self.filtered_molecules.append(name)

        for child in self.card_container.winfo_children():
            child.destroy()

        self.molecule_cards = {}
        if not self.filtered_molecules:
            empty = tk.Label(
                self.card_container,
                text="No se encontraron moléculas.",
                bg="#ffffff",
                fg="#64748b",
                font=("Segoe UI", 10),
                pady=20,
            )
            empty.pack(fill=tk.X)
            return

        for name in self.filtered_molecules:
            card = MoleculeCard(self.card_container, self, name)
            card.pack(fill=tk.X, pady=(0, 8), padx=(0, 8))
            self.molecule_cards[name] = card

        self.update_selected_card()
        self.update_card_scroll_region()

    def update_selected_card(self):
        for name, card in self.molecule_cards.items():
            card.set_selected(name == self.current_name)

    def select_molecule_by_name(self, name):
        self.current_name = name
        self.zoom_factor = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.load_selected_molecule()
        self.update_selected_card()

    def load_selected_molecule(self):
        if Molecule is None:
            messagebox.showerror(
                "PLAMS no encontrado",
                "No se pudo importar PLAMS. Instala la librería con:\n\npip install plams",
            )
            self.status_text.set("Error: PLAMS no está instalado")
            return

        factory_function = self.molecule_options[self.current_name]
        self.current_molecule = factory_function()
        self.update_info_panel()
        self.draw_molecule()
        self.status_text.set(f"Molécula cargada: {self.current_name}")

    def reset_view(self):
        self.zoom_factor = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.draw_molecule()
        self.status_text.set("Vista centrada y zoom restablecido")

    def on_mousewheel(self, event):
        if event.delta > 0:
            self.apply_zoom(1.12, event.x, event.y)
        else:
            self.apply_zoom(1 / 1.12, event.x, event.y)

    def on_mousewheel_linux(self, event):
        if event.num == 4:
            self.apply_zoom(1.12, event.x, event.y)
        elif event.num == 5:
            self.apply_zoom(1 / 1.12, event.x, event.y)

    def apply_zoom(self, factor, mouse_x, mouse_y):
        old_zoom = self.zoom_factor
        new_zoom = max(0.45, min(3.5, self.zoom_factor * factor))
        if new_zoom == old_zoom:
            return

        width = max(self.canvas.winfo_width(), 300)
        height = max(self.canvas.winfo_height(), 300)

        canvas_center_x = width / 2 + self.pan_x
        canvas_center_y = height / 2 + self.pan_y

        self.pan_x = mouse_x - (mouse_x - canvas_center_x) * (new_zoom / old_zoom) - width / 2
        self.pan_y = mouse_y - (mouse_y - canvas_center_y) * (new_zoom / old_zoom) - height / 2
        self.zoom_factor = new_zoom
        self.draw_molecule()
        self.status_text.set(f"Zoom: {self.zoom_factor:.2f}x")

    def start_pan(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        self.canvas.configure(cursor="hand2")

    def pan_view(self, event):
        if self.drag_start_x is None or self.drag_start_y is None:
            return

        dx = event.x - self.drag_start_x
        dy = event.y - self.drag_start_y
        self.pan_x += dx
        self.pan_y += dy
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        self.draw_molecule()
        self.status_text.set("Vista desplazada")

    def end_pan(self, event):
        self.drag_start_x = None
        self.drag_start_y = None
        self.canvas.configure(cursor="fleur")

    def update_info_panel(self):
        if self.current_molecule is None:
            return

        formula = MoleculeAnalyzer.formula(self.current_molecule)
        weight = MoleculeAnalyzer.molecular_weight(self.current_molecule)
        center = MoleculeAnalyzer.center_of_geometry(self.current_molecule)
        atom_counts = MoleculeAnalyzer.atom_counts(self.current_molecule)
        bond_summary = MoleculeAnalyzer.bond_type_summary(self.current_molecule)

        self.visual_title.configure(text=f"Vista molecular 2D: {self.current_name}")
        self.visual_formula.configure(text=f"Fórmula: {formula}")
        self.description_label.configure(text=MOLECULE_DESCRIPTIONS.get(self.current_name, "Molécula generada con PLAMS."))

        self.metric_formula.configure(text=formula)
        self.metric_atoms.configure(text=str(len(self.current_molecule)))
        self.metric_bonds.configure(text=str(MoleculeAnalyzer.bond_count(self.current_molecule)))
        self.metric_weight.configure(text=f"{weight:.3f} g/mol")

        lines = []
        lines.append(f"Molécula: {self.current_name}")
        lines.append(f"Fórmula molecular: {formula}")
        lines.append(f"Masa molecular aprox.: {weight:.3f} g/mol")
        lines.append(f"Categoría: {MOLECULE_CATEGORIES.get(self.current_name, 'General')}")
        lines.append("")
        lines.append("Conteo de átomos:")
        for symbol, count in sorted(atom_counts.items()):
            lines.append(f"  - {symbol}: {count}")
        lines.append("")
        lines.append("Tipos de enlace:")
        lines.append(f"  - Simples: {bond_summary.get(1, 0)}")
        lines.append(f"  - Dobles: {bond_summary.get(2, 0)}")
        lines.append(f"  - Triples: {bond_summary.get(3, 0)}")
        lines.append("")
        lines.append("Centro geométrico:")
        lines.append(f"  x = {center[0]:.3f}")
        lines.append(f"  y = {center[1]:.3f}")
        lines.append(f"  z = {center[2]:.3f}")
        lines.append("")
        lines.append("Interacción visual:")
        lines.append("  - Zoom: rueda del mouse")
        lines.append("  - Mover: arrastrar con clic")
        lines.append("  - Centrar: doble clic o botón")
        lines.append("")
        lines.append("Componentes PLAMS usados:")
        lines.append("  - Molecule")
        lines.append("  - Atom")
        lines.append("  - Bond")
        lines.append("  - Molecule.write()")

        self.detail_box.configure(state="normal")
        self.detail_box.delete("1.0", tk.END)
        self.detail_box.insert(tk.END, "\n".join(lines))
        self.detail_box.configure(state="disabled")

    def get_scaled_positions(self):
        atoms = list(self.current_molecule)
        if not atoms:
            return {}

        width = max(self.canvas.winfo_width(), 300)
        height = max(self.canvas.winfo_height(), 300)

        xs = [atom.coords[0] for atom in atoms]
        ys = [atom.coords[1] for atom in atoms]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        span_x = max(max_x - min_x, 0.1)
        span_y = max(max_y - min_y, 0.1)

        margin = 85
        scale_x = (width - 2 * margin) / span_x
        scale_y = (height - 2 * margin) / span_y
        scale = min(scale_x, scale_y, 190) * self.zoom_factor

        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        positions = {}
        for atom in atoms:
            canvas_x = width / 2 + self.pan_x + (atom.coords[0] - center_x) * scale
            canvas_y = height / 2 + self.pan_y - (atom.coords[1] - center_y) * scale
            positions[atom] = (canvas_x, canvas_y)
        return positions

    def draw_molecule(self):
        if self.current_molecule is None:
            return

        self.canvas.delete("all")
        positions = self.get_scaled_positions()
        width = max(self.canvas.winfo_width(), 300)
        height = max(self.canvas.winfo_height(), 300)

        self.draw_canvas_background(width, height)

        for bond in self.current_molecule.bonds:
            x1, y1 = positions[bond.atom1]
            x2, y2 = positions[bond.atom2]
            self.draw_bond(x1, y1, x2, y2, bond.order)

        for atom in self.current_molecule:
            x, y = positions[atom]
            self.draw_atom(atom.symbol, x, y)

        self.canvas.create_rectangle(12, 12, 365, 72, fill="#ffffff", outline="#e2e8f0")
        self.canvas.create_text(
            24,
            20,
            text=f"{self.current_name}",
            anchor="nw",
            font=("Segoe UI", 16, "bold"),
            fill="#0f172a",
        )
        self.canvas.create_text(
            24,
            47,
            text=f"Zoom {self.zoom_factor:.2f}x",
            anchor="nw",
            font=("Segoe UI", 9),
            fill="#64748b",
        )

    def draw_canvas_background(self, width, height):
        grid_color = "#edf2f7"
        grid_step = max(25, int(40 * self.zoom_factor))
        offset_x = int(self.pan_x) % grid_step
        offset_y = int(self.pan_y) % grid_step

        for x in range(offset_x - grid_step, width, grid_step):
            self.canvas.create_line(x, 0, x, height, fill=grid_color)
        for y in range(offset_y - grid_step, height, grid_step):
            self.canvas.create_line(0, y, width, y, fill=grid_color)

    def draw_bond(self, x1, y1, x2, y2, order):
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        if length == 0:
            return

        offset_x = -dy / length * 6
        offset_y = dx / length * 6
        width = max(2, min(6, 4 * self.zoom_factor))

        if order == 1:
            self.canvas.create_line(x1, y1, x2, y2, width=width + 2, fill="#94a3b8", capstyle=tk.ROUND)
            self.canvas.create_line(x1, y1, x2, y2, width=width, fill="#64748b", capstyle=tk.ROUND)
        elif order == 2:
            self.canvas.create_line(x1 + offset_x, y1 + offset_y, x2 + offset_x, y2 + offset_y, width=max(2, width - 1), fill="#64748b", capstyle=tk.ROUND)
            self.canvas.create_line(x1 - offset_x, y1 - offset_y, x2 - offset_x, y2 - offset_y, width=max(2, width - 1), fill="#64748b", capstyle=tk.ROUND)
        elif order == 3:
            self.canvas.create_line(x1, y1, x2, y2, width=max(2, width - 1), fill="#64748b", capstyle=tk.ROUND)
            self.canvas.create_line(x1 + offset_x * 1.4, y1 + offset_y * 1.4, x2 + offset_x * 1.4, y2 + offset_y * 1.4, width=2, fill="#64748b", capstyle=tk.ROUND)
            self.canvas.create_line(x1 - offset_x * 1.4, y1 - offset_y * 1.4, x2 - offset_x * 1.4, y2 - offset_y * 1.4, width=2, fill="#64748b", capstyle=tk.ROUND)
        else:
            self.canvas.create_line(x1, y1, x2, y2, width=width, fill="#64748b", capstyle=tk.ROUND)

    def draw_atom(self, symbol, x, y):
        base_radius = 25 if symbol != "H" else 18
        if symbol == "Cl":
            base_radius = 27
        radius = max(11, min(42, base_radius * math.sqrt(self.zoom_factor)))

        color = ATOM_COLORS.get(symbol, "#cbd5e1")
        text_color = TEXT_COLORS.get(symbol, "#0f172a")
        font_size = max(8, min(16, int(12 * math.sqrt(self.zoom_factor))))

        self.canvas.create_oval(
            x - radius + 3,
            y - radius + 3,
            x + radius + 3,
            y + radius + 3,
            fill="#cbd5e1",
            outline="",
        )
        self.canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=color,
            outline="#1e293b",
            width=2,
        )
        self.canvas.create_text(
            x,
            y,
            text=symbol,
            fill=text_color,
            font=("Segoe UI", font_size, "bold"),
        )

    def export_canvas_image(self):
        if self.current_molecule is None:
            messagebox.showwarning("Sin molécula", "Primero selecciona una molécula.")
            return

        if Image is None:
            messagebox.showerror("Pillow no instalado", "Para exportar el gráfico como imagen PNG instala Pillow con: pip install pillow",
            )
            self.status_text.set("No se pudo exportar: Pillow no está instalado")
            return

        initial_name = self.current_name.lower().replace(" ", "_").replace("í", "i").replace("ó", "o") + ".png"
        path = filedialog.asksaveasfilename(
            title="Exportar gráfico",
            defaultextension=".png",
            initialfile=initial_name,
            filetypes=[("PNG image", "*.png")],
        )

        if not path:
            return

        try:
            self.export_molecule_png(path)
            self.status_text.set(f"Gráfico exportado correctamente: {path}")
            messagebox.showinfo("Exportación completa", f"Gráfico exportado correctamente:{path}")
        except Exception as exc:
            messagebox.showerror("Error al exportar gráfico", str(exc))
            self.status_text.set("Error al exportar gráfico")

    def export_molecule_png(self, path):
        """Exporta la vista molecular directamente con Pillow, sin Ghostscript."""
        width = max(self.canvas.winfo_width(), 900)
        height = max(self.canvas.winfo_height(), 600)
        scale = EXPORT_SCALE
        image = Image.new("RGB", (width * scale, height * scale), "#fbfdff")
        draw = ImageDraw.Draw(image)

        def s(value):
            return int(value * scale)

        grid_color = "#edf2f7"
        grid_step = max(25, int(40 * self.zoom_factor))
        offset_x = int(self.pan_x) % grid_step
        offset_y = int(self.pan_y) % grid_step
        for x in range(offset_x - grid_step, width, grid_step):
            draw.line([(s(x), 0), (s(x), s(height))], fill=grid_color, width=scale)
        for y in range(offset_y - grid_step, height, grid_step):
            draw.line([(0, s(y)), (s(width), s(y))], fill=grid_color, width=scale)

        positions = self.get_scaled_positions()
        for bond in self.current_molecule.bonds:
            x1, y1 = positions[bond.atom1]
            x2, y2 = positions[bond.atom2]
            self.draw_export_bond(draw, x1, y1, x2, y2, bond.order, scale)

        for atom in self.current_molecule:
            x, y = positions[atom]
            self.draw_export_atom(draw, atom.symbol, x, y, scale)

        draw.rectangle([s(12), s(12), s(410), s(78)], fill="#ffffff", outline="#e2e8f0", width=scale)
        draw.text((s(24), s(19)), self.current_name, fill="#0f172a")
        draw.text((s(24), s(50)), f"Exportado desde PLAMS Molecule Studio · Zoom {self.zoom_factor:.2f}x", fill="#64748b")

        image.save(path, "PNG")

    def draw_export_bond(self, draw, x1, y1, x2, y2, order, scale):
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        if length == 0:
            return
        offset_x = -dy / length * 6
        offset_y = dx / length * 6
        width = max(2, min(6, 4 * self.zoom_factor))

        def p(x, y):
            return (int(x * scale), int(y * scale))

        if order == 1:
            draw.line([p(x1, y1), p(x2, y2)], fill="#94a3b8", width=int((width + 2) * scale))
            draw.line([p(x1, y1), p(x2, y2)], fill="#64748b", width=int(width * scale))
        elif order == 2:
            draw.line([p(x1 + offset_x, y1 + offset_y), p(x2 + offset_x, y2 + offset_y)], fill="#64748b", width=int(max(2, width - 1) * scale))
            draw.line([p(x1 - offset_x, y1 - offset_y), p(x2 - offset_x, y2 - offset_y)], fill="#64748b", width=int(max(2, width - 1) * scale))
        elif order == 3:
            draw.line([p(x1, y1), p(x2, y2)], fill="#64748b", width=int(max(2, width - 1) * scale))
            draw.line([p(x1 + offset_x * 1.4, y1 + offset_y * 1.4), p(x2 + offset_x * 1.4, y2 + offset_y * 1.4)], fill="#64748b", width=2 * scale)
            draw.line([p(x1 - offset_x * 1.4, y1 - offset_y * 1.4), p(x2 - offset_x * 1.4, y2 - offset_y * 1.4)], fill="#64748b", width=2 * scale)

    def draw_export_atom(self, draw, symbol, x, y, scale):
        base_radius = 25 if symbol != "H" else 18
        if symbol == "Cl":
            base_radius = 27
        radius = max(11, min(42, base_radius * math.sqrt(self.zoom_factor)))
        r = int(radius * scale)
        cx = int(x * scale)
        cy = int(y * scale)
        color = ATOM_COLORS.get(symbol, "#cbd5e1")
        text_color = TEXT_COLORS.get(symbol, "#0f172a")
        draw.ellipse([cx - r + 3 * scale, cy - r + 3 * scale, cx + r + 3 * scale, cy + r + 3 * scale], fill="#cbd5e1")
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline="#1e293b", width=2 * scale)
        bbox = draw.textbbox((0, 0), symbol)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        draw.text((cx - text_w // 2, cy - text_h // 2), symbol, fill=text_color)

    def export_xyz(self):
        if self.current_molecule is None:
            messagebox.showwarning("Sin molécula", "Primero selecciona una molécula.")
            return

        default_name = self.current_name.lower().replace(" ", "_").replace("í", "i").replace("ó", "o") + ".xyz"
        path = filedialog.asksaveasfilename(
            title="Guardar archivo XYZ",
            defaultextension=".xyz",
            initialfile=default_name,
            filetypes=[("XYZ files", "*.xyz"), ("All files", "*.*")],
        )

        if not path:
            return

        try:
            self.current_molecule.write(path)
            self.status_text.set(f"Archivo exportado correctamente: {path}")
            messagebox.showinfo("Exportación completa", f"Molécula exportada correctamente:\n{path}")
        except Exception as exc:
            messagebox.showerror("Error al exportar", str(exc))
            self.status_text.set("Error al exportar archivo")


if __name__ == "__main__":
    root = tk.Tk()
    app = PLAMSGuiApp(root)
    root.mainloop()
