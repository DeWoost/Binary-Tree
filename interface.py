from ctypes import cdll, Structure, c_int, POINTER, byref
import os
from tkinter import *
from tkinter.messagebox import showerror

dll_path = os.path.abspath('mylib.dll')
lib = cdll.LoadLibrary(dll_path)

class BinaryTree(Structure):
    pass

BinaryTree._fields_ = [
    ("index", c_int),
    ("data", c_int),
    ("left", POINTER(BinaryTree)),
    ("right", POINTER(BinaryTree)),
    ("parent", POINTER(BinaryTree))
]

lib.createNode.argtypes = [c_int, c_int]
lib.createNode.restype = POINTER(BinaryTree)

lib.findInsertionPoint.argtypes = [POINTER(BinaryTree)]
lib.findInsertionPoint.restype = POINTER(BinaryTree)

lib.findNodeByValue.argtypes = [POINTER(BinaryTree), c_int, c_int]
lib.findNodeByValue.restype = POINTER(BinaryTree)

lib.countNodes.argtypes = [POINTER(BinaryTree)]
lib.countNodes.restype = c_int

lib.freeTree.argtypes = [POINTER(BinaryTree)]
lib.freeTree.restype = None

lib.deleteNode.argtypes = [POINTER(POINTER(BinaryTree)), POINTER(BinaryTree)]
lib.deleteNode.restype = None

class CircleButton:
    def __init__(self, window, text, command, x, y, r=50, bg="powderblue", fg="black"):
        self.canvas = Canvas(window, width=r*2, height=r*2, highlightthickness=0)
        self.canvas.place(x=x, y=y)

        self.x = x
        self.y = y
        self.r = r
        self.command = command
        self.bg = bg
        self.fg = fg

        self.circle = self.canvas.create_oval(0, 0, r*2, r*2, fill=bg, outline="")
        self.text = self.canvas.create_text(r, r, text=text, font=("Cascadia Code", 16), fill=fg)

        self.canvas.tag_bind(self.circle, "<Button-1>", self.click)
        self.canvas.tag_bind(self.text, "<Button-1>", self.click)

        self.canvas.tag_bind(self.circle, "<Enter>", self.enter)
        self.canvas.tag_bind(self.circle, "<Leave>", self.leave)
        self.canvas.tag_bind(self.text, "<Enter>", self.enter)
        self.canvas.tag_bind(self.text, "<Leave>", self.leave)

        self.is_visible = True

    def click(self, event):
        if self.command:
            self.command()

    def enter(self, event):
        self.canvas.itemconfig(self.circle, fill="skyblue")

    def leave(self, event):
        self.canvas.itemconfig(self.circle, fill=self.bg)

    def hide(self):
        if self.is_visible:
            self.canvas.place_forget()
            self.is_visible = False

    def show(self):
        if not self.is_visible:
            self.canvas.place(x=self.x, y=self.y)
            self.is_visible = True

    def toggle(self):
        if self.is_visible:
            self.hide()
        else: self.show()

def finish():
    global tree_root, current_node, navigation_stack
    if tree_root:
        try:
            lib.freeTree(tree_root)
        except Exception as e:
            print(f"Ошибка освобождения памяти: {e}")
        tree_root = None

    navigation_stack.clear()
    current_node = None

    win.destroy()
    print("Program exit.")

def dismiss(window):
    window.grab_release()
    window.destroy()

def escape_(event):
    dismiss(event.widget.winfo_toplevel())

def open_error(text):
    showerror(title="Ошибка", message=text)

def add_():
    result = [""]

    def get_message(event=None):
        text = entry.get()
        if text:
            result[0] = text
            dismiss(nwin)
        else:
            open_error("Ошибка ввода!")
    nwin = Toplevel()
    nwin.title("")
    nwin.geometry("300x120")
    nwin.protocol("WM_DELETE_WINDOW", lambda:dismiss(nwin))
    nwin.resizable(False, False)

    Label(nwin, text="Введите значение").pack(pady=10)

    entry = Entry(nwin, width=30)
    entry.pack(pady=5)
    entry.bind("<Return>", get_message)

    Button(nwin, text="Enter", command=get_message).pack(pady=5)
    entry.focus()

    nwin.bind("<Escape>", escape_)
    nwin.grab_set()
    nwin.wait_window()
    return result[0]

