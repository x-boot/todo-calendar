import tkinter as tk
from tkinter import ttk
import json
from datetime import datetime, timedelta
import os

class TodoCalendarApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("待办事项日历")
        self.window.geometry("800x700")
        self.window.minsize(600, 500)

        self.todos_file = "todos.json"
        self.todos = {}
        self.current_date = datetime.now()
        self.selected_date = datetime.now()

        self.load_todos()
        self.create_widgets()
        self.update_calendar()
        self.update_todo_list()

    def load_todos(self):
        if os.path.exists(self.todos_file):
            try:
                with open(self.todos_file, 'r', encoding='utf-8') as f:
                    self.todos = json.load(f)
            except:
                self.todos = {}

    def save_todos(self):
        with open(self.todos_file, 'w', encoding='utf-8') as f:
            json.dump(self.todos, f, ensure_ascii=False, indent=2)

    def get_date_key(self, date):
        return date.strftime('%Y-%m-%d')

    def create_widgets(self):
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill='both', expand=True)

        calendar_frame = ttk.Frame(main_frame)
        calendar_frame.pack(fill='both', expand=True, padx=20, pady=20)

        header_frame = ttk.Frame(calendar_frame)
        header_frame.pack(fill='x', pady=(0, 10))

        self.month_label = ttk.Label(header_frame, font=('Arial', 16, 'bold'))
        self.month_label.pack(side='left', padx=10)

        ttk.Button(header_frame, text='◀', width=3, command=self.prev_month).pack(side='left')
        ttk.Button(header_frame, text='今', width=3, command=self.go_to_today).pack(side='left', padx=5)
        ttk.Button(header_frame, text='▶', width=3, command=self.next_month).pack(side='left')

        weekdays_frame = ttk.Frame(calendar_frame)
        weekdays_frame.pack(fill='x')
        weekdays = ['日', '一', '二', '三', '四', '五', '六']
        for day in weekdays:
            label = ttk.Label(weekdays_frame, text=day, font=('Arial', 10, 'bold'),
                            width=6, anchor='center')
            label.pack(side='left', padx=2, pady=5)

        self.calendar_frame = ttk.Frame(calendar_frame)
        self.calendar_frame.pack(fill='both', expand=True)

        separator = ttk.Separator(main_frame, orient='horizontal')
        separator.pack(fill='x', padx=20)

        todo_frame = ttk.Frame(main_frame)
        todo_frame.pack(fill='both', expand=True, padx=20, pady=20)

        todo_header = ttk.Frame(todo_frame)
        todo_header.pack(fill='x', pady=(0, 10))

        self.todo_title = ttk.Label(todo_header, text='待办事项  （双击空白行新增，双击项目修改）', font=('Arial', 12))
        self.todo_title.pack(side='left')

        self.date_label = ttk.Label(todo_header, text='', font=('Arial', 10))
        self.date_label.pack(side='right')

        list_frame = ttk.Frame(todo_frame)
        list_frame.pack(fill='both', expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')

        self.todo_listbox = tk.Listbox(list_frame, font=('Arial', 12),
                                       yscrollcommand=scrollbar.set,
                                       selectmode='single',
                                       activestyle='none',
                                       selectbackground='#667eea',
                                       selectforeground='white')
        self.todo_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.todo_listbox.yview)

        self.todo_listbox.bind('<Double-Button-1>', lambda e: self.handle_double_click())
        self.todo_listbox.bind('<Button-3>', lambda e: self.show_context_menu(e))

        self.context_menu = tk.Menu(self.window, tearoff=0)
        self.context_menu.add_command(label='完成/取消', command=self.toggle_todo)
        self.context_menu.add_command(label='删除', command=self.delete_todo)

    def update_calendar(self):
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()

        year = self.current_date.year
        month = self.current_date.month

        self.month_label.config(text=f'{year}年 {month}月')

        first_day = datetime(year, month, 1)
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)

        start_weekday = first_day.weekday()
        days_in_month = last_day.day

        today = datetime.now()
        selected_key = self.get_date_key(self.selected_date)

        row = 0
        col = 0

        if start_weekday > 0:
            prev_month = datetime(year, month, 1) - timedelta(days=1)
            for i in range(start_weekday):
                cell = tk.Frame(self.calendar_frame, bg='#e0e0e0', relief='solid', bd=1)
                cell.grid(row=row, column=col, padx=1, pady=1, sticky='nsew')
                label = tk.Label(cell, text=prev_month.day - start_weekday + i + 1,
                                font=('Arial', 9), fg='gray', bg='#e8e8e8')
                label.pack(fill='both', expand=True)
                col += 1

        for day in range(1, days_in_month + 1):
            date = datetime(year, month, day)
            date_key = self.get_date_key(date)

            is_today = date_key == self.get_date_key(today)
            is_selected = date_key == selected_key
            has_todos = date_key in self.todos and len(self.todos[date_key]) > 0

            if is_selected:
                bg_color = '#667eea'
                fg_color = 'white'
                label_bg = '#7b8fed'
            elif is_today:
                bg_color = '#d0d0d0'
                fg_color = 'black'
                label_bg = '#d8d8d8'
            else:
                bg_color = '#f5f5f5'
                fg_color = 'black'
                label_bg = '#fafafa'

            cell = tk.Frame(self.calendar_frame, bg=bg_color, relief='solid', bd=1)
            cell.grid(row=row, column=col, padx=1, pady=1, sticky='nsew')

            btn_text = str(day) + (' ★' if has_todos else '')

            btn = tk.Button(cell, text=btn_text,
                          bg=label_bg, fg=fg_color,
                          relief='flat', font=('Arial', 11, 'bold'),
                          bd=0, pady=5,
                          command=lambda d=date: self.select_date(d))
            btn.pack(fill='both', expand=True)

            col += 1
            if col > 6:
                col = 0
                row += 1

        remaining_cells = 42 - (start_weekday + days_in_month)
        if remaining_cells > 0:
            for i in range(remaining_cells):
                cell = tk.Frame(self.calendar_frame, bg='#e0e0e0', relief='solid', bd=1)
                cell.grid(row=row, column=col, padx=1, pady=1, sticky='nsew')
                label = tk.Label(cell, text=i + 1,
                                font=('Arial', 9), fg='gray', bg='#e8e8e8')
                label.pack(fill='both', expand=True)
                col += 1
                if col > 6:
                    col = 0
                    row += 1

    def prev_month(self):
        self.current_date = datetime(self.current_date.year, self.current_date.month - 1, 1)
        self.update_calendar()

    def next_month(self):
        self.current_date = datetime(self.current_date.year, self.current_date.month + 1, 1)
        self.update_calendar()

    def go_to_today(self):
        self.current_date = datetime.now()
        self.selected_date = datetime.now()
        self.update_calendar()
        self.update_todo_list()

    def select_date(self, date):
        self.selected_date = date
        self.current_date = datetime(date.year, date.month, 1)
        self.update_calendar()
        self.update_todo_list()

    def update_todo_list(self):
        self.todo_listbox.delete(0, 'end')

        date_key = self.get_date_key(self.selected_date)
        date_str = self.selected_date.strftime('%Y年%m月%d日 %A')
        self.date_label.config(text=date_str)

        if date_key not in self.todos or len(self.todos[date_key]) == 0:
            self.todo_listbox.insert(0, '（双击此处添加待办事项）')
            self.todo_listbox.itemconfig(0, fg='#999999')
        else:
            for i, todo in enumerate(self.todos[date_key]):
                status = '✓' if todo['completed'] else '○'
                text = f'{status} {todo["text"]}'
                self.todo_listbox.insert('end', text)
                if todo['completed']:
                    self.todo_listbox.itemconfig('end', fg='#999999')

            self.todo_listbox.insert('end', '')
            self.todo_listbox.insert('end', '（双击此处添加待办事项）')
            self.todo_listbox.itemconfig('end', fg='#999999')

    def handle_double_click(self):
        selection = self.todo_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        date_key = self.get_date_key(self.selected_date)

        if date_key not in self.todos or len(self.todos[date_key]) == 0:
            self.start_add_new()
        elif index == 0:
            self.start_add_new()
        elif index < len(self.todos[date_key]):
            self.start_edit(index)
        else:
            self.start_add_new()

    def start_add_new(self):
        edit_window = tk.Toplevel(self.window)
        edit_window.title('新增待办事项')
        edit_window.geometry('500x80')
        edit_window.transient(self.window)
        edit_window.grab_set()

        entry = ttk.Entry(edit_window, font=('Arial', 12))
        entry.pack(fill='x', padx=20, pady=15, ipady=5)
        entry.focus()

        def save_new():
            text = entry.get().strip()
            if text:
                date_key = self.get_date_key(self.selected_date)
                if date_key not in self.todos:
                    self.todos[date_key] = []

                self.todos[date_key].append({
                    'text': text,
                    'completed': False
                })

                self.save_todos()
                self.update_calendar()
                self.update_todo_list()
            edit_window.destroy()

        entry.bind('<Return>', lambda e: save_new())
        entry.bind('<Escape>', lambda e: edit_window.destroy())

        ttk.Button(edit_window, text='保存', command=save_new).pack(side='left', padx=(15, 5), pady=(0, 15))

    def start_edit(self, index):
        date_key = self.get_date_key(self.selected_date)
        todo = self.todos[date_key][index]

        edit_window = tk.Toplevel(self.window)
        edit_window.title('编辑待办事项')
        edit_window.geometry('500x80')
        edit_window.transient(self.window)
        edit_window.grab_set()

        entry = ttk.Entry(edit_window, font=('Arial', 12))
        entry.pack(fill='x', padx=20, pady=15, ipady=5)
        entry.insert(0, todo['text'])
        entry.select_range(0, 'end')
        entry.focus()

        def save_edit():
            new_text = entry.get().strip()
            if new_text:
                todo['text'] = new_text
                self.save_todos()
                self.update_calendar()
                self.update_todo_list()
            edit_window.destroy()

        entry.bind('<Return>', lambda e: save_edit())
        entry.bind('<Escape>', lambda e: edit_window.destroy())

        ttk.Button(edit_window, text='保存', command=save_edit).pack(side='left', padx=(15, 5), pady=(0, 15))
        ttk.Button(edit_window, text='删除', command=lambda: [self.delete_todo_at_index(index), edit_window.destroy()]).pack(side='left', padx=5, pady=(0, 15))

    def delete_todo_at_index(self, index):
        date_key = self.get_date_key(self.selected_date)
        del self.todos[date_key][index]

        if len(self.todos[date_key]) == 0:
            del self.todos[date_key]

        self.save_todos()
        self.update_calendar()
        self.update_todo_list()

    def toggle_todo(self):
        selection = self.todo_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        date_key = self.get_date_key(self.selected_date)

        if date_key in self.todos and index < len(self.todos[date_key]):
            self.todos[date_key][index]['completed'] = not self.todos[date_key][index]['completed']
            self.save_todos()
            self.update_calendar()
            self.update_todo_list()

    def delete_todo(self):
        selection = self.todo_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        date_key = self.get_date_key(self.selected_date)

        if date_key in self.todos and index < len(self.todos[date_key]):
            del self.todos[date_key][index]

            if len(self.todos[date_key]) == 0:
                del self.todos[date_key]

            self.save_todos()
            self.update_calendar()
            self.update_todo_list()

    def show_context_menu(self, event):
        selection = self.todo_listbox.curselection()
        if selection:
            index = selection[0]
            date_key = self.get_date_key(self.selected_date)
            if date_key in self.todos and index < len(self.todos[date_key]):
                self.context_menu.post(event.x_root, event.y_root)

    def run(self):
        self.window.mainloop()

if __name__ == '__main__':
    app = TodoCalendarApp()
    app.run()
