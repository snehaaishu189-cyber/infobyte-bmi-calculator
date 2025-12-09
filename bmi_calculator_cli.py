
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json
from datetime import datetime
import os

DATA_FILE = "bmi_history.json"

class BMICalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced BMI Calculator")
        self.root.geometry("800x720")
        self.root.configure(bg="#f0f4f8")

        self.history = self.load_history()
        self.create_widgets()
        self.update_history_list()

    def load_history(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_history(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.history, f, indent=2)

    def clean_number(self, text):
        """Remove common letters and return float"""
        text = text.lower()
        text = text.replace("kg", "").replace("kgs", "").replace("kg", "")
        text = text.replace("m", "").replace("meter", "").replace("meters", "")
        text = text.replace("cm", "").replace("feet", "").replace("ft", "")
        text = text.strip()
        return text

    def parse_height(self, height_str):
        """Convert height from any format to meters"""
        cleaned = self.clean_number(height_str)
        if not cleaned.replace(".", "").replace("-", "").isdigit():
            raise ValueError
        height = float(cleaned)

        # Smart detection:
        if height >= 10:        # probably in cm (e.g. 170)
            height /= 100
        elif height < 0.5:      # too small, maybe mistake
            raise ValueError
        elif height > 2.5:      # impossible in meters
            height /= 100       # assume cm
        return round(height, 3)

    def parse_weight(self, weight_str):
        """Convert weight to kg"""
        cleaned = self.clean_number(weight_str)
        if not cleaned.replace(".", "").isdigit():
            raise ValueError
        weight = float(cleaned)
        if weight > 500:
            weight /= 10    # maybe typed 4500 instead of 45.0
        return weight

    def calculate_bmi(self, weight, height):
        if height <= 0:
            return 0
        return weight / (height ** 2)

    def classify_bmi(self, bmi):
        if bmi < 18.5:
            return "Underweight", "#3498db"
        elif bmi < 25:
            return "Normal", "#2ecc71"
        elif bmi < 30:
            return "Overweight", "#f1c40f"
        else:
            return "Obese", "#e74c3c"

    def add_record(self):
        try:
            raw_weight = self.weight_entry.get().strip()
            raw_height = self.height_entry.get().strip()

            if not raw_weight or not raw_height:
                messagebox.showwarning("Empty Field", "Please enter both weight and height!")
                return

            weight = self.parse_weight(raw_weight)
            height = self.parse_height(raw_height)

            if not (20 <= weight <= 300):
                messagebox.showwarning("Invalid Weight", "Weight should be 20–300 kg")
                return
            if not (0.5 <= height <= 2.5):
                messagebox.showwarning("Invalid Height", "Height should be 0.5–2.5 meters")
                return

            bmi = self.calculate_bmi(weight, height)
            category, color = self.classify_bmi(bmi)

            record = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "weight": weight,
                "height": height,
                "bmi": round(bmi, 2),
                "category": category
            }
            self.history.append(record)
            self.save_history()

            self.result_label.config(
                text=f"BMI: {bmi:.2f}\n{category}\n\nWeight: {weight} kg\nHeight: {height} m",
                foreground=color,
                font=("Helvetica", 16, "bold")
            )

            # Show what was understood
            self.info_label.config(
                text=f"✓ Understood: {weight} kg | {height} m",
                foreground="#27ae60"
            )

            self.update_history_list()
            self.plot_history()

        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers!\n\nExamples:\nWeight: 45, 70kg, 68.5\nHeight: 170cm, 1.70, 165")

    def update_history_list(self):
        self.history_list.delete(0, tk.END)
        for record in self.history[-10:]:
            self.history_list.insert(tk.END, f"{record['date']} → BMI {record['bmi']} → {record['category']}")

    def plot_history(self):
        if len(self.history) < 1:
            return
        dates = [rec['date'][5:16] for rec in self.history[-20:]]
        bmis = [rec['bmi'] for rec in self.history[-20:]]

        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.plot(dates, bmis, marker='o', color='#3498db', linewidth=2.5)
        ax.set_title("Your BMI Trend", fontsize=16, fontweight='bold', pad=15)
        ax.set_ylabel("BMI Value")
        ax.set_ylim(15, 40)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)

        # Color zones
        ax.axhspan(0, 18.5, color='#3498db', alpha=0.1)
        ax.axhspan(18.5, 25, color='#2ecc71', alpha=0.15)
        ax.axhspan(25, 30, color='#f1c40f', alpha=0.1)
        ax.axhspan(30, 40, color='#e74c3c', alpha=0.1)

        plt.tight_layout()
        self.canvas.draw()

    def create_widgets(self):
        # Title
        tk.Label(self.root, text="Advanced BMI Calculator", font=("Helvetica", 22, "bold"),
                 bg="#f0f4f8", fg="#2c3e50").pack(pady=20)

        # Input Frame
        frame = tk.Frame(self.root, bg="#f0f4f8")
        frame.pack(pady=10)

        tk.Label(frame, text="Weight (kg):", font=("Arial", 14), bg="#f0f4f8").grid(row=0, column=0, padx=15, pady=15, sticky="e")
        self.weight_entry = ttk.Entry(frame, font=("Arial", 14), width=20)
        self.weight_entry.grid(row=0, column=1, padx=15, pady=15)
        self.weight_entry.insert(0, "Example: 45 or 70kg")

        tk.Label(frame, text="Height:", font=("Arial", 14), bg="#f0f4f8").grid(row=1, column=0, padx=15, pady=15, sticky="e")
        self.height_entry = ttk.Entry(frame, font=("Arial", 14), width=20)
        self.height_entry.grid(row=1, column=1, padx=15, pady=15)
        self.height_entry.insert(0, "Example: 170cm or 1.70")

        ttk.Button(frame, text="Calculate BMI", command=self.add_record).grid(row=2, column=0, columnspan=2, pady=20)

        # Result
        self.result_label = tk.Label(self.root, text="Enter your data and click Calculate", font=("Helvetica", 16),
                                     bg="#f0f4f8", fg="#7f8c8d")
        self.result_label.pack(pady=15)

        self.info_label = tk.Label(self.root, text="", font=("Arial", 11), bg="#f0f4f8")
        self.info_label.pack(pady=5)

        # History
        history_frame = tk.LabelFrame(self.root, text=" Recent Records (Last 10) ", font=("Helvetica", 12, "bold"))
        history_frame.pack(pady=10, fill="x", padx=30)
        self.history_list = tk.Listbox(history_frame, height=7, font=("Courier", 11))
        self.history_list.pack(fill="x", padx=10, pady=5)

        # Graph
        self.fig = plt.Figure(figsize=(8, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, self.root)
        self.canvas.get_tk_widget().pack(pady=20)

        # Footer
        tk.Label(self.root, text="You can type: 65kg, 172cm, 1.68m, 55 – anything works!", 
                 font=("Arial", 10), fg="#95a5a6", bg="#f0f4f8").pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = BMICalculator(root)
    root.mainloop()