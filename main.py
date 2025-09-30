import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
import csv
import statistics


class CostOfLivingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cost of Living Analytics")
        self.root.geometry("1100x720")

        self.rows = []
        self.filtered_rows = []
        self.columns = (
            "rank",
            "country",
            "cost_of_living_index",
            "rent_index",
            "cost_of_living_plus_rent_index",
            "groceries_index",
            "restaurant_price_index",
            "local_purchasing_power_index",
        )

        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.top_frame = ttk.Frame(self.main_frame)
        self.top_frame.pack(fill=tk.X, pady=5)

        self.load_button = ttk.Button(self.top_frame, text="Загрузить CSV", command=self.on_load)
        self.load_button.pack(side=tk.LEFT, padx=5)

        self.info_button = ttk.Button(self.top_frame, text="Информация о данных", command=self.on_info)
        self.info_button.pack(side=tk.LEFT, padx=5)

        self.recommend_button = ttk.Button(self.top_frame, text="Рекомендации", command=self.on_recommend)
        self.recommend_button.pack(side=tk.LEFT, padx=5)

        self.filter_frame = ttk.LabelFrame(self.main_frame, text="Фильтры")
        self.filter_frame.pack(fill=tk.X, pady=5)

        ttk.Label(self.filter_frame, text="Country:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.country_var = tk.StringVar()
        self.country_combobox = ttk.Combobox(self.filter_frame, textvariable=self.country_var, state="readonly")
        self.country_combobox.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        ttk.Label(self.filter_frame, text="Cost of Living Index от:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.col_min_var = tk.StringVar()
        self.col_min_entry = ttk.Entry(self.filter_frame, textvariable=self.col_min_var, width=10)
        self.col_min_entry.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)

        ttk.Label(self.filter_frame, text="до:").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.col_max_var = tk.StringVar()
        self.col_max_entry = ttk.Entry(self.filter_frame, textvariable=self.col_max_var, width=10)
        self.col_max_entry.grid(row=0, column=5, padx=5, pady=5, sticky=tk.W)

        ttk.Label(self.filter_frame, text="Rent Index от:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.rent_min_var = tk.StringVar()
        self.rent_min_entry = ttk.Entry(self.filter_frame, textvariable=self.rent_min_var, width=10)
        self.rent_min_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)

        ttk.Label(self.filter_frame, text="до:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.rent_max_var = tk.StringVar()
        self.rent_max_entry = ttk.Entry(self.filter_frame, textvariable=self.rent_max_var, width=10)
        self.rent_max_entry.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)

        self.apply_button = ttk.Button(self.filter_frame, text="Применить фильтры", command=self.on_apply_filters)
        self.apply_button.grid(row=1, column=5, padx=5, pady=5, sticky=tk.E)

        self.display_frame = ttk.Frame(self.main_frame)
        self.display_frame.pack(fill=tk.BOTH, expand=True)

        self.tree_frame = ttk.Frame(self.display_frame)
        self.tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        self.tree.heading("rank", text="Rank")
        self.tree.heading("country", text="Country")
        self.tree.heading("cost_of_living_index", text="Cost of Living Index")
        self.tree.heading("rent_index", text="Rent Index")
        self.tree.heading("cost_of_living_plus_rent_index", text="Cost of Living + Rent Index")
        self.tree.heading("groceries_index", text="Groceries Index")
        self.tree.heading("restaurant_price_index", text="Restaurant Price Index")
        self.tree.heading("local_purchasing_power_index", text="Local Purchasing Power Index")

        self.tree.column("rank", width=60, anchor=tk.CENTER)
        self.tree.column("country", width=160, anchor=tk.W)
        self.tree.column("cost_of_living_index", width=180, anchor=tk.E)
        self.tree.column("rent_index", width=130, anchor=tk.E)
        self.tree.column("cost_of_living_plus_rent_index", width=230, anchor=tk.E)
        self.tree.column("groceries_index", width=160, anchor=tk.E)
        self.tree.column("restaurant_price_index", width=200, anchor=tk.E)
        self.tree.column("local_purchasing_power_index", width=230, anchor=tk.E)

        v_scroll = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=v_scroll.set)

        h_scroll = ttk.Scrollbar(self.display_frame, orient="horizontal", command=self.tree.xview)
        h_scroll.pack(fill=tk.X)
        self.tree.configure(xscrollcommand=h_scroll.set)

        self.graph_frame = ttk.Frame(self.main_frame)
        self.graph_frame.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        self.status_var = tk.StringVar(value="Готов к работе")
        self.status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def _parse_float(self, value):
        try:
            if value is None:
                return None
            text = str(value).strip()
            if text == "":
                return None
            return float(text)
        except ValueError:
            return None

    def _normalize_key(self, key):
        return "".join(ch.lower() for ch in str(key) if ch.isalnum())

    def _update_country_list(self):
        countries = sorted({row.get("country", "") for row in self.rows if row.get("country")})
        self.country_combobox["values"] = [""] + countries

    def _update_table(self, rows):
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        for row in rows:
            values = [row.get(col, "") for col in self.columns]
            self.tree.insert("", tk.END, values=values)

    def on_load(self):
        path = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=(("CSV Files", "*.csv"), ("All Files", "*.*")),
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    raise ValueError("Пустой файл или отсутствуют заголовки")

                header_map = {}
                known = {
                    "rank": "rank",
                    "country": "country",
                    "costoflivingindex": "cost_of_living_index",
                    "rentindex": "rent_index",
                    "costofliving+rentindex": "cost_of_living_plus_rent_index",
                    "costoflivingplusrentindex": "cost_of_living_plus_rent_index",
                    "groceriesindex": "groceries_index",
                    "restaurantpriceindex": "restaurant_price_index",
                    "localpurchasingpowerindex": "local_purchasing_power_index",
                }
                for h in reader.fieldnames:
                    nk = self._normalize_key(h)
                    if nk in known:
                        header_map[h] = known[nk]

                self.rows = []
                for r in reader:
                    item = {k: "" for k in self.columns}
                    for src, dst in header_map.items():
                        item[dst] = r.get(src, "").strip()

                    for num_key in (
                            "rank",
                            "cost_of_living_index",
                            "rent_index",
                            "cost_of_living_plus_rent_index",
                            "groceries_index",
                            "restaurant_price_index",
                            "local_purchasing_power_index",
                    ):
                        val = item.get(num_key)
                        num = self._parse_float(val)
                        if num is not None:
                            item[num_key] = num
                    self.rows.append(item)

            self.filtered_rows = list(self.rows)
            self._update_country_list()
            self._update_table(self.filtered_rows)
            self.status_var.set(f"Загружено записей: {len(self.rows)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")

    def on_info(self):
        if not self.rows:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные")
            return
        win = tk.Toplevel(self.root)
        win.title("Информация о данных")
        win.geometry("700x500")
        text = tk.Text(win, wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text.insert(tk.END, f"Всего записей: {len(self.rows)}\n")
        text.insert(tk.END, f"Колонки: {', '.join(self.columns)}\n\n")

        numeric_cols = [
            "cost_of_living_index",
            "rent_index",
            "cost_of_living_plus_rent_index",
            "groceries_index",
            "restaurant_price_index",
            "local_purchasing_power_index",
        ]
        for col in numeric_cols:
            vals = [v[col] for v in self.rows if isinstance(v.get(col), (int, float))]
            if not vals:
                continue
            mean_v = statistics.mean(vals)
            median_v = statistics.median(vals)
            min_v = min(vals)
            max_v = max(vals)
            stdev_v = statistics.pstdev(vals)
            text.insert(
                tk.END,
                f"{col}:\n  Среднее: {mean_v:.2f}\n  Медиана: {median_v:.2f}\n  Минимум: {min_v:.2f}\n  Максимум: {max_v:.2f}\n  Стандартное отклонение: {stdev_v:.2f}\n\n",
            )
        text.config(state=tk.DISABLED)

    def on_recommend(self):
        if not self.rows:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные")
            return
        win = tk.Toplevel(self.root)
        win.title("Рекомендации")
        win.geometry("800x600")

        notebook = ttk.Notebook(win)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        general = ttk.Frame(notebook)
        notebook.add(general, text="Общие")
        t1 = tk.Text(general, wrap=tk.WORD)
        t1.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        vals = [v["cost_of_living_index"] for v in self.rows if isinstance(v.get("cost_of_living_index"), (int, float))]
        avg_col = statistics.mean(vals) if vals else None
        vals_rent = [v["rent_index"] for v in self.rows if isinstance(v.get("rent_index"), (int, float))]
        avg_rent = statistics.mean(vals_rent) if vals_rent else None

        recs = []
        recs.append("1. Сегментация по стоимости жизни и аренды.")
        if avg_col and avg_col > 80:
            recs.append(
                "   - В среднем стоимость жизни высокая: фокус на странах с более низкими индексами для оптимизации расходов.")
        else:
            recs.append("   - В среднем стоимость жизни умеренная: возможна экспансия в более дорогие рынки.")
        if avg_rent and avg_rent > 50:
            recs.append("   - Аренда значима в структуре затрат: рассмотреть субсидии/оптимизацию офисов.")
        recs.append("2. Продукт/ценообразование в ресторанах в зависимости от Restaurant Price Index.")
        recs.append("3. Учитывать покупательскую способность при планировании цен.")
        t1.insert(tk.END, "\n".join(recs))
        t1.config(state=tk.DISABLED)

        by_country = ttk.Frame(notebook)
        notebook.add(by_country, text="По странам")
        t2 = tk.Text(by_country, wrap=tk.WORD)
        t2.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        for row in sorted(self.rows, key=lambda r: (r.get("country") or "")):
            country = row.get("country", "")
            col = row.get("cost_of_living_index", "")
            rent = row.get("rent_index", "")
            lpp = row.get("local_purchasing_power_index", "")
            t2.insert(tk.END, f"{country}: COL={col}, Rent={rent}, LPP={lpp}\n")
        t2.config(state=tk.DISABLED)

    def on_apply_filters(self):
        if not self.rows:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные")
            return

        def within(value, min_text, max_text):
            num = value if isinstance(value, (int, float)) else self._parse_float(value)
            min_v = self._parse_float(min_text)
            max_v = self._parse_float(max_text)
            if num is None:
                return False
            if min_v is not None and num < min_v:
                return False
            if max_v is not None and num > max_v:
                return False
            return True

        country = self.country_var.get().strip()
        result = []
        for row in self.rows:
            if country and row.get("country") != country:
                continue
            if not within(row.get("cost_of_living_index"), self.col_min_var.get(), self.col_max_var.get()):
                continue
            if not within(row.get("rent_index"), self.rent_min_var.get(), self.rent_max_var.get()):
                continue
            result.append(row)

        self.filtered_rows = result
        self._update_table(self.filtered_rows)
        self.status_var.set(f"Найдено записей: {len(self.filtered_rows)} из {len(self.rows)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = CostOfLivingApp(root)
    root.mainloop()