from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock

Window.size = (360, 640)

# ---------- CART ----------
class Cart:
    def __init__(self):
        self.items = []

    def add_product(self, product_name):
        self.items.append(product_name)
        app = App.get_running_app()
        app.root.update_cart_counter()
        for screen in app.root.sm.screens:
            if isinstance(screen, CartScreen):
                screen.update_grid()

# ---------- PRODUCT CARD ----------
class ProductCard(BoxLayout):
    def __init__(self, product_name, image_source, cart, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.size_hint_y = None
        self.height = 180
        self.padding = 4
        self.spacing = 8
        self.product_name = product_name
        self.cart = cart

        with self.canvas.before:
            Color(1,1,1,1)
            self.bg = RoundedRectangle(radius=[10], size=self.size, pos=self.pos)
        self.bind(size=self.update_bg, pos=self.update_bg)

        img = Image(source=image_source, size_hint=(1, None), height=70)
        img.bind(on_touch_down=self.card_clicked)

        title = Label(text=product_name, font_size=12, color=(0,0,0,1), size_hint=(1,None), height=24, halign="center", valign="middle")
        title.text_size = (self.width, None)
        title.bind(size=lambda s, _: setattr(s, "text_size", (s.width, None)))

        btn = Button(text="Купить", size_hint=(1, None), height=32)
        btn.bind(on_release=lambda x: self.cart.add_product(product_name))

        self.add_widget(img)
        self.add_widget(title)
        self.add_widget(btn)

    def card_clicked(self, instance, touch):
        if self.collide_point(*touch.pos):
            App.get_running_app().root.show_product_detail(self.product_name)

    def update_bg(self, *args):
        self.bg.size = self.size
        self.bg.pos = self.pos

# ---------- SCREENS ----------
class CatalogScreen(Screen):
    def __init__(self, cart, **kwargs):
        super().__init__(**kwargs)
        self.cart = cart
        self.all_products = [{"name":f"Товар {i+1}", "image":f"images/product{i%6+1}.png"} for i in range(20000)]
        self.chunk_size = 30
        self.loaded_count = 0

        layout = BoxLayout(orientation="vertical")
        self.search = TextInput(hint_text="Поиск товаров...", size_hint=(1,None), height=48, multiline=False)
        self.search.bind(text=self.on_search)

        self.scroll = ScrollView()
        self.grid = GridLayout(cols=3, spacing=14, padding=12, size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)

        layout.add_widget(self.search)
        layout.add_widget(self.scroll)
        self.add_widget(layout)

        self.scroll.bind(scroll_y=self.check_load_more)
        self.load_next_chunk()

    def load_next_chunk(self, *args):
        next_items = self.all_products[self.loaded_count:self.loaded_count+self.chunk_size]
        for p in next_items:
            self.grid.add_widget(ProductCard(p["name"], p["image"], self.cart))
        self.loaded_count += len(next_items)

    def check_load_more(self, instance, value):
        if value <= 0.1 and self.loaded_count < len(self.all_products):
            Clock.schedule_once(self.load_next_chunk, 0.05)

    def on_search(self, instance, value):
        value = value.lower()
        self.all_products = [{"name":f"Товар {i+1}", "image":f"images/product{i%6+1}.png"} for i in range(20000)]
        if value:
            self.all_products = [p for p in self.all_products if value in p["name"].lower()]
        self.grid.clear_widgets()
        self.loaded_count = 0
        self.load_next_chunk()

class CartScreen(Screen):
    def __init__(self, cart, **kwargs):
        super().__init__(**kwargs)
        self.cart = cart
        layout = BoxLayout(orientation="vertical")
        self.scroll = ScrollView()
        self.grid = GridLayout(cols=1, spacing=5, padding=5, size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        layout.add_widget(self.scroll)
        self.add_widget(layout)
        self.update_grid()

    def update_grid(self):
        self.grid.clear_widgets()
        if not self.cart.items:
            lbl = Label(
                text="Корзина пуста. Посмотрите наш каталог — обязательно что-то найдёте.",
                size_hint_y=None, height=50,
                halign="center", valign="middle"
            )
            lbl.text_size = (self.width, None)
            self.grid.add_widget(lbl)
        for p in self.cart.items:
            lbl = Label(text=p, size_hint_y=None, height=30, halign="center", valign="middle")
            lbl.text_size = (self.width, None)
            self.grid.add_widget(lbl)

class HomeScreen(Screen):
    def __init__(self, cart, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical")
        scroll = ScrollView()
        grid = GridLayout(cols=3, spacing=14, padding=12, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        scroll.add_widget(grid)
        layout.add_widget(scroll)
        self.add_widget(layout)

        for i in range(12):
            product = {"name":f"Товар {i+1}", "image":f"images/product{i%6+1}.png"}
            grid.add_widget(ProductCard(product["name"], product["image"], cart))

class ProductDetailScreen(Screen):
    def __init__(self, product_name, cart, **kwargs):
        super().__init__(**kwargs)
        self.cart = cart
        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        def go_back(instance):
            App.get_running_app().root.sm.current = "catalog"

        layout.add_widget(Button(text="Назад", size_hint=(1,None), height=50, on_release=go_back))
        layout.add_widget(Image(source=f"images/product1.png", size_hint=(1,None), height=200))
        layout.add_widget(Label(text=product_name, font_size=20, color=(0,0,0,1)))
        buy_btn = Button(text="Купить", size_hint=(1,None), height=50)
        buy_btn.bind(on_release=lambda x: cart.add_product(product_name))
        layout.add_widget(buy_btn)
        self.add_widget(layout)

class ChatScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Label(text="Чат", font_size=24, color=(0,0,0,1)))

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical", padding=10, spacing=10)
        self.add_widget(self.layout)

        self.menu_items = [
            "Языки (RU, UK, EN)",
            "Мои заказы",
            "Отслеживание заказов",
            "Войти / Зарегистрироваться",
            "Режим гостя",
            "Избранное",
            "Отзывы",
            "Мой кошелек",
            "Скидки / Бонусы",
            "Автострахование",
            "Настройки",
            "Справка"
        ]

        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=5, padding=5, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        for item in self.menu_items:
            btn = Button(text=item, size_hint_y=None, height=40)
            grid.add_widget(btn)

        scroll.add_widget(grid)
        self.layout.add_widget(scroll)

# ---------- MAIN APP ----------
class MainScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation="vertical"
        self.cart = Cart()
        self.sm = ScreenManager()
        self.sm.add_widget(HomeScreen(name="home", cart=self.cart))
        self.sm.add_widget(CatalogScreen(name="catalog", cart=self.cart))
        self.sm.add_widget(CartScreen(name="cart", cart=self.cart))
        self.sm.add_widget(ChatScreen(name="chat"))
        self.sm.add_widget(ProfileScreen(name="profile"))

        # ---------- NAVIGATION ----------
        texts = ["Главная","Каталог","Корзина","Чаты","Кабинет"]
        names = ["home","catalog","cart","chat","profile"]
        icons = ["images/icon_home.png","images/icon_catalog.png","images/icon_cart.png","images/icon_chat.png","images/icon_profile.png"]

        nav = GridLayout(cols=5, size_hint_y=None, height=80, spacing=0, padding=0)
        with nav.canvas.before:
            Color(0.9,0.9,0.9,1)  # светло-серый фон панели
            self.rect = RoundedRectangle(size=nav.size, pos=nav.pos)
        nav.bind(size=lambda s,v: setattr(self.rect,'size',v), pos=lambda s,v: setattr(self.rect,'pos',v))

        self.nav_buttons = []

        for t, n, icon in zip(texts, names, icons):
            btn = Button(
                text=t,
                background_normal='',
                background_color=(0,0,0,0),  # прозрачный фон
                color=(0,0,0,1),  # черный текст
                size_hint_y=1,
                markup=True
            )
            btn.bind(on_release=lambda x, sn=n: self.switch_screen(sn))
            nav.add_widget(btn)
            self.nav_buttons.append(btn)

        self.add_widget(self.sm)
        self.add_widget(nav)
        self.sm.current="home"

    def switch_screen(self, screen_name):
        self.sm.current = screen_name
        if screen_name=="cart":
            for s in self.sm.screens:
                if isinstance(s,CartScreen):
                    s.update_grid()

    def show_product_detail(self, product_name):
        screen_name = f"product_{product_name}"
        if not any(s.name==screen_name for s in self.sm.screens):
            self.sm.add_widget(ProductDetailScreen(product_name, self.cart, name=screen_name))
        self.sm.current = screen_name

class ShopApp(App):
    def build(self):
        return MainScreen()

if __name__=="__main__":
    ShopApp().run()
