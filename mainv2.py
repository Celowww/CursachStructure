# БЛОК 1 — Прямой алгоритм поиска подстроки

def direct_search(text: str, pattern: str) -> bool:
    text    = text.lower()
    pattern = pattern.lower()
    n, m = len(text), len(pattern)
    if m == 0:
        return True
    for i in range(n - m + 1):
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            return True
    return False

# БЛОК 2 — Узел АВЛ-дерева клиентов

class ClientNode:
    def __init__(self, drive_lic_num, full_name, passport, address):
        self.drive_lic_num = drive_lic_num
        self.full_name     = full_name
        self.passport      = passport
        self.address       = address
        self.left          = None
        self.right         = None
        self.height        = 1

# БЛОК 3 — АВЛ-дерево клиентов

class AVLTree:

    def __init__(self):
        self.root = None

    def _height(self, node):
        return node.height if node else 0

    def _bf(self, node):
        return self._height(node.right) - self._height(node.left)

    def _fix_height(self, node):
        node.height = 1 + max(self._height(node.left),
                               self._height(node.right))

    def _rotate_right(self, p):
        q      = p.left
        p.left = q.right
        q.right = p
        self._fix_height(p)
        self._fix_height(q)
        return q

    def _rotate_left(self, q):
        p       = q.right
        q.right = p.left
        p.left  = q
        self._fix_height(q)
        self._fix_height(p)
        return p

    def _balance(self, node):
        self._fix_height(node)
        if self._bf(node) == 2:       
            if self._bf(node.right) < 0:
                node.right = self._rotate_right(node.right)  
            return self._rotate_left(node)
        if self._bf(node) == -2:      
            if self._bf(node.left) > 0:
                node.left = self._rotate_left(node.left)    
            return self._rotate_right(node)
        return node                  
    
    def _insert(self, node, key, full_name, passport, address):
        if node is None:
            return ClientNode(key, full_name, passport, address)
        if key < node.drive_lic_num:
            node.left  = self._insert(node.left,  key, full_name, passport, address)
        elif key > node.drive_lic_num:
            node.right = self._insert(node.right, key, full_name, passport, address)
        else:
            print("  [!] Клиент с таким номером уже существует.")
            return node
        return self._balance(node)   

    def insert(self, key, full_name, passport, address):
        self.root = self._insert(self.root, key, full_name, passport, address)

    def _find(self, node, key):
        if node is None:
            return None
        if key == node.drive_lic_num:
            return node
        if key < node.drive_lic_num:
            return self._find(node.left, key)
        return self._find(node.right, key)

    def find(self, key):
        return self._find(self.root, key)

    def _min_node(self, node):
        while node.left:
            node = node.left
        return node

    def _remove_min(self, node):
        if node.left is None:
            return node.right
        node.left = self._remove_min(node.left)
        return self._balance(node)

    def _remove(self, node, key):
        if node is None:
            print("  [!] Клиент не найден.")
            return None
        if key < node.drive_lic_num:
            node.left  = self._remove(node.left, key)
        elif key > node.drive_lic_num:
            node.right = self._remove(node.right, key)
        else:
            if node.right is None:
                return node.left
            m       = self._min_node(node.right)
            m.right = self._remove_min(node.right)
            m.left  = node.left
            return self._balance(m)
        return self._balance(node)

    def remove(self, key):
        self.root = self._remove(self.root, key)

    def inorder(self, node=None, first=True):
        if first:
            node = self.root
        if node is None:
            return
        self.inorder(node.left,  first=False)
        print(f"  {node.drive_lic_num} | {node.full_name} | {node.address}")
        self.inorder(node.right, first=False)

    def postorder_search(self, node, fragment, result):
        if node is None:
            return
        self.postorder_search(node.left,  fragment, result)
        self.postorder_search(node.right, fragment, result)
        if (direct_search(node.full_name, fragment) or
                direct_search(node.address, fragment)):
            result.append(node)

# БЛОК 4 — Хеш-таблица автомобилей

EMPTY, OCCUPIED, DELETED = 0, 1, 2
TABLE_SIZE = 101  

class CarSlot:
    def __init__(self):
        self.state     = EMPTY
        self.reg_num   = ''
        self.brand     = ''
        self.color     = ''
        self.year      = 0
        self.available = True