def update_info(value=None, count=None, level=None):
    if value is not None:
        info_label.config(text=f"Текущее значение:\n {value}")
    else:
        info_label.config(text="Текущее значение:\n -")
    if count is not None:
        count_label.config(text=f"Количество узлов: {count}\n Уровень: {level}")

def show_menu():
    result = [None]
    def select(option):
        result[0] = option
        nwin.destroy()
    nwin = Toplevel(win)
    nwin.title("Выбор действия")
    nwin.geometry("300x180")
    nwin.resizable(False, False)
    nwin.transient(win)
    nwin.grab_set()

    Label(nwin, text="Выберите действие:", font=("Cascadia Code", 12)).pack(pady=15)
    Button(nwin, text="[1] по index",
           font=("Cascadia Code", 10),
           width=25,
           command=lambda: select(49)).pack(pady=5)
    Button(nwin, text="[2] по data",
           font=("Cascadia Code", 10),
           width=25,
           command=lambda: select(50)).pack(pady=5)
    Button(nwin, text="[3] Отмена",
           font=("Cascadia Code", 10),
           width=25,
           command=lambda: select(None)).pack(pady=5)

    nwin.wait_window()

    return result[0]

def create_tree_():
    global tree_root, current_node, navigation_stack
    if not root_btn.is_visible:
        open_error("Дерево уже создано!")
        return

    value = add_()
    if not value:
        return

    try:
        val = int(value)
    except ValueError:
        open_error("Введите целое число!")
        return

    tree_root = lib.createNode(c_int(0), c_int(val))
    if not tree_root:
        open_error("Ошибка создания узла!")
        return

    navigation_stack.clear()
    current_node = tree_root

    root_btn.hide()
    update_tree_display()
    print(f"Дерево создано. Корень: индекс={0}, значение={val}")

def add_node():
    global tree_root
    if not tree_root:
        open_error("Сначала создайте дерево!")
        return
    value = add_()
    if not value:
        return
    try:
        val = int(value)
    except ValueError:
        open_error("Введите целое число!")
        return
    parent = lib.findInsertionPoint(tree_root)
    if not parent:
        open_error("Не удалось найти место для вставки!")
        return
    cnt = lib.countNodes(tree_root)
    free_index = -1
    for i in range(cnt + 2):
        existing = lib.findNodeByValue(tree_root, c_int(i), c_int(0))
        if not existing:
            free_index = i
            break
    if free_index == -1:
        open_error("Не удалось найти свободный индекс!")
        return
    new_node = lib.createNode(c_int(free_index), c_int(val))
    if not new_node:
        open_error("Ошибка создания узла!")
        return
    if not parent.contents.left:
        parent.contents.left = new_node
    elif not parent.contents.right:
        parent.contents.right = new_node
    else:
        lib.freeTree(new_node)
        open_error("У родителя уже есть два потомка!")
        return
    new_node.contents.parent = parent
    update_tree_display()
    print(f"Узел {val} добавлен!")

def delete_node():
    global tree_root, current_node, navigation_stack
    if not tree_root:
        open_error("Сначала создайте дерево!")
        return
    choice = show_menu()
    if choice is None: return
    value = add_()
    if not value: return
    try:
        val = int(value)
    except ValueError:
        open_error("Введите целое число!")
        return

    node = lib.findNodeByValue(tree_root, c_int(val), c_int(choice))
    if not node:
        open_error("Узел не найден!")
        return

    try:
        lib.deleteNode(byref(tree_root), node)

        if tree_root:
            navigation_stack.clear()
            current_node = tree_root
            update_tree_display()
        else:
            navigation_stack.clear()
            current_node = None
            parent_btn.hide()
            left_btn.hide()
            right_btn.hide()
            root_btn.show()
            update_info(value=None, count=0, level=0)
            print("Дерево удалено!")
        print("Узел удалён!")

    except Exception as e:
        open_error(f"Ошибка при удалении: {e}")
        print(f"⚠ Ошибка удаления: {e}")

