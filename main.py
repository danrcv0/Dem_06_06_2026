import os
import sys
from datetime import date, timedelta
from typing import Optional
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QListWidget, QDialog, QDateEdit, QFormLayout, QListWidgetItem,
    QFileDialog, QDoubleSpinBox, QSpinBox, QTextEdit
)
from PyQt6.QtGui import QFont, QPixmap, QIcon
from PyQt6.QtCore import Qt, QDate
from sqlalchemy import func
from sqlalchemy.orm import Session
from database import *



STYLESHEET = """
QWidget {
    background-color: #FFFFFF;
    font-family: Comic Sans MS;
    font-size: 14px;
    color: #333333;
}

QWidget#SecondaryWidget {
    background-color: #DAA520;
}

QPushButton#ActionButton {
    background-color: #B8860B;
    color: white;
    font-weight: bold;
    border: none;
    padding: 6px 12px;
    border-radius: 4px;
}
QPushButton#ActionButton:hover {
    background-color: #9A6E0A;
}
QPushButton {
    background-color: #ABCFCE;
    color: black;
    border: 1px solid #ABCFCE;
    padding: 6px 12px;
    border-radius: 4px;
}
QPushButton:hover {
    background-color: #00E5E5;
}
QPushButton#DeleteButton {
    background-color: #FF4D4D;
    color: white;
}
QLineEdit, QComboBox, QDateEdit, QTextEdit, QDoubleSpinBox, QSpinBox {
    border: 1px solid #CCCCCC;
    padding: 5px;
    border-radius: 4px;
    background-color: #FFFFFF;
}
QTableWidget, QListWidget {
    gridline-color: #E0E0E0;
    border: 1px solid #CCCCCC;
}
QHeaderView::section {
    background-color: #ABCFCE;
    padding: 4px;
    border: 1px solid #CCCCCC;
    font-weight: bold;
}
"""


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Книжный магазин - Авторизация")
        self.resize(350, 250)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel("Авторизация")
        title.setFont(QFont("Comic Sans MS", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин (Email)")
        layout.addWidget(self.login_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        btn_layout = QHBoxLayout()

        self.guest_btn = QPushButton("Войти как Гость")
        self.guest_btn.clicked.connect(lambda: self.open_main_window("Гость"))
        btn_layout.addWidget(self.guest_btn)

        self.login_btn = QPushButton("Войти")
        self.login_btn.setObjectName("ActionButton")
        self.login_btn.clicked.connect(self.authenticate)
        btn_layout.addWidget(self.login_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def authenticate(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Внимание", "Заполните все поля!")
            return

        session = get_session()
        try:
            user = session.query(User).filter(
                User.login == login,
                User.password == password
            ).first()

            if user:
                self.open_main_window(user.role, user.fio)
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
        except Exception as err:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось подключиться: {err}")
        finally:
            session.close()

    def open_main_window(self, role, fio=""):
        self.main_win = BookCatalogWindow(role, fio)
        self.main_win.show()
        self.close()


class BookWidget(QWidget):

    def __init__(self, book_data):
        super().__init__()
        self.data = book_data
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.initUI()

    def initUI(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(15, 10, 15, 10)
        main_layout.setSpacing(15)

        self.image_label = QLabel()
        self.image_label.setFixedSize(120, 120)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        photo_name = self.data.get('image')
        photo_path = os.path.join("resources", photo_name) if photo_name else ""

        if photo_path and os.path.exists(photo_path):
            pixmap = QPixmap(photo_path)
        else:
            pixmap = QPixmap("picture.png")
            if pixmap.isNull():
                pixmap = QPixmap("resources/picture.png")

        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaled(120, 120,
                                          Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            self.image_label.setPixmap(scaled_pixmap)
        else:
            self.image_label.setText("Нет фото")
            self.image_label.setStyleSheet("border: 1px solid #CCCCCC; background-color: #EEEEEE; color: #000000;")

        main_layout.addWidget(self.image_label)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        name_lbl = QLabel(self.data['title'])
        name_font = QFont("Comic Sans MS", 13)
        name_font.setBold(True)
        name_lbl.setFont(name_font)
        name_lbl.setWordWrap(True)

        category_lbl = QLabel(f"<b>Жанр:</b> {self.data['category']}")
        desc_lbl = QLabel(self.data['description'])
        desc_lbl.setWordWrap(True)
        supplier_pub_lbl = QLabel(
            f"<b>Автор:</b> {self.data['supplier']} | <b>Издатель:</b> {self.data['manufacturer']}")

        price = float(self.data['price'])
        discount = int(self.data['discount'] or 0)
        stock = int(self.data['stock'] or 0)
        unit = self.data['unit']

        if discount > 0:
            new_price = price * (1 - discount / 100)
            price_text = (f"<b>Цена:</b> <font color='red'><s>{price:.2f}</s></font> "
                          f"<font color='black'><b>{new_price:.2f}</b> руб.</font> / {unit}")
        else:
            price_text = f"<b>Цена:</b> <font color='black'>{price:.2f} руб.</font> / {unit}"

        if stock == 0:
            stock_text = f"<font color='red'><b>0 (Нет на складе)</b></font>"
        else:
            stock_text = f"{stock}"

        stats_lbl = QLabel(f"{price_text} | <b>На складе:</b> {stock_text}")

        info_layout.addWidget(name_lbl)
        info_layout.addWidget(category_lbl)
        info_layout.addWidget(desc_lbl)
        info_layout.addWidget(supplier_pub_lbl)
        info_layout.addWidget(stats_lbl)

        main_layout.addLayout(info_layout, stretch=1)

        discount_layout = QVBoxLayout()
        discount_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if discount > 0:
            discount_lbl = QLabel(f"Скидка\n{discount}%")
            discount_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            disc_font = QFont("Comic Sans MS", 12)
            disc_font.setBold(True)
            discount_lbl.setFont(disc_font)
            discount_lbl.setFixedSize(80, 50)

            if stock == 0:
                discount_lbl.setStyleSheet(
                    "background-color: #CCCCCC; color: #555555; border: 1px solid #999999; border-radius: 8px;")
            elif discount >= 25:
                discount_lbl.setStyleSheet(
                    "background-color: #546F94; color: #FFFFFF; border: 1px solid #0000FF; border-radius: 8px;")
            else:
                discount_lbl.setStyleSheet(
                    "background-color: #ABCFCE; color: #000000; border: 1px solid #0000FF; border-radius: 8px;")

            discount_layout.addWidget(discount_lbl)
        else:
            empty_spacer = QWidget()
            empty_spacer.setFixedWidth(80)
            discount_layout.addWidget(empty_spacer)

        main_layout.addLayout(discount_layout)
        self.setLayout(main_layout)

        self.setObjectName("BookCard")

        if stock == 0:
            self.setStyleSheet("""
                #BookCard { background-color: #D3D3D3; border-radius: 5px; }
                QLabel { background-color: transparent; color: #000000; }
            """)
            desc_lbl.setStyleSheet("background-color: transparent; color: #555555; font-style: italic;")
        elif discount >= 25:
            self.setStyleSheet("""
                #BookCard { background-color: ##546F94; border-radius: 5px; }
                QLabel { background-color: transparent; color: #000000; }
            """)
            desc_lbl.setStyleSheet("background-color: transparent; color: #333333; font-style: italic;")
        else:
            self.setStyleSheet("""
                #BookCard { background-color: #FFFFFF; }
                QLabel { background-color: transparent; color: #000000; }
            """)
            desc_lbl.setStyleSheet("background-color: transparent; color: #555555; font-style: italic;")


class BookCatalogWindow(QWidget):

    def __init__(self, user_role="Гость", user_fio=""):
        super().__init__()
        self.role = user_role
        self.fio = user_fio
        self.setWindowTitle("Книжный магазин - Каталог книг")
        self.resize(1100, 750)

        self.initUI()
        self.load_suppliers()
        self.load_books()

    def initUI(self):
        layout = QVBoxLayout()

        top_panel = QHBoxLayout()
        self.logo_label = QLabel()
        logo_pixmap = QPixmap(os.path.join("resources", "icon.png"))
        if logo_pixmap.isNull():
            logo_pixmap = QPixmap("icon.png")

        if not logo_pixmap.isNull():
            scaled_logo = logo_pixmap.scaledToHeight(50, Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(scaled_logo)
        else:
            self.logo_label.setText("[ Логотип ]")
            self.logo_label.setStyleSheet("color: #ABCFCE; font-weight: bold;")

        top_panel.addWidget(self.logo_label)
        top_panel.addSpacing(10)

        user_info = f"Вы вошли как: <b>{self.role}</b>"
        if self.fio:
            user_info += f" ({self.fio})"

        user_lbl = QLabel(user_info)
        top_panel.addWidget(user_lbl)
        top_panel.addStretch()

        self.orders_btn = QPushButton("Заказы")
        self.orders_btn.setObjectName("MainButton")
        self.orders_btn.clicked.connect(self.open_orders)
        top_panel.addWidget(self.orders_btn)

        if self.role in ["Гость", "Авторизированный клиент"]:
            self.orders_btn.hide()

        logout_btn = QPushButton("Сменить пользователя")
        logout_btn.setObjectName("SecondaryButton")
        logout_btn.clicked.connect(self.logout)
        top_panel.addWidget(logout_btn)

        layout.addLayout(top_panel)

        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(10)

        search_lbl = QLabel("Поиск:")
        controls_layout.addWidget(search_lbl)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите название, ...")
        self.search_input.textChanged.connect(self.load_books)
        controls_layout.addWidget(self.search_input, stretch=2)

        sort_lbl = QLabel("Сортировка:")
        controls_layout.addWidget(sort_lbl)
        self.sort_combobox = QComboBox()

        self.sort_combobox.addItems([
            "Без сортировки",
            "Цена (по возрастанию)",
            "Цена (по убыванию)",
            "Остаток на складе (по возрастанию)",
            "Остаток на складе (по убыванию)"
        ])
        self.sort_combobox.currentIndexChanged.connect(self.load_books)
        controls_layout.addWidget(self.sort_combobox, stretch=1)

        filter_lbl = QLabel("Издатель:")
        controls_layout.addWidget(filter_lbl)
        self.filter_combobox = QComboBox()
        self.filter_combobox.addItem("Все издатели")
        self.filter_combobox.currentIndexChanged.connect(self.load_books)
        controls_layout.addWidget(self.filter_combobox, stretch=1)

        discount_lbl = QLabel("Скидка:")
        controls_layout.addWidget(discount_lbl)
        self.discount_combobox = QComboBox()
        self.discount_combobox.addItems([
            "Все диапазоны",
            "0-12.99%",
            "13-16.99%",
            "17% и более"
        ])
        self.discount_combobox.currentIndexChanged.connect(self.load_books)
        controls_layout.addWidget(self.discount_combobox, stretch=1)

        if self.role in ["Менеджер", "Администратор"]:
            layout.addLayout(controls_layout)

        self.count_lbl = QLabel("Выведено элементов: 0 из 0")
        self.count_lbl.setStyleSheet("font-weight: bold; color: #555555; margin-top: 5px; margin-bottom: 5px;")
        layout.addWidget(self.count_lbl)

        self.books_list = QListWidget()
        self.books_list.setStyleSheet("""
                    QListWidget::item { border-bottom: 1px solid #CCCCCC; padding: 0px; }
                    QListWidget::item:selected { background-color: #ABCFCE; color: black; }
                """)
        layout.addWidget(self.books_list)

        if self.role == "Администратор":
            self.books_list.itemClicked.connect(self.edit_book_from_list)

            admin_btn_layout = QHBoxLayout()
            self.add_book_btn = QPushButton("Добавить книгу")
            self.add_book_btn.setObjectName("ActionButton")
            self.add_book_btn.clicked.connect(self.add_book)
            admin_btn_layout.addWidget(self.add_book_btn)

            layout.addLayout(admin_btn_layout)

        self.setLayout(layout)

    def load_suppliers(self):
        session = get_session()
        try:
            suppliers = session.query(Book.supplier).distinct().filter(
                Book.supplier.isnot(None),
                Book.supplier != ''
            ).all()
            for supplier in suppliers:
                if supplier[0]:
                    self.filter_combobox.addItem(str(supplier[0]))
        except Exception as e:
            print(f"Ошибка при заполнении списка : {e}")
        finally:
            session.close()

    def load_books(self):
        self.books_list.clear()
        session = get_session()
        try:
            total_count = session.query(func.count(Book.article)).scalar()

            query = session.query(Book)

            if self.search_input.isVisible():
                search_text = self.search_input.text().strip()
                if search_text:
                    query = query.filter(
                        (Book.title.like(f"%{search_text}%")) |
                        (Book.supplier.like(f"%{search_text}%")) |
                        (Book.description.like(f"%{search_text}%"))
                    )

            if self.filter_combobox.isVisible():
                selected_supplier = self.filter_combobox.currentText()
                if selected_supplier != "Все издатели":
                    query = query.filter(Book.supplier == selected_supplier)

            if self.discount_combobox.isVisible():
                discount_index = self.discount_combobox.currentIndex()
                if discount_index == 1:
                    query = query.filter(Book.discount >= 0, Book.discount <= 12.99)
                elif discount_index == 2:
                    query = query.filter(Book.discount >= 13, Book.discount <= 16.99)
                elif discount_index == 3:
                    query = query.filter(Book.discount >= 17)

            sort_index = self.sort_combobox.currentIndex()
            if sort_index == 1:
                query = query.order_by(Book.price.asc())
            elif sort_index == 2:
                query = query.order_by(Book.price.desc())
            elif sort_index == 3:
                query = query.order_by(Book.stock.asc())
            elif sort_index == 4:
                query = query.order_by(Book.stock.desc())

            books = query.all()
            current_count = len(books)
            self.count_lbl.setText(f"Выведено элементов: {current_count} из {total_count}")

            for book in books:
                book_dict = {
                    'id': book.article,
                    'title': book.title,
                    'category': book.category,
                    'description': book.description,
                    'supplier': book.supplier,
                    'manufacturer': book.manufacturer,
                    'price': book.price,
                    'unit': book.unit,
                    'stock': book.stock,
                    'discount': book.discount,
                    'image': book.image
                }
                item = QListWidgetItem(self.books_list)
                row_widget = BookWidget(book_dict)
                item.setSizeHint(row_widget.sizeHint())
                self.books_list.addItem(item)
                self.books_list.setItemWidget(item, row_widget)

        except Exception as err:
            QMessageBox.critical(self, "Ошибка базы данных", f"Не удалось обновить каталог: {err}")
        finally:
            session.close()

    def add_book(self):
        dialog = BookEditDialog(None, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_books()

    def edit_book_from_list(self, item):
        widget = self.books_list.itemWidget(item)
        if widget and hasattr(widget, 'data'):
            dialog = BookEditDialog(widget.data, parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_books()

    def open_orders(self):
        if self.role in ["Гость", "Авторизированный клиент"]:
            QMessageBox.warning(self, "Отказ в доступе", "Просмотр заказов недоступен для вашей роли.")
            return
        self.orders_window = OrdersWindow(self.role)
        self.orders_window.show()

    def logout(self):
        self.login_win = LoginWindow()
        self.login_win.show()
        self.close()


class BookEditDialog(QDialog):

    def __init__(self, book_data=None, parent=None):
        super().__init__(parent)
        self.book_data = book_data
        self.setWindowTitle(
            "Добавление книги" if not book_data else f"Редактирование книги (ID: {book_data['id']})")
        self.resize(450, 580)
        self.new_photo_path = None
        self.initUI()
        self.load_dropdown_data()

        if self.book_data:
            self.fill_fields()
        else:
            self.set_placeholder_image()

    def initUI(self):
        form = QFormLayout()
        form.setSpacing(10)

        if self.book_data:
            self.id_input = QLineEdit(str(self.book_data['id']))
            self.id_input.setEnabled(False)
            form.addRow("ID книги:", self.id_input)

        self.title_input = QLineEdit()
        form.addRow("Название книги *:", self.title_input)

        self.category_combobox = QComboBox()
        self.category_combobox.setEditable(True)
        form.addRow("Категория *:", self.category_combobox)

        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        form.addRow("Описание книги:", self.desc_input)

        self.supplier_combobox = QComboBox()
        self.supplier_combobox.setEditable(True)
        form.addRow("Поставщик *:", self.supplier_combobox)

        self.manufacturer_combobox = QComboBox()
        self.manufacturer_combobox.setEditable(True)
        form.addRow("Произвоитель *:", self.manufacturer_combobox)

        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0.0, 9999999.99)
        self.price_spin.setDecimals(2)
        form.addRow("Цена (руб.) *:", self.price_spin)

        self.unit_input = QLineEdit("шт")
        form.addRow("Единица измерения *:", self.unit_input)

        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 999999)
        form.addRow("Кол-во на складе *:", self.stock_spin)

        self.discount_spin = QSpinBox()
        self.discount_spin.setRange(0, 100)
        form.addRow("Действующая скидка (%):", self.discount_spin)

        photo_layout = QHBoxLayout()
        self.photo_label = QLabel()
        self.photo_label.setFixedSize(150, 100)
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_label.setStyleSheet("border: 1px solid #CCCCCC; background-color: #FAFAFA;")

        self.choose_photo_btn = QPushButton("Выбрать фото")
        self.choose_photo_btn.clicked.connect(self.choose_photo)

        photo_layout.addWidget(self.photo_label)
        photo_layout.addWidget(self.choose_photo_btn)
        form.addRow("Изображение книги:", photo_layout)

        btn_layout = QHBoxLayout()

        self.save_btn = QPushButton("Сохранить")
        self.save_btn.setObjectName("ActionButton")
        self.save_btn.clicked.connect(self.save_data)
        btn_layout.addWidget(self.save_btn)

        if self.book_data:
            self.delete_btn = QPushButton("Удалить книгу")
            self.delete_btn.setObjectName("DeleteButton")
            self.delete_btn.clicked.connect(self.delete_data)
            btn_layout.addWidget(self.delete_btn)

        form.addRow(btn_layout)
        self.setLayout(form)

    def set_placeholder_image(self):
        pixmap = QPixmap("picture.png")
        if pixmap.isNull():
            pixmap = QPixmap("resources/picture.png")
        if not pixmap.isNull():
            scaled = pixmap.scaled(150, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            self.photo_label.setPixmap(scaled)
        else:
            self.photo_label.setText("Нет фото")

    def load_dropdown_data(self):
        session = get_session()
        try:
            categorys = session.query(Book.category).distinct().filter(Book.category.isnot(None)).all()
            for g in categorys:
                if g[0]:
                    self.category_combobox.addItem(str(g[0]))

            suppliers = session.query(Book.supplier).distinct().filter(Book.supplier.isnot(None)).all()
            for a in suppliers:
                if a[0]:
                    self.supplier_combobox.addItem(str(a[0]))

            manufacturers = session.query(Book.manufacturer).distinct().filter(Book.manufacturer.isnot(None)).all()
            for p in manufacturers:
                if p[0]:
                    self.manufacturer_combobox.addItem(str(p[0]))
        except Exception as e:
            print(f"Ошибка загрузки справочников: {e}")
        finally:
            session.close()

    def fill_fields(self):
        self.title_input.setText(self.book_data['title'])
        self.category_combobox.setCurrentText(self.book_data['category'])
        self.desc_input.setText(self.book_data['description'])
        self.supplier_combobox.setCurrentText(self.book_data['supplier'])
        self.manufacturer_combobox.setCurrentText(self.book_data['manufacturer'])
        self.price_spin.setValue(float(self.book_data['price']))
        self.unit_input.setText(self.book_data['unit'])
        self.stock_spin.setValue(int(self.book_data['stock'] or 0))
        self.discount_spin.setValue(int(self.book_data['discount'] or 0))

        photo_name = self.book_data.get('image')
        photo_path = os.path.join("resources", photo_name) if photo_name else ""
        if photo_path and os.path.exists(photo_path):
            pixmap = QPixmap(photo_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(150, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.photo_label.setPixmap(scaled)
            else:
                self.set_placeholder_image()
        else:
            self.set_placeholder_image()

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите изображение", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.new_photo_path = file_path
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(150, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.photo_label.setPixmap(scaled)

    def save_data(self):
        title = self.title_input.text().strip()
        category = self.category_combobox.currentText().strip()
        description = self.desc_input.toPlainText().strip()
        supplier = self.supplier_combobox.currentText().strip()
        manufacturer = self.manufacturer_combobox.currentText().strip()
        price = self.price_spin.value()
        unit = self.unit_input.text().strip()
        stock = self.stock_spin.value()
        discount = self.discount_spin.value()

        if not title or not category or not supplier or not manufacturer or not unit:
            QMessageBox.warning(self, "Внимание", "Заполните все обязательные поля, отмеченные звездочкой (*)!")
            return

        session = get_session()
        try:
            if not self.book_data:
                max_id = session.query(func.max(Book.article)).scalar() or 0
                book_id = max_id + 1
            else:
                book_id = self.book_data['id']

            photo_filename = self.book_data['image'] if self.book_data else ""

            if self.new_photo_path:
                os.makedirs("resources", exist_ok=True)

                if self.book_data and self.book_data.get('image'):
                    old_path = os.path.join("resources", self.book_data['image'])
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except Exception as e:
                            print(f"Не удалось удалить старое фото: {e}")

                pixmap = QPixmap(self.new_photo_path)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio,
                                                  Qt.TransformationMode.SmoothTransformation)
                    ext = os.path.splitext(self.new_photo_path)[1] or ".png"
                    photo_filename = f"{book_id}{ext}"
                    target_path = os.path.join("resources", photo_filename)
                    scaled_pixmap.save(target_path)

            if not self.book_data:
                new_book = Book(
                    title=title,
                    category=category,
                    description=description,
                    supplier=supplier,
                    manufacturer=manufacturer,
                    price=price,
                    unit=unit,
                    stock=stock,
                    discount=discount,
                    image=photo_filename
                )
                session.add(new_book)
            else:
                book = session.query(Book).filter(Book.article == book_id).first()
                if book:
                    book.title = title
                    book.category = category
                    book.description = description
                    book.supplier = supplier
                    book.manufacturer = manufacturer
                    book.price = price
                    book.unit = unit
                    book.stock = stock
                    book.discount = discount
                    book.image = photo_filename

            session.commit()
            QMessageBox.information(self, "Успех", "Книга успешно сохранена!")
            self.accept()
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, "Ошибка сохранения", f"Ошибка БД: {e}")
        finally:
            session.close()

    def delete_data(self):
        if not self.book_data:
            return

        book_id = self.book_data['id']

        session = get_session()
        try:
            orders = session.query(Order).filter(Order.book_ids.like(f"%{book_id}%")).all()
            if orders:
                QMessageBox.warning(self, "Ошибка удаления", "Книга, которая присутствует в заказе, удалить нельзя!")
                session.close()
                return

            confirm = QMessageBox.question(self, "Удаление",
                                           f"Вы уверены, что хотите удалить книгу '{self.book_data['title']}'?",
                                           QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if confirm == QMessageBox.StandardButton.Yes:
                if self.book_data.get('image'):
                    old_path = os.path.join("resources", self.book_data['image'])
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except Exception as e:
                            print(f"Не удалось удалить файл изображения: {e}")

                book = session.query(Book).filter(Book.article == book_id).first()
                if book:
                    session.delete(book)
                    session.commit()
                    QMessageBox.information(self, "Успех", "Книга успешно удалена.")
                    self.accept()
            else:
                session.close()
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении книги: {e}")
        finally:
            session.close()


class OrderWidget(QWidget):

    def __init__(self, order_data):
        super().__init__()
        self.data = order_data
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.initUI()

    def initUI(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)

        left_frame = QWidget()
        left_frame.setStyleSheet("border: 1px solid #777777; background-color: #FFFFFF; border-radius: 4px;")
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(12, 10, 12, 10)
        left_layout.setSpacing(6)

        id_lbl = QLabel(f"<b>Номер заказа:</b> {self.data['id']}")
        id_lbl.setStyleSheet("border: none; font-size: 14px; color: #000000;")

        status_lbl = QLabel(f"Статус заказа: {self.data['status']}")
        status_lbl.setStyleSheet("border: none;")

        book_ids_lbl = QLabel(f"ID книг: {self.data['book_ids']}")
        book_ids_lbl.setWordWrap(True)
        book_ids_lbl.setStyleSheet("border: none;")

        addr = self.data.get('address') or 'Не указан'
        addr_lbl = QLabel(f"Адрес пункта выдачи: {addr}")
        addr_lbl.setWordWrap(True)
        addr_lbl.setStyleSheet("border: none;")

        left_layout.addWidget(id_lbl)
        left_layout.addWidget(status_lbl)
        left_layout.addWidget(book_ids_lbl)
        left_layout.addWidget(addr_lbl)

        main_layout.addWidget(left_frame, stretch=1)

        right_frame = QWidget()
        right_frame.setFixedSize(140, 125)
        right_frame.setStyleSheet("border: 2px solid #000000; background-color: #FAFAFA; border-radius: 4px;")
        right_layout = QVBoxLayout(right_frame)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        date_o = str(self.data['order_date'])
        date_o_lbl = QLabel(f"Дата заказа:\n{date_o}")
        date_o_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_o_lbl.setStyleSheet("border: none; font-size: 13px; color: #000000;")

        date_d = str(self.data['delivery_date'])
        delivery_lbl = QLabel(f"Дата доставки:\n{date_d}")
        delivery_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        delivery_lbl.setStyleSheet("border: none; font-size: 13px; color: #000000;")

        right_layout.addWidget(date_o_lbl)
        right_layout.addWidget(delivery_lbl)
        main_layout.addWidget(right_frame)

        self.setLayout(main_layout)
        self.setObjectName("OrderCard")
        self.setStyleSheet("#OrderCard { border: 1px solid #333333; border-radius: 6px; background-color: #FFFFFF; }")


class OrdersWindow(QWidget):

    def __init__(self, role):
        super().__init__()
        self.role = role
        self.setWindowTitle("Управление заказами - Книжный магазин")
        self.resize(950, 650)
        self.initUI()
        self.load_orders()

    def initUI(self):
        layout = QVBoxLayout()

        self.orders_list = QListWidget()
        self.orders_list.setStyleSheet("""
            QListWidget::item { border: none; padding: 4px; }
            QListWidget::item:selected { background-color: #ABCFCE; }
        """)
        layout.addWidget(self.orders_list)

        btn_layout = QHBoxLayout()

        if self.role == "Администратор":
            self.add_btn = QPushButton("Добавить заказ")
            self.add_btn.setObjectName("ActionButton")
            self.add_btn.clicked.connect(lambda: self.open_order_dialog())

            self.edit_btn = QPushButton("Редактировать заказ")
            self.edit_btn.clicked.connect(self.edit_selected_order)

            self.del_btn = QPushButton("Удалить заказ")
            self.del_btn.setObjectName("DeleteButton")
            self.del_btn.clicked.connect(self.delete_order)

            btn_layout.addWidget(self.add_btn)
            btn_layout.addWidget(self.edit_btn)
            btn_layout.addWidget(self.del_btn)
        else:
            lbl = QLabel("Примечание: Редактирование заказов доступно только Администратору.")
            btn_layout.addWidget(lbl)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def load_orders(self):
        self.orders_list.clear()
        session = get_session()
        try:
            orders = session.query(Order).all()
            pickup_points = {pp.id: pp.address for pp in session.query(PickupPoint).all()}

            for order in orders:
                order_dict = {
                    'id': order.id,
                    'book_ids': order.book_ids,
                    'status': order.status,
                    'pickup_point_id': order.pickup_point_id,
                    'order_date': order.order_date,
                    'delivery_date': order.delivery_date,
                    'address': pickup_points.get(order.pickup_point_id, 'Не указан')
                }
                item = QListWidgetItem(self.orders_list)
                row_widget = OrderWidget(order_dict)
                item.setSizeHint(row_widget.sizeHint())
                self.orders_list.addItem(item)
                self.orders_list.setItemWidget(item, row_widget)
        except Exception as err:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказы: {err}")
        finally:
            session.close()

    def open_order_dialog(self, order_data=None):
        dialog = OrderEditDialog(order_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_orders()

    def edit_selected_order(self):
        selected_item = self.orders_list.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Внимание", "Выберите заказ из списка для редактирования!")
            return

        widget = self.orders_list.itemWidget(selected_item)
        if widget and hasattr(widget, 'data'):
            order_id = widget.data['id']

            session = get_session()
            try:
                order = session.query(Order).filter(Order.id == order_id).first()
                if order:
                    order_dict = {
                        'id': order.id,
                        'book_ids': order.book_ids,
                        'status': order.status,
                        'pickup_point_id': order.pickup_point_id,
                        'order_date': order.order_date,
                        'delivery_date': order.delivery_date
                    }
                    self.open_order_dialog(order_dict)
            except Exception as err:
                QMessageBox.critical(self, "Ошибка", f"Ошибка получения данных: {err}")
            finally:
                session.close()

    def delete_order(self):
        selected_item = self.orders_list.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Внимание", "Выберите заказ для удаления!")
            return

        widget = self.orders_list.itemWidget(selected_item)
        if widget and hasattr(widget, 'data'):
            order_id = widget.data['id']

            confirm = QMessageBox.question(self, "Удаление", f"Вы уверены, что хотите удалить заказ №{order_id}?",
                                           QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

            if confirm == QMessageBox.StandardButton.Yes:
                session = get_session()
                try:
                    order = session.query(Order).filter(Order.id == order_id).first()
                    if order:
                        session.delete(order)
                        session.commit()
                        self.load_orders()
                        QMessageBox.information(self, "Успех", "Заказ успешно удален.")
                except Exception as err:
                    session.rollback()
                    QMessageBox.critical(self, "Ошибка", f"Не удалось удалить заказ: {err}")
                finally:
                    session.close()


class OrderEditDialog(QDialog):
    def __init__(self, order_data=None):
        super().__init__()
        self.order_data = order_data
        self.setWindowTitle(
            "Добавление заказа" if not order_data else f"Редактирование заказа №{order_data['id']}")
        self.resize(400, 350)
        self.pickup_points = {}
        self.initUI()
        self.load_pickup_points()

        if self.order_data:
            self.fill_fields()

    def initUI(self):
        form = QFormLayout()

        self.id_input = QLineEdit()
        if self.order_data:
            self.id_input.setEnabled(False)
        form.addRow("Номер заказа:", self.id_input)

        self.article_input = QLineEdit()
        self.article_input.setPlaceholderText("Например: 1,3,5")
        form.addRow("Арт. книг (через запятую):", self.article_input)

        self.status_combobox = QComboBox()
        self.status_combobox.addItems(["Новый", "Завершен", "В пути", "Ожидает получения"])
        form.addRow("Статус заказа:", self.status_combobox)

        self.pickup_combobox = QComboBox()
        form.addRow("Пункт выдачи:", self.pickup_combobox)

        self.date_order = QDateEdit(QDate.currentDate())
        self.date_order.setCalendarPopup(True)
        form.addRow("Дата заказа:", self.date_order)

        self.date_delivery = QDateEdit(QDate.currentDate().addDays(3))
        self.date_delivery.setCalendarPopup(True)
        form.addRow("Дата доставки:", self.date_delivery)

        self.save_btn = QPushButton("Сохранить")
        self.save_btn.setObjectName("ActionButton")
        self.save_btn.clicked.connect(self.save_data)
        form.addRow(self.save_btn)

        self.setLayout(form)

    def load_pickup_points(self):
        session = get_session()
        try:
            points = session.query(PickupPoint).all()
            for point in points:
                self.pickup_combobox.addItem(point.address)
                self.pickup_points[point.address] = point.id
        except Exception as err:
            print(f"Ошибка загрузки пунктов выдачи: {err}")
        finally:
            session.close()

    def fill_fields(self):
        self.id_input.setText(str(self.order_data['id']))
        self.article_input.setText(self.order_data['book_ids'])
        self.status_combobox.setCurrentText(self.order_data['status'])

        if self.order_data['order_date']:
            self.date_order.setDate(QDate.fromString(str(self.order_data['order_date']), "yyyy-MM-dd"))
        if self.order_data['delivery_date']:
            self.date_delivery.setDate(QDate.fromString(str(self.order_data['delivery_date']), "yyyy-MM-dd"))

        session = get_session()
        try:
            pickup_point = session.query(PickupPoint).filter(
                PickupPoint.id == self.order_data['pickup_point_id']
            ).first()
            if pickup_point:
                self.pickup_combobox.setCurrentText(pickup_point.address)
        except:
            pass
        finally:
            session.close()

    def save_data(self):
        order_id = self.id_input.text().strip()
        book_ids = self.article_input.text().strip()
        status = self.status_combobox.currentText()
        pickup_address = self.pickup_combobox.currentText()
        pickup_id = self.pickup_points.get(pickup_address)
        d_order = self.date_order.date().toString("yyyy-MM-dd")
        d_delivery = self.date_delivery.date().toString("yyyy-MM-dd")

        if not order_id or not book_ids:
            QMessageBox.warning(self, "Внимание", "Заполните номер и Арт. книг заказа!")
            return

        session = get_session()
        try:
            if not self.order_data:
                new_order = Order(
                    id=int(order_id),
                    book_ids=book_ids,
                    status=status,
                    pickup_point_id=pickup_id,
                    order_date=date.fromisoformat(d_order),
                    delivery_date=date.fromisoformat(d_delivery)
                )
                session.add(new_order)
            else:
                order = session.query(Order).filter(Order.id == int(order_id)).first()
                if order:
                    order.book_ids = book_ids
                    order.status = status
                    order.pickup_point_id = pickup_id
                    order.order_date = date.fromisoformat(d_order)
                    order.delivery_date = date.fromisoformat(d_delivery)

            session.commit()
            QMessageBox.information(self, "Успех", "Данные сохранены успешно!")
            self.accept()
        except Exception as err:
            session.rollback()
            QMessageBox.critical(self, "Ошибка сохранения", f"Ошибка базы данных: {err}")
        finally:
            session.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)

    init_db()

    icon_target = os.path.join("resources", "icon.png")
    if not os.path.exists(icon_target):
        icon_target = os.path.join("resources", "icon.png")

    if os.path.exists(icon_target):
        app.setWindowIcon(QIcon(icon_target))
    elif os.path.exists("icon.png"):
        app.setWindowIcon(QIcon("icon.png"))

    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