class HashTable:

    def __init__(self):
        self.table = [CarSlot() for _ in range(TABLE_SIZE)]
        self.count = 0

    def _hash(self, key: str) -> int:
        h, p = 0, 1
        for ch in key:
            h = (h + ord(ch) * p) % TABLE_SIZE
            p = (p * 31)           % TABLE_SIZE
        return h

    def insert(self, reg_num, brand, color, year) -> bool:
        if self.count >= TABLE_SIZE:
            print("  [!] Таблица заполнена!")
            return False
        h         = self._hash(reg_num)
        first_del = -1
        for i in range(TABLE_SIZE):
            idx = (h + i) % TABLE_SIZE
            if self.table[idx].state == EMPTY:
                pos = first_del if first_del != -1 else idx
                s = self.table[pos]
                s.state, s.reg_num  = OCCUPIED, reg_num
                s.brand, s.color    = brand, color
                s.year, s.available = year, True
                self.count += 1
                if i > 0:
                    print(f"  [i] Коллизия! Автомобиль помещён в ячейку {pos}.")
                return True
            if self.table[idx].state == DELETED and first_del == -1:
                first_del = idx
            if (self.table[idx].state == OCCUPIED and
                    self.table[idx].reg_num == reg_num):
                print("  [!] Автомобиль с таким номером уже существует.")
                return False
        return False

    def find(self, reg_num):
        h = self._hash(reg_num)
        for i in range(TABLE_SIZE):
            idx = (h + i) % TABLE_SIZE
            if self.table[idx].state == EMPTY:
                return None
            if (self.table[idx].state == OCCUPIED and
                    self.table[idx].reg_num == reg_num):
                return self.table[idx]
        return None

    def remove(self, reg_num) -> bool:
        slot = self.find(reg_num)
        if slot is None:
            print("  [!] Автомобиль не найден.")
            return False
        slot.state = DELETED
        self.count -= 1
        return True

    def all_cars(self):
        return [s for s in self.table if s.state == OCCUPIED]
    

# БЛОК 5 — Циклический двунаправленный список и сортировка включением (журнал проката)

class ListNode:
    def __init__(self, drive_lic_num='', reg_num='',
                 date_out='', date_in=''):
        self.drive_lic_num = drive_lic_num
        self.reg_num       = reg_num
        self.date_out      = date_out
        self.date_in       = date_in
        self.next = None
        self.prev = None


class CyclicList:

    def __init__(self):
        self.sentinel      = ListNode()
        self.sentinel.next = self.sentinel
        self.sentinel.prev = self.sentinel
        self.size = 0

    def _insert_back(self, node):
        node.prev              = self.sentinel.prev
        node.next              = self.sentinel
        self.sentinel.prev.next = node
        self.sentinel.prev      = node
        self.size += 1

    def _insertion_sort(self):
        if self.sentinel.next == self.sentinel:
            return
        cur = self.sentinel.next.next
        while cur != self.sentinel:
            next_cur = cur.next
            j = cur.prev
            while j != self.sentinel and j.reg_num > cur.reg_num:
                j.reg_num,       j.next.reg_num       = j.next.reg_num,       j.reg_num
                j.drive_lic_num, j.next.drive_lic_num = j.next.drive_lic_num, j.drive_lic_num
                j.date_out,      j.next.date_out       = j.next.date_out,      j.date_out
                j.date_in,       j.next.date_in        = j.next.date_in,       j.date_in
                j = j.prev
            cur = next_cur

    def add_record(self, drive_lic_num, reg_num, date_out, date_in):
        node = ListNode(drive_lic_num, reg_num, date_out, date_in)
        self._insert_back(node)
        self._insertion_sort()

    def remove_record(self, reg_num, drive_lic_num) -> bool:
        cur = self.sentinel.next
        while cur != self.sentinel:
            if cur.reg_num == reg_num and cur.drive_lic_num == drive_lic_num:
                cur.prev.next = cur.next
                cur.next.prev = cur.prev
                self.size -= 1
                return True
            cur = cur.next
        return False

    def find_by_reg(self, reg_num):
        result, cur = [], self.sentinel.next
        while cur != self.sentinel:
            if cur.reg_num == reg_num:
                result.append(cur)
            cur = cur.next
        return result

    def find_by_client(self, drive_lic_num):
        result, cur = [], self.sentinel.next
        while cur != self.sentinel:
            if cur.drive_lic_num == drive_lic_num:
                result.append(cur)
            cur = cur.next
        return result

    def print_all(self):
        cur = self.sentinel.next
        if cur == self.sentinel:
            print("  Журнал пуст.")
            return
        while cur != self.sentinel:
            print(f"  Клиент: {cur.drive_lic_num} | "
                  f"Авто: {cur.reg_num} | "
                  f"Выдано: {cur.date_out} | "
                  f"Возврат: {cur.date_in}")
            cur = cur.next

