from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from datetime import datetime, timedelta
import calendar
import sqlite3
import os

# Настройки окна
Window.size = (400, 700)
Window.clearcolor = get_color_from_hex('#f5f5f5')

# Цветовая схема
COLORS = {
    'primary': '#2196F3',
    'success': '#4CAF50',
    'danger': '#F44336',
    'warning': '#FF9800',
    'dark': '#333333',
    'light': '#f5f5f5',
    'white': '#ffffff',
    'gray': '#9e9e9e',
    'income': '#4CAF50',
    'expense': '#F44336'
}

class DateUtils:
    @staticmethod
    def get_days_in_month(year=None, month=None):
        """Возвращает количество дней в указанном месяце"""
        if year is None or month is None:
            now = datetime.now()
            year = now.year
            month = now.month
        return calendar.monthrange(year, month)[1]
    
    @staticmethod
    def get_day_of_month():
        """Возвращает текущий день месяца"""
        return datetime.now().day
    
    @staticmethod
    def get_month_progress():
        """Возвращает прогресс месяца в процентах"""
        now = datetime.now()
        days_in_month = DateUtils.get_days_in_month(now.year, now.month)
        return (now.day / days_in_month) * 100
    
    @staticmethod
    def get_remaining_days():
        """Возвращает оставшиеся дни в месяце"""
        now = datetime.now()
        days_in_month = DateUtils.get_days_in_month(now.year, now.month)
        return days_in_month - now.day
    
    @staticmethod
    def format_month_year(date=None):
        """Форматирует месяц и год для отображения"""
        if date is None:
            date = datetime.now()
        
        months = {
            1: 'Январь', 2: 'Февраль', 3: 'Март',
            4: 'Апрель', 5: 'Май', 6: 'Июнь',
            7: 'Июль', 8: 'Август', 9: 'Сентябрь',
            10: 'Октябрь', 11: 'Ноябрь', 12: 'Декабрь'
        }
        return f"{months[date.month]} {date.year}"