def find_node():
    global tree_root, current_node, navigation_stack
    if not tree_root:
        open_error("Сначала создайте дерево!")
        return
    choice = show_menu()
    if choice is None: return
    value = add_()
    if not value: return
    try:
        val = int(value)
    except ValueError:
        open_error("Введите целое число!")
        return

    node = lib.findNodeByValue(tree_root, c_int(val), c_int(choice))
    if not node:
        open_error("Узел не найден!")
        return

    path = []
    current = node
    while current != tree_root:
        parent = current.contents.parent
        if not parent: break
        path.append(parent)
        current = parent
    path.reverse()

    navigation_stack = path
    current_node = node
    update_tree_display()

    print(f"Найдено: index={node.contents.index}, data={node.contents.data}")

def update_tree_display():
    global current_node, parent_btn, left_btn, right_btn, navigation_stack

    if not current_node:
        parent_btn.hide()
        left_btn.hide()
        right_btn.hide()
        update_info(value=None, count=0, level=len(navigation_stack))
        return

    node = current_node.contents

    parent_btn.canvas.itemconfig(parent_btn.text, text=str(node.index))
    parent_btn.show()

    update_info(value=node.data, count=lib.countNodes(tree_root), level=len(navigation_stack))

    if node.left:
        left_btn.canvas.itemconfig(left_btn.text, text=str(node.left.contents.index))
        left_btn.show()
    else:
        left_btn.hide()

    if node.right:
        right_btn.canvas.itemconfig(right_btn.text, text=str(node.right.contents.index))
        right_btn.show()
    else:
        right_btn.hide()

def navigate_to_child(node_ptr, is_left=True):
    global current_node

    if not node_ptr: return

    navigation_stack.append(current_node)

    current_node = node_ptr

    update_tree_display()

    direction = "влево" if is_left else "вправо"
    print(f"Переход {direction} к узлу с индексом {node_ptr.contents.index}")

def on_parent_click():
    global current_node

    if not navigation_stack:
        print("Уже на корневом узле, переход вверх невозможен")
        return

    current_node = navigation_stack.pop()

    update_tree_display()

    print(f"Возврат к узлу с индексом {current_node.contents.index}")

def on_left_click():
    if current_node and current_node.contents.left:
        navigate_to_child(current_node.contents.left, is_left=True)

def on_right_click():
    if current_node and current_node.contents.right:
        navigate_to_child(current_node.contents.right, is_left=False)

tree_root = None
navigation_stack = []
current_node = None

win = Tk()
win.title("Бинарное дерево")
win.geometry("600x400")
win.minsize(600, 400)

win.protocol("WM_DELETE_WINDOW", finish)

add_btn = Button(text="Добавление", font=("Cascadia Code", 12), command=add_node)
del_btn = Button(text="Удаление", font=("Cascadia Code", 12), command=delete_node)
fnd_btn = Button(text="Поиск", font=("Cascadia Code", 12), command=find_node)
ext_btn = Button(text="Выход", font=("Cascadia Code", 12), command=finish)

root_btn = CircleButton(win, "Создать\n дерево", lambda: create_tree_(), 375, 110)
parent_btn = CircleButton(win, "", lambda: on_parent_click(), 375, 110)
left_btn = CircleButton(win, "", lambda: on_left_click(), 300, 240)
right_btn = CircleButton(win, "", lambda: on_right_click(), 450, 240)

parent_btn.hide()
left_btn.hide()
right_btn.hide()

add_btn.place(width=200, height=60, x=30, y=50)
del_btn.place(width=200, height=60, x=30, y=120)
fnd_btn.place(width=200, height=60, x=30, y=190)
ext_btn.place(width=200, height=60, x=30, y=260)

info_label = Label(win, text="Текущее значение:\n —", font=("Cascadia Code", 12))
info_label.place(x=342, y=40)

count_label = Label(win, text="Количество узлов: 0\n Уровень: 0", font=("Cascadia Code", 10), fg="gray")
count_label.place(x=30, y=330)

win.bind("<Escape>", escape_)
win.mainloop()