# БЛОК 6 — Демонстрационные функции для защиты

def show_hash_table(ht):
    print("\n" + "="*60)
    print("  ХЕШ-ТАБЛИЦА АВТОМОБИЛЕЙ")
    print("="*60)
    print(f"  Размер таблицы: {TABLE_SIZE} ячеек | Занято: {ht.count}")
    print("-"*60)

    occupied = []
    for i in range(TABLE_SIZE):
        slot = ht.table[i]
        if slot.state == OCCUPIED:
            h = ht._hash(slot.reg_num)
            collision = "  <== КОЛЛИЗИЯ! (сдвинут из ячейки " + str(h) + ")" if h != i else ""
            occupied.append((i, slot, h, collision))

    if not occupied:
        print("  Таблица пуста.")
    else:
        for i, slot, h, collision in occupied:
            status = "доступен" if slot.available else "выдан   "
            print(f"  Ячейка [{i:>3}] | Хеш={h:>3} | {slot.reg_num:<12} | "
                  f"{slot.brand:<16} | {status}{collision}")

    print("="*60)


def show_avl_tree(node, prefix="", is_left=None):
    if node is None:
        return
    if is_left is None:
        connector = "[КОРЕНЬ]── "
    elif is_left:
        connector = "├──[Л]── "
    else:
        connector = "└──[П]── "

    print(prefix + connector +
          f"{node.drive_lic_num} | {node.full_name} | высота={node.height}")

    if node.left or node.right:
        child_prefix = prefix + ("│        " if is_left else "         ")
        show_avl_tree(node.left,  child_prefix, True)
        show_avl_tree(node.right, child_prefix, False)


def show_cyclic_list(clist):
    print("\n" + "="*60)
    print("  ЦИКЛИЧЕСКИЙ ДВУНАПРАВЛЕННЫЙ СПИСОК (ЖУРНАЛ)")
    print("="*60)

    if clist.sentinel.next == clist.sentinel:
        print("  Список пустой.")
        print("="*60)
        return

    nodes = []
    cur = clist.sentinel.next
    while cur != clist.sentinel:
        nodes.append(cur)
        cur = cur.next

    print(f"  Элементов в списке: {len(nodes)}")
    print()
    print("  Кольцо (все ссылки next →):")
    print("  [SENTINEL] →→ ", end="")
    for i, node in enumerate(nodes):
        print(f"[{node.reg_num}]", end="")
        if i < len(nodes) - 1:
            print(" →→ ", end="")
    print(" →→ [SENTINEL]")
    print()
    print("  Кольцо (все ссылки prev ←):")
    print("  [SENTINEL] ←← ", end="")
    for i, node in enumerate(reversed(nodes)):
        print(f"[{node.reg_num}]", end="")
        if i < len(nodes) - 1:
            print(" ←← ", end="")
    print(" ←← [SENTINEL]")
    print("-"*60)

    for i, node in enumerate(nodes):
        prev_name = "SENTINEL" if node.prev == clist.sentinel else node.prev.reg_num
        next_name = "SENTINEL" if node.next == clist.sentinel else node.next.reg_num
        print(f"  [{i+1}] Авто: {node.reg_num} | Клиент: {node.drive_lic_num}")
        print(f"       Выдан: {node.date_out} | Вернуть: {node.date_in}")
        print(f"       ← prev: [{prev_name}]   next: [{next_name}] →")
        print()

    print("="*60)


# БЛОК 7 — Меню и главная функция main

def print_menu():
    print("\n" + "=" * 50)
    print("       БЮРО ПРОКАТА АВТОМОБИЛЕЙ")
    print("=" * 50)
    print("  --- КЛИЕНТЫ ---")
    print("  1.  Зарегистрировать клиента")
    print("  2.  Снять клиента с обслуживания")
    print("  3.  Просмотр всех клиентов")
    print("  4.  Очистить данные о клиентах")
    print("  5.  Поиск клиента по № удостоверения")
    print("  6.  Поиск клиента по ФИО / адресу")
    print("  --- АВТОМОБИЛИ ---")
    print("  7.  Добавить автомобиль")
    print("  8.  Удалить автомобиль")
    print("  9.  Просмотр всех автомобилей")
    print("  10. Поиск авто по рег. номеру")
    print("  11. Поиск авто по марке")
    print("  12. Отправить авто в ремонт")
    print("  13. Принять авто из ремонта")
    print("  --- ПРОКАТ ---")
    print("  14. Выдать авто клиенту")
    print("  15. Принять возврат авто")
    print("  16. Просмотр журнала проката")
    print("  --- СИСТЕМА ---")
    print("  17. Загрузить тестовые данные")
    print("  --- ДЕМОНСТРАЦИЯ ---")
    print("  18. Показать хеш-таблицу (с коллизиями)")
    print("  19. Показать АВЛ-дерево (визуально)")
    print("  20. Показать список с указателями")
    print("  0.  Выход")
    print("=" * 50)