# База данных
class Database:
    def __init__(self):
        if not os.path.exists('data'):
            os.makedirs('data')
            
        self.conn = sqlite3.connect('data/salary.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # Проверяем существование таблицы settings
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='settings'")
        table_exists = self.cursor.fetchone()
        
        if not table_exists:
            # Создаем новую таблицу с нужными колонками
            self.cursor.execute('''
                CREATE TABLE settings (
                    id INTEGER PRIMARY KEY,
                    monthly_salary REAL DEFAULT 0,
                    currency TEXT DEFAULT 'RUB',
                    work_days INTEGER DEFAULT 22,
                    work_hours INTEGER DEFAULT 8,
                    consider_weekends BOOLEAN DEFAULT 0
                )
            ''')
            # Вставляем начальные настройки
            self.cursor.execute("INSERT INTO settings (monthly_salary, work_days, work_hours, consider_weekends) VALUES (0, 22, 8, 0)")
        else:
            # Проверяем существование колонок
            self.cursor.execute("PRAGMA table_info(settings)")
            columns = [column[1] for column in self.cursor.fetchall()]
            
            # Добавляем отсутствующие колонки
            if 'work_days' not in columns:
                self.cursor.execute("ALTER TABLE settings ADD COLUMN work_days INTEGER DEFAULT 22")
            if 'work_hours' not in columns:
                self.cursor.execute("ALTER TABLE settings ADD COLUMN work_hours INTEGER DEFAULT 8")
            if 'consider_weekends' not in columns:
                self.cursor.execute("ALTER TABLE settings ADD COLUMN consider_weekends BOOLEAN DEFAULT 0")
        
        # Таблица расходов
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL,
                category TEXT,
                description TEXT,
                date TEXT,
                month_year TEXT
            )
        ''')
        
        self.conn.commit()
    
    def get_settings(self):
        self.cursor.execute("SELECT monthly_salary, work_days, work_hours, consider_weekends FROM settings WHERE id=1")
        result = self.cursor.fetchone()
        if result:
            return result
        return (0, 22, 8, 0)
    
    def update_salary(self, salary):
        self.cursor.execute("UPDATE settings SET monthly_salary=? WHERE id=1", (salary,))
        self.conn.commit()
    
    def update_work_settings(self, days, hours, consider_weekends):
        self.cursor.execute("UPDATE settings SET work_days=?, work_hours=?, consider_weekends=? WHERE id=1", 
                           (days, hours, consider_weekends))
        self.conn.commit()
    
    def add_expense(self, amount, category, description):
        now = datetime.now()
        month_year = now.strftime("%Y-%m")
        date = now.strftime("%Y-%m-%d %H:%M")
        
        self.cursor.execute('''
            INSERT INTO expenses (amount, category, description, date, month_year)
            VALUES (?, ?, ?, ?, ?)
        ''', (amount, category, description, date, month_year))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_month_expenses(self, month_year=None):
        if not month_year:
            month_year = datetime.now().strftime("%Y-%m")
        
        self.cursor.execute('''
            SELECT amount, category, description, date, id 
            FROM expenses 
            WHERE month_year=?
            ORDER BY date DESC
        ''', (month_year,))
        return self.cursor.fetchall()
    
    def delete_expense(self, expense_id):
        self.cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
        self.conn.commit()
    
    def get_total_expenses(self, month_year=None):
        if not month_year:
            month_year = datetime.now().strftime("%Y-%m")
        
        self.cursor.execute('''
            SELECT SUM(amount) FROM expenses WHERE month_year=?
        ''', (month_year,))
        result = self.cursor.fetchone()[0]
        return result if result else 0
    
    def get_expenses_by_category(self, month_year=None):
        if not month_year:
            month_year = datetime.now().strftime("%Y-%m")
        
        self.cursor.execute('''
            SELECT category, SUM(amount) as total, COUNT(*) as count
            FROM expenses 
            WHERE month_year=?
            GROUP BY category
            ORDER BY total DESC
        ''', (month_year,))
        return self.cursor.fetchall()
    
    def get_daily_expenses(self, month_year=None):
        """Получает расходы по дням для графика"""
        if not month_year:
            month_year = datetime.now().strftime("%Y-%m")
        
        self.cursor.execute('''
            SELECT substr(date, 9, 2) as day, SUM(amount) as total
            FROM expenses 
            WHERE month_year=?
            GROUP BY day
            ORDER BY day
        ''', (month_year,))
        return self.cursor.fetchall()
    
    def close(self):
        self.conn.close()

# Кастомные виджеты
class Card(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(15)
        self.spacing = dp(10)
        
        with self.canvas.before:
            Color(rgba=get_color_from_hex('#ffffff') + [1])
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class ProgressBarWithLabel(BoxLayout):
    def __init__(self, value=0, max=100, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(50)
        self.spacing = dp(5)
        
        # Прогресс бар
        self.progress = ProgressBar(
            value=value,
            max=max,
            size_hint_y=0.6
        )
        
        # Метка с процентами
        self.label = Label(
            text=f"{value:.1f}%",
            size_hint_y=0.4,
            color=get_color_from_hex(COLORS['dark']),
            font_size=sp(12)
        )
        
        self.add_widget(self.progress)
        self.add_widget(self.label)
    
    def update(self, value):
        self.progress.value = value
        self.label.text = f"{value:.1f}%"

class CategoryItem(BoxLayout):
    def __init__(self, category, amount, percent, color, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(50)
        self.spacing = dp(10)
        self.padding = [dp(10), dp(5)]
        
        # Цветной индикатор
        color_box = BoxLayout(size_hint_x=0.1)
        with color_box.canvas:
            Color(rgba=get_color_from_hex(color) + [1])
            color_box.rect = RoundedRectangle(pos=color_box.pos, size=color_box.size, radius=[dp(5)])
        
        color_box.bind(pos=self.update_color_rect, size=self.update_color_rect)
        
        # Название категории
        name_label = Label(
            text=category,
            size_hint_x=0.4,
            halign='left',
            color=get_color_from_hex(COLORS['dark'])
        )
        
        # Сумма
        amount_label = Label(
            text=f"{amount:,.0f} ₽",
            size_hint_x=0.25,
            color=get_color_from_hex(COLORS['expense']),
            bold=True
        )
        
        # Процент
        percent_label = Label(
            text=f"{percent}%",
            size_hint_x=0.25,
            color=get_color_from_hex(COLORS['gray'])
        )
        
        self.add_widget(color_box)
        self.add_widget(name_label)
        self.add_widget(amount_label)
        self.add_widget(percent_label)
        
        # Сохраняем ссылку на rect
        self.color_rect = color_box.rect
    
    def update_color_rect(self, instance, value):
        if hasattr(self, 'color_rect'):
            self.color_rect.pos = instance.pos
            self.color_rect.size = instance.size

class ExpenseItem(BoxLayout):
    def __init__(self, expense_id, amount, category, description, date, on_delete, **kwargs):
        super().__init__(**kwargs)
        self.expense_id = expense_id
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(70)
        self.spacing = dp(10)
        self.padding = [dp(15), dp(10)]
        
        with self.canvas.before:
            Color(rgba=get_color_from_hex('#f8f9fa') + [1])
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(8)])
        
        self.bind(pos=self.update_rect, size=self.update_rect)
        
        # Информация
        info_layout = BoxLayout(orientation='vertical', size_hint_x=0.6)
        
        cat_label = Label(
            text=f"[b]{category}[/b]",
            markup=True,
            halign='left',
            size_hint_y=0.4,
            color=get_color_from_hex(COLORS['dark'])
        )
        
        desc_label = Label(
            text=description,
            halign='left',
            size_hint_y=0.3,
            color=get_color_from_hex(COLORS['gray']),
            font_size=sp(12)
        )
        
        date_label = Label(
            text=date.split()[0],
            halign='left',
            size_hint_y=0.3,
            color=get_color_from_hex(COLORS['gray']),
            font_size=sp(11)
        )
        
        info_layout.add_widget(cat_label)
        info_layout.add_widget(desc_label)
        info_layout.add_widget(date_label)
        
        # Сумма и кнопка удаления
        right_layout = BoxLayout(orientation='vertical', size_hint_x=0.4)
        
        amount_label = Label(
            text=f"{amount:,.0f} ₽",
            color=get_color_from_hex(COLORS['expense']),
            bold=True,
            size_hint_y=0.5
        )
        
        delete_btn = Button(
            text='✕',
            size_hint_y=0.5,
            background_color=get_color_from_hex('#ff4444'),
            background_normal='',
            color=get_color_from_hex('#ffffff'),
            font_size=sp(16)
        )
        delete_btn.bind(on_press=lambda x: on_delete(self.expense_id))
        
        right_layout.add_widget(amount_label)
        right_layout.add_widget(delete_btn)
        
        self.add_widget(info_layout)
        self.add_widget(right_layout)
    
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# Главный экран
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = App.get_running_app().db
        self.per_second = 0
        self.setup_ui()
        self.update_data()
        Clock.schedule_interval(self.update_counter, 1)
    
    def setup_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        header = BoxLayout(size_hint_y=0.1, spacing=10)
        
        title = Label(
            text='💰 Money Tracker',
            font_size=sp(24),
            bold=True,
            color=get_color_from_hex(COLORS['primary']),
            halign='left',
            size_hint_x=0.7
        )
        
        self.date_label = Label(
            text=datetime.now().strftime("%d.%m.%Y"),
            color=get_color_from_hex(COLORS['gray']),
            size_hint_x=0.3,
            halign='right'
        )
        
        header.add_widget(title)
        header.add_widget(self.date_label)
        main_layout.add_widget(header)
        
        # Информация о месяце
        month_info = BoxLayout(size_hint_y=0.08, spacing=10)
        
        self.month_label = Label(
            text=DateUtils.format_month_year(),
            color=get_color_from_hex(COLORS['dark']),
            size_hint_x=0.5,
            halign='left',
            bold=True
        )
        
        self.days_label = Label(
            text=f"День {DateUtils.get_day_of_month()}/{DateUtils.get_days_in_month()}",
            color=get_color_from_hex(COLORS['gray']),
            size_hint_x=0.5,
            halign='right'
        )
        
        month_info.add_widget(self.month_label)
        month_info.add_widget(self.days_label)
        main_layout.add_widget(month_info)
        
        # Прогресс месяца
        self.progress_bar = ProgressBarWithLabel(
            value=DateUtils.get_month_progress(),
            max=100,
            size_hint_y=0.08
        )
        main_layout.add_widget(self.progress_bar)
        
        # Карточка с зарплатой
        salary_card = Card(size_hint_y=0.2)
        
        salary_card.add_widget(Label(
            text='Месячная зарплата',
            color=get_color_from_hex(COLORS['gray']),
            size_hint_y=0.25
        ))
        
        self.salary_label = Label(
            text='0 ₽',
            font_size=sp(36),
            bold=True,
            color=get_color_from_hex(COLORS['primary']),
            size_hint_y=0.5
        )
        salary_card.add_widget(self.salary_label)
        
        # Ввод зарплаты
        input_layout = BoxLayout(size_hint_y=0.25, spacing=10)
        self.salary_input = TextInput(
            hint_text='Новая зарплата',
            input_filter='float',
            multiline=False,
            background_color=get_color_from_hex('#ffffff'),
            foreground_color=get_color_from_hex(COLORS['dark']),
            size_hint_x=0.6
        )
        save_btn = Button(
            text='Сохранить',
            background_color=get_color_from_hex(COLORS['primary']),
            background_normal='',
            color=get_color_from_hex('#ffffff'),
            size_hint_x=0.4
        )
        save_btn.bind(on_press=self.save_salary)
        
        input_layout.add_widget(self.salary_input)
        input_layout.add_widget(save_btn)
        salary_card.add_widget(input_layout)
        
        main_layout.add_widget(salary_card)
        
        # Карточка с текущим заработком
        earnings_card = Card(size_hint_y=0.18)
        
        earnings_card.add_widget(Label(
            text='Заработано сегодня',
            color=get_color_from_hex(COLORS['gray']),
            size_hint_y=0.3
        ))
        
        self.earnings_label = Label(
            text='0.00 ₽',
            font_size=sp(32),
            bold=True,
            color=get_color_from_hex(COLORS['success']),
            size_hint_y=0.4
        )
        earnings_card.add_widget(self.earnings_label)
        
        self.per_second_label = Label(
            text='0.00 ₽/сек',
            color=get_color_from_hex(COLORS['gray']),
            size_hint_y=0.3
        )
        earnings_card.add_widget(self.per_second_label)
        
        main_layout.add_widget(earnings_card)
        
        # Карточка с расходами
        expenses_card = Card(size_hint_y=0.15)
        expenses_layout = BoxLayout(orientation='horizontal')
        
        left_expense = BoxLayout(orientation='vertical')
        left_expense.add_widget(Label(
            text='Расходы за месяц',
            color=get_color_from_hex(COLORS['gray']),
            size_hint_y=0.4
        ))
        self.expenses_label = Label(
            text='0 ₽',
            font_size=sp(20),
            bold=True,
            color=get_color_from_hex(COLORS['expense']),
            size_hint_y=0.6
        )
        left_expense.add_widget(self.expenses_label)
        
        right_expense = BoxLayout(orientation='vertical')
        right_expense.add_widget(Label(
            text='Остаток',
            color=get_color_from_hex(COLORS['gray']),
            size_hint_y=0.4
        ))
        self.balance_label = Label(
            text='0 ₽',
            font_size=sp(20),
            bold=True,
            color=get_color_from_hex(COLORS['success']),
            size_hint_y=0.6
        )
        right_expense.add_widget(self.balance_label)
        
        expenses_layout.add_widget(left_expense)
        expenses_layout.add_widget(right_expense)
        expenses_card.add_widget(expenses_layout)
        
        main_layout.add_widget(expenses_card)
        
        # Рекомендация по дневному бюджету
        self.daily_budget_label = Label(
            text='Рекомендуемый дневной бюджет: 0 ₽',
            size_hint_y=0.05,
            color=get_color_from_hex(COLORS['gray']),
            font_size=sp(12)
        )
        main_layout.add_widget(self.daily_budget_label)
        
        # Кнопки навигации
        nav_layout = BoxLayout(size_hint_y=0.1, spacing=10)
        
        buttons = [
            ('📊 Расходы', COLORS['danger'], 'expenses'),
            ('📈 Аналитика', COLORS['warning'], 'analytics'),
            ('⚙️ Настройки', COLORS['dark'], 'settings')
        ]
        
        for text, color, screen in buttons:
            btn = Button(
                text=text,
                background_color=get_color_from_hex(color),
                background_normal='',
                color=get_color_from_hex('#ffffff'),
                font_size=sp(14)
            )
            btn.bind(on_press=lambda x, s=screen: setattr(self.manager, 'current', s))
            nav_layout.add_widget(btn)
        
        main_layout.add_widget(nav_layout)
        
        self.add_widget(main_layout)
    
    def update_counter(self, dt):
        self.update_earnings()
        # Обновляем дату каждый день
        now = datetime.now()
        if now.hour == 0 and now.minute == 0 and now.second == 0:
            self.date_label.text = now.strftime("%d.%m.%Y")
            self.days_label.text = f"День {now.day}/{DateUtils.get_days_in_month()}"
            self.progress_bar.update(DateUtils.get_month_progress())
    
    def update_data(self):
        settings = self.db.get_settings()
        if settings:
            salary = settings[0]
            self.salary_label.text = f"{salary:,.0f} ₽"
            
            # Расчет в секунду с учетом реальных дней в месяце
            if salary > 0:
                days_in_month = DateUtils.get_days_in_month()
                
                if settings[3]:  # consider_weekends
                    # Считаем все дни
                    total_seconds = days_in_month * 24 * 3600
                else:
                    # Считаем только рабочие дни
                    work_days = settings[1] or 22
                    work_hours = settings[2] or 8
                    total_seconds = work_days * work_hours * 3600
                
                self.per_second = salary / total_seconds if total_seconds > 0 else 0
                
                work_type = "все дни" if settings[3] else "рабочее время"
                self.per_second_label.text = f"{self.per_second:.2f} ₽/сек ({work_type})"
        
        # Обновляем расходы
        total_expenses = self.db.get_total_expenses()
        self.expenses_label.text = f"{total_expenses:,.0f} ₽"
        
        if settings and settings[0] > 0:
            balance = settings[0] - total_expenses
            self.balance_label.text = f"{balance:,.0f} ₽"
            self.balance_label.color = get_color_from_hex(COLORS['success'] if balance >= 0 else COLORS['danger'])
            
            # Расчет дневного бюджета
            remaining_days = DateUtils.get_remaining_days()
            if remaining_days > 0 and balance > 0:
                daily_budget = balance / remaining_days
                self.daily_budget_label.text = f"💰 Рекомендуемый дневной бюджет: {daily_budget:,.0f} ₽"
                self.daily_budget_label.color = get_color_from_hex(COLORS['success'])
            elif balance <= 0:
                self.daily_budget_label.text = "⚠️ Бюджет превышен!"
                self.daily_budget_label.color = get_color_from_hex(COLORS['danger'])
    
    def update_earnings(self):
        settings = self.db.get_settings()
        if settings and settings[0] > 0 and self.per_second > 0:
            now = datetime.now()
            
            if settings[3]:  # consider_weekends
                # Считаем все время
                month_start = datetime(now.year, now.month, 1)
                seconds_passed = (now - month_start).total_seconds()
                earned = seconds_passed * self.per_second
                self.earnings_label.text = f"{earned:.2f} ₽"
            else:
                # Считаем только рабочее время (9:00-18:00 в будни)
                if now.weekday() < 5:  # Пн-Пт
                    work_start = datetime(now.year, now.month, now.day, 9, 0)
                    work_end = datetime(now.year, now.month, now.day, 18, 0)
                    
                    if work_start <= now <= work_end:
                        work_seconds_today = (now - work_start).total_seconds()
                        earned = work_seconds_today * self.per_second
                        self.earnings_label.text = f"{earned:.2f} ₽"
                        self.earnings_label.color = get_color_from_hex(COLORS['success'])
                    else:
                        self.earnings_label.text = "0.00 ₽"
                        self.earnings_label.color = get_color_from_hex(COLORS['gray'])
                else:
                    self.earnings_label.text = "0.00 ₽ (выходной)"
                    self.earnings_label.color = get_color_from_hex(COLORS['gray'])
    
    def save_salary(self, instance):
        try:
            salary = float(self.salary_input.text)
            self.db.update_salary(salary)
            self.salary_input.text = ''
            self.update_data()
        except ValueError:
            pass
    
    def on_enter(self):
        self.update_data()
        self.progress_bar.update(DateUtils.get_month_progress())

# Экран расходов
class ExpensesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = App.get_running_app().db
        self.setup_ui()
    
    def setup_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        header = BoxLayout(size_hint_y=0.1)
        header.add_widget(Label(
            text='📝 Мои расходы',
            font_size=sp(24),
            bold=True,
            color=get_color_from_hex(COLORS['danger']),
            halign='left'
        ))
        main_layout.add_widget(header)
        
        # Информация о месяце
        self.month_header = Label(
            text=DateUtils.format_month_year(),
            size_hint_y=0.05,
            color=get_color_from_hex(COLORS['dark']),
            bold=True
        )
        main_layout.add_widget(self.month_header)
        
        # Форма добавления
        form_card = Card(size_hint_y=0.3)
        form_layout = BoxLayout(orientation='vertical', spacing=10)
        
        self.amount_input = TextInput(
            hint_text='Сумма',
            input_filter='float',
            multiline=False,
            background_color=get_color_from_hex('#ffffff')
        )
        
        self.category_input = TextInput(
            hint_text='Категория (еда, транспорт, развлечения...)',
            multiline=False,
            background_color=get_color_from_hex('#ffffff')
        )
        
        self.desc_input = TextInput(
            hint_text='Описание',
            multiline=False,
            background_color=get_color_from_hex('#ffffff')
        )
        
        add_btn = Button(
            text='➕ Добавить расход',
            background_color=get_color_from_hex(COLORS['danger']),
            background_normal='',
            color=get_color_from_hex('#ffffff'),
            size_hint_y=0.3
        )
        add_btn.bind(on_press=self.add_expense)
        
        form_layout.add_widget(self.amount_input)
        form_layout.add_widget(self.category_input)
        form_layout.add_widget(self.desc_input)
        form_layout.add_widget(add_btn)
        
        form_card.add_widget(form_layout)
        main_layout.add_widget(form_card)
        
        # Статистика
        stats_card = Card(size_hint_y=0.1)
        stats_layout = BoxLayout(orientation='horizontal')
        
        self.total_label = Label(
            text='Всего: 0 ₽',
            color=get_color_from_hex(COLORS['expense']),
            bold=True
        )
        
        self.count_label = Label(
            text='Кол-во: 0',
            color=get_color_from_hex(COLORS['gray'])
        )
        
        stats_layout.add_widget(self.total_label)
        stats_layout.add_widget(self.count_label)
        stats_card.add_widget(stats_layout)
        
        main_layout.add_widget(stats_card)
        
        # Список расходов
        scroll = ScrollView(size_hint_y=0.35)
        self.expenses_list = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.expenses_list.bind(minimum_height=self.expenses_list.setter('height'))
        scroll.add_widget(self.expenses_list)
        main_layout.add_widget(scroll)
        
        # Кнопка назад
        back_btn = Button(
            text='← На главную',
            size_hint_y=0.1,
            background_color=get_color_from_hex(COLORS['dark']),
            background_normal='',
            color=get_color_from_hex('#ffffff')
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        main_layout.add_widget(back_btn)
        
        self.add_widget(main_layout)
    
    def on_enter(self):
        self.load_expenses()
        self.month_header.text = DateUtils.format_month_year()
    
    def load_expenses(self):
        self.expenses_list.clear_widgets()
        expenses = self.db.get_month_expenses()
        
        total = 0
        for amount, category, description, date, expense_id in expenses:
            total += amount
            item = ExpenseItem(expense_id, amount, category, description, date, self.delete_expense)
            self.expenses_list.add_widget(item)
        
        self.total_label.text = f'Всего: {total:,.0f} ₽'
        self.count_label.text = f'Кол-во: {len(expenses)}'
    
    def add_expense(self, instance):
        try:
            amount = float(self.amount_input.text)
            category = self.category_input.text.strip()
            description = self.desc_input.text.strip()
            
            if amount > 0 and category and description:
                self.db.add_expense(amount, category, description)
                
                self.amount_input.text = ''
                self.category_input.text = ''
                self.desc_input.text = ''
                
                self.load_expenses()
        except ValueError:
            self.show_error("Ошибка", "Введите корректную сумму")
    
    def delete_expense(self, expense_id):
        self.db.delete_expense(expense_id)
        self.load_expenses()
    
    def show_error(self, title, message):
        content = BoxLayout(orientation='vertical', padding=10)
        content.add_widget(Label(text=message))
        
        btn = Button(text='OK', size_hint_y=0.3)
        popup = Popup(title=title, content=content, size_hint=(0.8, 0.4))
        btn.bind(on_press=popup.dismiss)
        content.add_widget(btn)
        popup.open()

# Экран аналитики
class AnalyticsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = App.get_running_app().db
        self.current_month = datetime.now().strftime("%Y-%m")
        self.setup_ui()
    
    def setup_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        header = BoxLayout(size_hint_y=0.1)
        header.add_widget(Label(
            text='📈 Аналитика',
            font_size=sp(24),
            bold=True,
            color=get_color_from_hex(COLORS['warning'])
        ))
        main_layout.add_widget(header)
        
        # Выбор месяца
        month_layout = BoxLayout(size_hint_y=0.1, spacing=10)
        
        prev_btn = Button(
            text='◀',
            size_hint_x=0.15,
            background_color=get_color_from_hex(COLORS['gray']),
            background_normal=''
        )
        prev_btn.bind(on_press=self.prev_month)
        
        self.month_label = Label(
            text=self.format_month(self.current_month),
            size_hint_x=0.7,
            color=get_color_from_hex(COLORS['dark'])
        )
        
        next_btn = Button(
            text='▶',
            size_hint_x=0.15,
            background_color=get_color_from_hex(COLORS['gray']),
            background_normal=''
        )
        next_btn.bind(on_press=self.next_month)
        
        month_layout.add_widget(prev_btn)
        month_layout.add_widget(self.month_label)
        month_layout.add_widget(next_btn)
        
        main_layout.add_widget(month_layout)
        
        # Информация о месяце
        self.days_info_label = Label(
            text='',
            size_hint_y=0.05,
            color=get_color_from_hex(COLORS['gray']),
            font_size=sp(12)
        )
        main_layout.add_widget(self.days_info_label)
        
        # Сводка
        summary_card = Card(size_hint_y=0.15)
        summary_layout = BoxLayout(orientation='horizontal')
        
        self.income_label = Label(
            text='Доход: 0 ₽',
            color=get_color_from_hex(COLORS['income']),
            size_hint_x=0.33
        )
        
        self.expense_label = Label(
            text='Расход: 0 ₽',
            color=get_color_from_hex(COLORS['expense']),
            size_hint_x=0.33
        )
        
        self.balance_label = Label(
            text='Баланс: 0 ₽',
            color=get_color_from_hex(COLORS['dark']),
            size_hint_x=0.34
        )
        
        summary_layout.add_widget(self.income_label)
        summary_layout.add_widget(self.expense_label)
        summary_layout.add_widget(self.balance_label)
        summary_card.add_widget(summary_layout)
        
        main_layout.add_widget(summary_card)
        
        # Категории
        categories_card = Card(size_hint_y=0.35)
        categories_card.add_widget(Label(
            text='Расходы по категориям',
            size_hint_y=0.15,
            color=get_color_from_hex(COLORS['dark']),
            bold=True
        ))
        
        scroll = ScrollView(size_hint_y=0.85)
        self.categories_list = BoxLayout(orientation='vertical', size_hint_y=None, spacing=2)
        self.categories_list.bind(minimum_height=self.categories_list.setter('height'))
        scroll.add_widget(self.categories_list)
        categories_card.add_widget(scroll)
        
        main_layout.add_widget(categories_card)
        
        # Кнопка назад
        back_btn = Button(
            text='← На главную',
            size_hint_y=0.1,
            background_color=get_color_from_hex(COLORS['dark']),
            background_normal='',
            color=get_color_from_hex('#ffffff')
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        main_layout.add_widget(back_btn)
        
        self.add_widget(main_layout)
    
    def format_month(self, month_str):
        months = {
            '01': 'Январь', '02': 'Февраль', '03': 'Март',
            '04': 'Апрель', '05': 'Май', '06': 'Июнь',
            '07': 'Июль', '08': 'Август', '09': 'Сентябрь',
            '10': 'Октябрь', '11': 'Ноябрь', '12': 'Декабрь'
        }
        year, month = month_str.split('-')
        return f"{months[month]} {year}"
    
    def get_days_in_month_from_str(self, month_str):
        year, month = map(int, month_str.split('-'))
        return calendar.monthrange(year, month)[1]
    
    def prev_month(self, instance):
        year, month = map(int, self.current_month.split('-'))
        if month == 1:
            year -= 1
            month = 12
        else:
            month -= 1
        self.current_month = f"{year:04d}-{month:02d}"
        self.month_label.text = self.format_month(self.current_month)
        self.update_analytics()
    
    def next_month(self, instance):
        year, month = map(int, self.current_month.split('-'))
        if month == 12:
            year += 1
            month = 1
        else:
            month += 1
        self.current_month = f"{year:04d}-{month:02d}"
        self.month_label.text = self.format_month(self.current_month)
        self.update_analytics()
    
    def on_enter(self):
        self.current_month = datetime.now().strftime("%Y-%m")
        self.month_label.text = self.format_month(self.current_month)
        self.update_analytics()
    
    def update_analytics(self):
        # Получаем настройки
        settings = self.db.get_settings()
        salary = settings[0] if settings else 0
        
        # Получаем расходы
        expenses = self.db.get_total_expenses(self.current_month)
        categories = self.db.get_expenses_by_category(self.current_month)
        
        # Информация о месяце
        days_in_month = self.get_days_in_month_from_str(self.current_month)
        self.days_info_label.text = f"Дней в месяце: {days_in_month}"
        
        # Обновляем сводку
        self.income_label.text = f"Доход: {salary:,.0f} ₽"
        self.expense_label.text = f"Расход: {expenses:,.0f} ₽"
        
        balance = salary - expenses
        self.balance_label.text = f"Баланс: {balance:,.0f} ₽"
        self.balance_label.color = get_color_from_hex(
            COLORS['success'] if balance >= 0 else COLORS['danger']
        )
        
        # Обновляем категории
        self.categories_list.clear_widgets()
        
        if not categories:
            self.categories_list.add_widget(Label(
                text="Нет расходов за этот месяц",
                size_hint_y=None,
                height=dp(50),
                color=get_color_from_hex(COLORS['gray'])
            ))
            return
        
        # Цвета для категорий
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#D4A5A5', '#9B59B6', '#3498DB']
        
        for i, (category, amount, count) in enumerate(categories):
            percent = (amount / expenses * 100) if expenses > 0 else 0
            color = colors[i % len(colors)]
            
            item = CategoryItem(category, amount, percent, color)
            self.categories_list.add_widget(item)

# Экран настроек
class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = App.get_running_app().db
        self.setup_ui()
    
    def setup_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        header = BoxLayout(size_hint_y=0.1)
        header.add_widget(Label(
            text='⚙️ Настройки',
            font_size=sp(24),
            bold=True,
            color=get_color_from_hex(COLORS['dark'])
        ))
        main_layout.add_widget(header)
        
        # Карточка с информацией
        info_card = Card(size_hint_y=0.2)
        
        settings = self.db.get_settings()
        self.info_label = Label(
            text=f"Текущая зарплата: {settings[0]:,.0f} ₽\n"
                 f"Рабочих дней: {settings[1]}\n"
                 f"Часов в день: {settings[2]}",
            color=get_color_from_hex(COLORS['dark'])
        )
        info_card.add_widget(self.info_label)
        main_layout.add_widget(info_card)
        
        # Карточка с настройками работы
        work_card = Card(size_hint_y=0.35)
        work_card.add_widget(Label(
            text='Настройки рабочего времени',
            size_hint_y=0.15,
            color=get_color_from_hex(COLORS['dark']),
            bold=True
        ))
        
        work_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=0.85)
        
        days_layout = BoxLayout(size_hint_y=0.2)
        days_layout.add_widget(Label(text='Рабочих дней в месяце:', size_hint_x=0.6))
        self.days_input = TextInput(
            text=str(settings[1]),
            input_filter='int',
            multiline=False,
            size_hint_x=0.4
        )
        days_layout.add_widget(self.days_input)
        
        hours_layout = BoxLayout(size_hint_y=0.2)
        hours_layout.add_widget(Label(text='Часов в день:', size_hint_x=0.6))
        self.hours_input = TextInput(
            text=str(settings[2]),
            input_filter='int',
            multiline=False,
            size_hint_x=0.4
        )
        hours_layout.add_widget(self.hours_input)
        
        # Чекбокс для учета выходных
        weekends_layout = BoxLayout(size_hint_y=0.2)
        weekends_layout.add_widget(Label(text='Учитывать выходные:', size_hint_x=0.6))
        
        from kivy.uix.checkbox import CheckBox
        self.weekends_checkbox = CheckBox(active=bool(settings[3]), size_hint_x=0.4)
        weekends_layout.add_widget(self.weekends_checkbox)
        
        save_work_btn = Button(
            text='Сохранить настройки',
            size_hint_y=0.25,
            background_color=get_color_from_hex(COLORS['primary']),
            background_normal=''
        )
        save_work_btn.bind(on_press=self.save_work_settings)
        
        work_layout.add_widget(days_layout)
        work_layout.add_widget(hours_layout)
        work_layout.add_widget(weekends_layout)
        work_layout.add_widget(save_work_btn)
        
        work_card.add_widget(work_layout)
        main_layout.add_widget(work_card)
        
        # Информация о днях в текущем месяце
        days_info = Card(size_hint_y=0.1)
        days_in_month = DateUtils.get_days_in_month()
        remaining_days = DateUtils.get_remaining_days()
        days_info.add_widget(Label(
            text=f"В этом месяце {days_in_month} дней\nОсталось {remaining_days} дней",
            color=get_color_from_hex(COLORS['gray'])
        ))
        main_layout.add_widget(days_info)
        
        # Кнопка назад
        back_btn = Button(
            text='← На главную',
            size_hint_y=0.1,
            background_color=get_color_from_hex(COLORS['dark']),
            background_normal='',
            color=get_color_from_hex('#ffffff')
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        main_layout.add_widget(back_btn)
        
        self.add_widget(main_layout)
    
    def save_work_settings(self, instance):
        try:
            days = int(self.days_input.text)
            hours = int(self.hours_input.text)
            consider_weekends = 1 if self.weekends_checkbox.active else 0
            
            if 1 <= days <= 31 and 1 <= hours <= 24:
                self.db.update_work_settings(days, hours, consider_weekends)
                
                settings = self.db.get_settings()
                self.info_label.text = f"Текущая зарплата: {settings[0]:,.0f} ₽\n" \
                                      f"Рабочих дней: {settings[1]}\n" \
                                      f"Часов в день: {settings[2]}"
        except ValueError:
            pass
    
    def on_enter(self):
        settings = self.db.get_settings()
        self.info_label.text = f"Текущая зарплата: {settings[0]:,.0f} ₽\n" \
                              f"Рабочих дней: {settings[1]}\n" \
                              f"Часов в день: {settings[2]}"
        self.days_input.text = str(settings[1])
        self.hours_input.text = str(settings[2])
        self.weekends_checkbox.active = bool(settings[3])

# Главное приложение
class SalaryApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = Database()
        self.icon = 'icon.png'
    
    def build(self):
        # Создаем менеджер экранов
        sm = ScreenManager()
        
        # Добавляем экраны
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(ExpensesScreen(name='expenses'))
        sm.add_widget(AnalyticsScreen(name='analytics'))
        sm.add_widget(SettingsScreen(name='settings'))
        
        return sm
    
    def on_stop(self):
        self.db.close()

if __name__ == '__main__':
    SalaryApp().run()
