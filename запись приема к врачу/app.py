import csv
import os
import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


CSV_COLUMNS = [
    "id",
    "surname",
    "name",
    "patronymic",
    "iin",
    "birth_date",
    "phone",
    "email",
    "specialty",
    "doctor",
    "appointment_date",
    "time",
    "type",
    "format",
    "complaints",
    "status",
]

DOCTORS = {
    "Терапевт": ["Иванова Анна Сергеевна", "Петров Алексей Иванович"],
    "Кардиолог": ["Смирнова Мария Олеговна", "Кузнецов Дмитрий Павлович"],
    "Невролог": ["Соколова Елена Викторовна", "Попов Андрей Николаевич"],
    "Педиатр": ["Волкова Наталья Дмитриевна", "Лебедев Сергей Алексеевич"],
    "Офтальмолог": ["Новикова Ольга Андреевна", "Морозов Илья Сергеевич"],
}

TIMES = [f"{hour:02d}:{minute:02d}" for hour in range(9, 18) for minute in (0, 30)]
STATUSES = ["Запланирован", "Пациент принят", "Отменён", "Пациент не явился"]


class AppointmentApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Запись на приём к врачу")
        self.geometry("1050x720")
        self.minsize(750, 550)

        self.records = []
        self.editing_id = None
        self.csv_path = os.path.join(BASE_DIR, "records.csv")

        self.create_widgets()
        self.load_records()
        self.refresh_table()

    def create_widgets(self):
        main = ttk.Frame(self, padding=8)
        main.pack(fill="both", expand=True)

        form_frame = ttk.LabelFrame(main, text="Данные пациента и приёма", padding=8)
        form_frame.pack(side="left", fill="y", padx=(0, 8))

        fields = ttk.Frame(form_frame)
        fields.pack(fill="x")

        ttk.Label(fields, text="Фамилия").grid(row=0, column=0, sticky="w", pady=2)
        self.surname = ttk.Entry(fields, width=28)
        self.surname.grid(row=1, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Имя").grid(row=0, column=1, sticky="w", pady=2)
        self.name = ttk.Entry(fields, width=28)
        self.name.grid(row=1, column=1, pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Отчество").grid(row=2, column=0, sticky="w", pady=2)
        self.patronymic = ttk.Entry(fields, width=28)
        self.patronymic.grid(row=3, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="ИИН").grid(row=2, column=1, sticky="w", pady=2)
        self.iin = ttk.Entry(fields, width=28)
        self.iin.grid(row=3, column=1, pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Дата рождения (ДД.ММ.ГГГГ)").grid(row=4, column=0, sticky="w", pady=2)
        self.birth_date = ttk.Entry(fields, width=28)
        self.birth_date.grid(row=5, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Номер телефона").grid(row=4, column=1, sticky="w", pady=2)
        self.phone = ttk.Entry(fields, width=28)
        self.phone.grid(row=5, column=1, pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Электронная почта").grid(row=6, column=0, sticky="w", pady=2)
        self.email = ttk.Entry(fields, width=28)
        self.email.grid(row=7, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Специальность").grid(row=6, column=1, sticky="w", pady=2)
        self.specialty = ttk.Combobox(fields, width=25, state="readonly", values=list(DOCTORS.keys()))
        self.specialty.grid(row=7, column=1, pady=(0, 5), sticky="ew")
        self.specialty.bind("<<ComboboxSelected>>", self.update_doctors)

        ttk.Label(fields, text="Врач").grid(row=8, column=0, sticky="w", pady=2)
        self.doctor = ttk.Combobox(fields, width=25, state="readonly")
        self.doctor.grid(row=9, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Дата приёма (ДД.ММ.ГГГГ)").grid(row=8, column=1, sticky="w", pady=2)
        self.appointment_date = ttk.Entry(fields, width=28)
        self.appointment_date.grid(row=9, column=1, pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Время").grid(row=10, column=0, sticky="w", pady=2)
        self.appointment_time = ttk.Combobox(fields, width=25, state="readonly", values=TIMES)
        self.appointment_time.grid(row=11, column=0, padx=(0, 8), pady=(0, 5), sticky="ew")

        ttk.Label(fields, text="Тип приёма").grid(row=10, column=1, sticky="w", pady=2)
        type_frame = ttk.Frame(fields)
        type_frame.grid(row=11, column=1, sticky="w", pady=(0, 5))
        self.appointment_type = tk.StringVar(value="Первичный")
        ttk.Radiobutton(type_frame, text="Первичный", variable=self.appointment_type,
                        value="Первичный").pack(side="left")
        ttk.Radiobutton(type_frame, text="Повторный", variable=self.appointment_type,
                        value="Повторный").pack(side="left", padx=(8, 0))

        ttk.Label(fields, text="Формат приёма").grid(row=12, column=0, sticky="w", pady=2)
        format_frame = ttk.Frame(fields)
        format_frame.grid(row=13, column=0, columnspan=2, sticky="w", pady=(0, 5))
        self.appointment_format = tk.StringVar(value="Очный")
        ttk.Radiobutton(format_frame, text="Очный", variable=self.appointment_format,
                        value="Очный").pack(side="left")
        ttk.Radiobutton(format_frame, text="Онлайн", variable=self.appointment_format,
                        value="Онлайн").pack(side="left", padx=(8, 0))

        ttk.Label(fields, text="Краткое описание жалоб").grid(row=14, column=0, sticky="w", pady=2)
        complaints_frame = ttk.Frame(fields)
        complaints_frame.grid(row=15, column=0, columnspan=2, sticky="ew")
        self.complaints = tk.Text(complaints_frame, width=55, height=5, wrap="word")
        self.complaints.pack(side="left", fill="x", expand=True)
        complaints_scroll = ttk.Scrollbar(complaints_frame, orient="vertical", command=self.complaints.yview)
        complaints_scroll.pack(side="right", fill="y")
        self.complaints.configure(yscrollcommand=complaints_scroll.set)
        self.complaints.bind("<<Modified>>", self.limit_complaints)
        self.char_count = tk.StringVar(value="0 / 300")
        ttk.Label(fields, textvariable=self.char_count).grid(row=16, column=1, sticky="e")

        buttons = ttk.Frame(form_frame)
        buttons.pack(fill="x", pady=(8, 0))
        self.save_button = ttk.Button(buttons, text="Записаться на приём", command=self.add_or_update)
        self.save_button.pack(side="left", padx=(0, 5))
        ttk.Button(buttons, text="Очистить", command=self.clear_form).pack(side="left")

        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)

        search_frame = ttk.LabelFrame(right, text="Поиск и фильтрация", padding=6)
        search_frame.pack(fill="x")

        ttk.Label(search_frame, text="ФИО пациента").grid(row=0, column=0, sticky="w")
        self.search_name = ttk.Entry(search_frame, width=20)
        self.search_name.grid(row=1, column=0, padx=(0, 5))
        ttk.Label(search_frame, text="ИИН").grid(row=0, column=1, sticky="w")
        self.search_iin = ttk.Entry(search_frame, width=14)
        self.search_iin.grid(row=1, column=1, padx=(0, 5))
        ttk.Label(search_frame, text="Врач").grid(row=0, column=2, sticky="w")
        self.filter_doctor = ttk.Combobox(search_frame, width=22, state="readonly")
        self.filter_doctor.grid(row=1, column=2, padx=(0, 5))
        ttk.Label(search_frame, text="Дата").grid(row=0, column=3, sticky="w")
        self.filter_date = ttk.Entry(search_frame, width=12)
        self.filter_date.grid(row=1, column=3, padx=(0, 5))
        ttk.Label(search_frame, text="Статус").grid(row=0, column=4, sticky="w")
        self.filter_status = ttk.Combobox(search_frame, width=16, state="readonly",
                                          values=[""] + STATUSES)
        self.filter_status.grid(row=1, column=4, padx=(0, 5))

        action_search = ttk.Frame(search_frame)
        action_search.grid(row=2, column=0, columnspan=5, pady=(6, 0), sticky="w")
        ttk.Button(action_search, text="Найти", command=self.search_records).pack(side="left")
        ttk.Button(action_search, text="Показать все", command=self.show_all).pack(side="left", padx=5)

        table_frame = ttk.Frame(right)
        table_frame.pack(fill="both", expand=True, pady=(8, 0))

        columns = ("patient", "doctor", "specialty", "date", "time", "format", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        headings = {
            "patient": ("Пациент", 180),
            "doctor": ("Врач", 170),
            "specialty": ("Специальность", 110),
            "date": ("Дата", 90),
            "time": ("Время", 70),
            "format": ("Формат", 75),
            "status": ("Статус", 120),
        }
        for column, (heading, width) in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=width, minwidth=width, anchor="w")

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        manage = ttk.Frame(right)
        manage.pack(fill="x", pady=(8, 0))
        ttk.Button(manage, text="Изменить выбранную запись", command=self.load_selected_for_edit).pack(side="left")
        ttk.Button(manage, text="Изменить статус", command=self.change_status).pack(side="left", padx=5)
        ttk.Button(manage, text="Отменить запись", command=self.cancel_selected).pack(side="left")
        ttk.Button(manage, text="Показать подробности", command=self.show_details).pack(side="left", padx=5)
        ttk.Button(manage, text="Удалить запись", command=self.delete_selected).pack(side="left")

    def update_doctors(self, event=None):
        specialty = self.specialty.get()
        doctors = DOCTORS.get(specialty, [])
        self.doctor.configure(values=doctors)
        self.doctor.set("")
        self.update_filter_doctors()

    def update_filter_doctors(self):
        all_doctors = [doctor for doctors in DOCTORS.values() for doctor in doctors]
        self.filter_doctor.configure(values=[""] + all_doctors)

    def limit_complaints(self, event=None):
        if self.complaints.edit_modified():
            text = self.complaints.get("1.0", "end-1c")
            if len(text) > 300:
                self.complaints.delete("1.0+300c", "end")
                text = self.complaints.get("1.0", "end-1c")
            self.char_count.set(f"{len(text)} / 300")
            self.complaints.edit_modified(False)

    def parse_date(self, value):
        return datetime.strptime(value.strip(), "%d.%m.%Y").date()

    def validate_form(self):
        surname = self.surname.get().strip()
        name = self.name.get().strip()
        patronymic = self.patronymic.get().strip()
        iin = self.iin.get().strip()
        birth_text = self.birth_date.get().strip()
        phone = self.phone.get().strip()
        email = self.email.get().strip()
        specialty = self.specialty.get().strip()
        doctor = self.doctor.get().strip()
        appointment_text = self.appointment_date.get().strip()

        if not surname or not name or not patronymic:
            raise ValueError("Фамилия, имя и отчество должны быть заполнены.")
        if not re.fullmatch(r"\d{12}", iin):
            raise ValueError("ИИН должен содержать ровно 12 цифр.")

        try:
            birth = self.parse_date(birth_text)
        except ValueError:
            raise ValueError("Дата рождения должна иметь формат ДД.ММ.ГГГГ.")
        today = date.today()
        if birth > today:
            raise ValueError("Дата рождения не может быть позже текущей даты.")
        age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        if age > 120:
            raise ValueError("Возраст пациента не может превышать 120 лет.")

        if not re.fullmatch(r"[0-9+()\s-]+", phone) or len(re.sub(r"\D", "", phone)) < 6:
            raise ValueError("Номер телефона содержит недопустимые символы или слишком короткий.")
        if "@" not in email or "." not in email:
            raise ValueError("Электронная почта должна содержать символы @ и точку.")
        if not specialty or not doctor:
            raise ValueError("Выберите специальность и врача.")

        try:
            appointment = self.parse_date(appointment_text)
        except ValueError:
            raise ValueError("Дата приёма должна иметь формат ДД.ММ.ГГГГ.")
        if appointment < today:
            raise ValueError("Прошедшая дата приёма недоступна.")
        if not self.appointment_time.get():
            raise ValueError("Выберите время приёма.")

        return {
            "surname": surname,
            "name": name,
            "patronymic": patronymic,
            "iin": iin,
            "birth_date": birth_text,
            "phone": phone,
            "email": email,
            "specialty": specialty,
            "doctor": doctor,
            "appointment_date": appointment_text,
            "time": self.appointment_time.get(),
            "type": self.appointment_type.get(),
            "format": self.appointment_format.get(),
            "complaints": self.complaints.get("1.0", "end-1c").strip(),
        }

    def add_or_update(self):
        try:
            data = self.validate_form()
        except ValueError as error:
            messagebox.showerror("Ошибка ввода", str(error))
            return

        if self.has_conflict(data):
            messagebox.showwarning(
                "Время занято",
                "У выбранного врача уже есть запись на эту дату и время.\n"
                "Пожалуйста, выберите другое свободное время.",
            )
            return

        if self.editing_id is not None:
            for record in self.records:
                if record["id"] == self.editing_id:
                    data["id"] = record["id"]
                    data["status"] = record["status"]
                    record.update(data)
                    break
            message = "Запись изменена."
        else:
            data["id"] = str(datetime.now().timestamp()).replace(".", "")
            data["status"] = "Запланирован"
            self.records.append(data)
            message = "Запись успешно зарегистрирована."

        if not self.save_records():
            return
        messagebox.showinfo("Успешно", message)
        self.clear_form()
        self.refresh_table()

    def has_conflict(self, data):
        for record in self.records:
            if (
                record["id"] != self.editing_id
                and record["doctor"] == data["doctor"]
                and record["appointment_date"] == data["appointment_date"]
                and record["time"] == data["time"]
                and record["status"] != "Отменён"
            ):
                return True
        return False

    def clear_form(self):
        for entry in (self.surname, self.name, self.patronymic, self.iin, self.birth_date,
                      self.phone, self.email, self.appointment_date):
            entry.delete(0, "end")
        self.specialty.set("")
        self.doctor.set("")
        self.appointment_time.set("")
        self.appointment_type.set("Первичный")
        self.appointment_format.set("Очный")
        self.complaints.delete("1.0", "end")
        self.char_count.set("0 / 300")
        self.editing_id = None
        self.save_button.configure(text="Записаться на приём")

    def refresh_table(self, records=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        source = self.records if records is None else records
        for record in source:
            iid = record["id"]
            patient = f"{record['surname']} {record['name']} {record['patronymic']}"
            self.tree.insert(
                "",
                "end",
                iid=iid,
                values=(
                    patient,
                    record["doctor"],
                    record["specialty"],
                    record["appointment_date"],
                    record["time"],
                    record["format"],
                    record["status"],
                ),
                tags=(record["status"],),
            )

        self.tree.tag_configure("Запланирован", background="#fff2cc")
        self.tree.tag_configure("Пациент принят", background="#d9ead3")
        self.tree.tag_configure("Отменён", background="#d9d9d9")
        self.tree.tag_configure("Пациент не явился", background="#f4cccc")

    def get_selected_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Выбор записи", "Выберите запись в таблице.")
            return None
        record_id = selection[0]
        for record in self.records:
            if record["id"] == record_id:
                return record
        return None

    def load_selected_for_edit(self):
        record = self.get_selected_record()
        if record is None:
            return
        self.clear_form()
        self.editing_id = record["id"]
        self.surname.insert(0, record["surname"])
        self.name.insert(0, record["name"])
        self.patronymic.insert(0, record["patronymic"])
        self.iin.insert(0, record["iin"])
        self.birth_date.insert(0, record["birth_date"])
        self.phone.insert(0, record["phone"])
        self.email.insert(0, record["email"])
        self.specialty.set(record["specialty"])
        self.update_doctors()
        self.doctor.set(record["doctor"])
        self.appointment_date.insert(0, record["appointment_date"])
        self.appointment_time.set(record["time"])
        self.appointment_type.set(record["type"])
        self.appointment_format.set(record["format"])
        self.complaints.insert("1.0", record["complaints"])
        self.limit_complaints()
        self.save_button.configure(text="Сохранить изменения")

    def cancel_selected(self):
        record = self.get_selected_record()
        if record is None:
            return
        if record["status"] == "Отменён":
            messagebox.showinfo("Отмена записи", "Запись уже отменена.")
            return
        if not messagebox.askyesno("Отмена записи", "Отменить выбранную запись?"):
            return
        record["status"] = "Отменён"
        if self.save_records():
            messagebox.showinfo("Отмена записи", "Статус записи изменён на «Отменён».")
            self.refresh_table()

    def change_status(self):
        record = self.get_selected_record()
        if record is None:
            return

        window = tk.Toplevel(self)
        window.title("Изменение статуса")
        window.transient(self)
        window.grab_set()
        window.resizable(False, False)

        ttk.Label(window, text="Новый статус").grid(row=0, column=0, padx=12, pady=(12, 4), sticky="w")
        status = ttk.Combobox(window, values=STATUSES, state="readonly", width=22)
        status.set(record["status"])
        status.grid(row=1, column=0, padx=12, pady=(0, 12))

        def save_status():
            record["status"] = status.get()
            if self.save_records():
                window.destroy()
                self.refresh_table()

        ttk.Button(window, text="Сохранить", command=save_status).grid(
            row=2, column=0, padx=12, pady=(0, 12), sticky="e"
        )

    def delete_selected(self):
        record = self.get_selected_record()
        if record is None:
            return
        if not messagebox.askyesno("Удаление записи", "Удалить выбранную запись без возможности восстановления?"):
            return
        self.records.remove(record)
        if self.save_records():
            messagebox.showinfo("Удаление", "Запись удалена.")
            self.refresh_table()

    def show_details(self):
        record = self.get_selected_record()
        if record is None:
            return
        window = tk.Toplevel(self)
        window.title("Подробные данные записи")
        window.geometry("520x470")
        window.transient(self)

        content = (
            f"Пациент: {record['surname']} {record['name']} {record['patronymic']}\n"
            f"ИИН: {record['iin']}\n"
            f"Дата рождения: {record['birth_date']}\n"
            f"Телефон: {record['phone']}\n"
            f"Email: {record['email']}\n\n"
            f"Специальность: {record['specialty']}\n"
            f"Врач: {record['doctor']}\n"
            f"Дата приёма: {record['appointment_date']}\n"
            f"Время: {record['time']}\n"
            f"Тип приёма: {record['type']}\n"
            f"Формат: {record['format']}\n"
            f"Статус: {record['status']}\n\n"
            f"Жалобы:\n{record['complaints'] or 'Не указаны'}"
        )
        text = tk.Text(window, wrap="word", padx=10, pady=10)
        text.insert("1.0", content)
        text.configure(state="disabled")
        text.pack(fill="both", expand=True, padx=8, pady=8)

    def search_records(self):
        name_query = self.search_name.get().strip().lower()
        iin_query = self.search_iin.get().strip()
        doctor_query = self.filter_doctor.get().strip()
        date_query = self.filter_date.get().strip()
        status_query = self.filter_status.get().strip()

        result = []
        for record in self.records:
            patient = f"{record['surname']} {record['name']} {record['patronymic']}".lower()
            if name_query and name_query not in patient:
                continue
            if iin_query and iin_query not in record["iin"]:
                continue
            if doctor_query and record["doctor"] != doctor_query:
                continue
            if date_query and record["appointment_date"] != date_query:
                continue
            if status_query and record["status"] != status_query:
                continue
            result.append(record)
        self.refresh_table(result)

    def show_all(self):
        self.search_name.delete(0, "end")
        self.search_iin.delete(0, "end")
        self.filter_doctor.set("")
        self.filter_date.delete(0, "end")
        self.filter_status.set("")
        self.refresh_table()

    def save_records(self):
        temp_path = self.csv_path + ".tmp"
        try:
            with open(temp_path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
                writer.writeheader()
                for record in self.records:
                    writer.writerow({column: record.get(column, "") for column in CSV_COLUMNS})
            os.replace(temp_path, self.csv_path)
            return True
        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка записи", f"Не удалось сохранить данные: {error}")
            return False

    def load_records(self):
        if not os.path.exists(self.csv_path):
            return
        try:
            with open(self.csv_path, "r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if not reader.fieldnames or not set(CSV_COLUMNS).issubset(set(reader.fieldnames)):
                    raise ValueError("Неверная структура CSV-файла.")
                self.records = []
                for row in reader:
                    record = {column: row.get(column, "") for column in CSV_COLUMNS}
                    if not record["id"]:
                        record["id"] = str(datetime.now().timestamp()).replace(".", "")
                    if record["status"] not in STATUSES:
                        record["status"] = "Запланирован"
                    self.records.append(record)
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror("Ошибка чтения", f"Не удалось загрузить сохранённые записи: {error}")
            self.records = []


if __name__ == "__main__":
    app = AppointmentApp()
    app.update_filter_doctors()
    app.mainloop()