def load_test_data(avl, ht, clist):
    print("\n  Загружаем тестовые данные...")

    clients = [
        ("77 АВ 123456", "Иванов Иван Иванович",     "4507 111111", "г. Ростов-на-Дону, ул. Ленина, 5"),
        ("78 ВС 654321", "Петрова Анна Сергеевна",   "4508 222222", "г. Ростов-на-Дону, пр. Буденновский, 20"),
        ("79 КМ 111222", "Сидоров Пётр Алексеевич",  "4509 333333", "г. Таганрог, ул. Пушкина, 12"),
        ("80 ОР 333444", "Кузнецова Мария Ивановна",  "4510 444444", "г. Ростов-на-Дону, ул. Садовая, 8"),
        ("81 ТУ 777888", "Новиков Алексей Петрович",  "4511 555555", "г. Новочеркасск, ул. Горького, 3"),
    ]
    for lic, name, psp, addr in clients:
        avl.insert(lic, name, psp, addr)
    print(f"  Добавлено клиентов: {len(clients)}")

    cars = [
        ("А123СК-77", "Lada Granta",       "Красный",      2019),
        ("А123ВС-77", "Toyota Camry",     "Белый",       2020),
        ("Е321МО-77", "BMW 520d",         "Чёрный",      2019),
        ("С789НК-78", "Kia Rio",          "Серебристый", 2021),
        ("К654РТ-98", "Hyundai Elantra",  "Синий",       2018),
        ("М111УУ-77", "Lada Vesta",       "Белый",       2022),
    ]
    for reg, brand, color, year in cars:
        ht.insert(reg, brand, color, year)
    print(f"  Добавлено автомобилей: {len(cars)}")

    rentals = [
        ("77 АВ 123456", "А123ВС-77", "25.05.2026", "27.05.2026"),
        ("78 ВС 654321", "С789НК-78", "25.05.2026", "28.05.2026"),
    ]
    for lic, reg, d_out, d_in in rentals:
        slot = ht.find(reg)
        if slot:
            slot.available = False
        clist.add_record(lic, reg, d_out, d_in)
    print(f"  Добавлено записей о прокате: {len(rentals)}")
    print("  Тестовые данные загружены!\n")


def main():
    avl   = AVLTree()    
    ht    = HashTable()  
    clist = CyclicList()

    while True:
        print_menu()
        choice = input("Выбор: ").strip()

        if choice == "1":
            lic  = input("  № вод. удост. (пример: 77 АВ 123456): ").strip()
            name = input("  ФИО: ").strip()
            psp  = input("  Паспортные данные: ").strip()
            addr = input("  Адрес: ").strip()
            avl.insert(lic, name, psp, addr)
            print("  Клиент зарегистрирован.")

        elif choice == "2":
            lic = input("  № вод. удост.: ").strip()
            avl.remove(lic)
            print("  Готово.")

        elif choice == "3":
            if avl.root is None:
                print("  Нет клиентов.")
            else:
                print("  Все клиенты:")
                avl.inorder()

        elif choice == "4":
            avl.root = None
            print("  Данные о клиентах очищены.")

        elif choice == "5":
            lic  = input("  № вод. удост.: ").strip()
            node = avl.find(lic)
            if node:
                print(f"  Найден: {node.full_name}")
                print(f"  Паспорт: {node.passport}")
                print(f"  Адрес: {node.address}")
                recs = clist.find_by_client(lic)
                if recs:
                    print("  Выданные автомобили:")
                    for r in recs:
                        print(f"    {r.reg_num} — выдано {r.date_out}, возврат {r.date_in}")
                else:
                    print("  Нет выданных автомобилей.")
            else:
                print("  Клиент не найден.")

        elif choice == "6":
            fragment = input("  Введите фрагмент ФИО или адреса: ").strip()
            result = []
            avl.postorder_search(avl.root, fragment, result)
            if result:
                print(f"  Найдено: {len(result)} клиент(ов):")
                for n in result:
                    print(f"    {n.drive_lic_num} | {n.full_name} | {n.address}")
            else:
                print("  Ничего не найдено.")

        elif choice == "7":
            reg   = input("  Рег. номер (пример: А123ВС-77): ").strip()
            brand = input("  Марка: ").strip()
            color = input("  Цвет: ").strip()
            try:
                year = int(input("  Год выпуска: ").strip())
            except ValueError:
                print("  [!] Год должен быть числом.")
                continue
            if ht.insert(reg, brand, color, year):
                print("  Автомобиль добавлен.")

        elif choice == "8":
            reg = input("  Рег. номер: ").strip()
            if ht.remove(reg):
                print("  Автомобиль удалён.")

        elif choice == "9":
            cars = ht.all_cars()
            if not cars:
                print("  Нет автомобилей.")
            else:
                print(f"  Автомобилей в системе: {len(cars)}")
                for s in cars:
                    status = "в наличии" if s.available else "недоступен"
                    print(f"    {s.reg_num} | {s.brand} | "
                          f"{s.color} | {s.year} | {status}")

        elif choice == "10":
            reg  = input("  Рег. номер: ").strip()
            slot = ht.find(reg)
            if slot:
                status = "в наличии" if slot.available else "недоступен"
                print(f"  {slot.reg_num} | {slot.brand} | "
                      f"{slot.color} | {slot.year} | {status}")
                recs = clist.find_by_reg(reg)
                if recs:
                    for r in recs:
                        print(f"  Выдан клиенту: {r.drive_lic_num} "
                              f"(возврат {r.date_in})")
            else:
                print("  Автомобиль не найден.")

        elif choice == "11":
            brand = input("  Введите фрагмент марки: ").strip()
            found = [s for s in ht.all_cars() if direct_search(s.brand, brand)]
            if found:
                print(f"  Найдено: {len(found)}:")
                for s in found:
                    print(f"    {s.reg_num} | {s.brand} | {s.color} | {s.year}")
            else:
                print("  Ничего не найдено.")

        elif choice == "12":
            reg  = input("  Рег. номер: ").strip()
            slot = ht.find(reg)
            if slot is None:
                print("  [!] Автомобиль не найден.")
            elif not slot.available:
                print("  [!] Автомобиль уже недоступен.")
            else:
                slot.available = False
                print("  Автомобиль отправлен в ремонт.")

        elif choice == "13":
            reg  = input("  Рег. номер: ").strip()
            slot = ht.find(reg)
            if slot is None:
                print("  [!] Автомобиль не найден.")
            else:
                slot.available = True
                print("  Автомобиль принят из ремонта.")

        elif choice == "14":
            lic  = input("  № вод. удост. клиента: ").strip()
            reg  = input("  Рег. номер авто: ").strip()
            slot = ht.find(reg)
            cli  = avl.find(lic)
            if slot is None:
                print("  [!] Автомобиль не найден.")
            elif cli is None:
                print("  [!] Клиент не найден.")
            elif not slot.available:
                print("  [!] Автомобиль недоступен (выдан или в ремонте).")
            else:
                d_out = input("  Дата выдачи (ДД.ММ.ГГГГ): ").strip()
                d_in  = input("  Дата возврата (ДД.ММ.ГГГГ): ").strip()
                clist.add_record(lic, reg, d_out, d_in)
                slot.available = False
                print("  Автомобиль выдан.")

        elif choice == "15":
            reg = input("  Рег. номер авто: ").strip()
            lic = input("  № вод. удост. клиента: ").strip()
            if clist.remove_record(reg, lic):
                slot = ht.find(reg)
                if slot:
                    slot.available = True
                print("  Возврат зарегистрирован.")
            else:
                print("  [!] Запись о выдаче не найдена.")

        elif choice == "16":
            print("  Журнал проката:")
            clist.print_all()

        elif choice == "17":
            load_test_data(avl, ht, clist)

        elif choice == '18':
            show_hash_table(ht)

        elif choice == '19':
            print("\n" + "="*60)
            print("  АВЛ-ДЕРЕВО КЛИЕНТОВ")
            print("  [Л] = левый сын (ключ меньше родителя)")
            print("  [П] = правый сын (ключ больше родителя)")
            print("="*60)
            if avl.root is None:
                print("  Дерево пустое.")
            else:
                show_avl_tree(avl.root)
            print("="*60)

        elif choice == '20':
            show_cyclic_list(clist)

        elif choice == "0":
            print("  До свидания!")
            break

        else:
            print("  [!] Неверный ввод. Введите номер из меню.")


if __name__ == "__main__":
    main()