
import re
import json
from functools import reduce
from datetime import date, timedelta
# =====================================================================
# PART 1: Abdelrahman - LibraryItem / Book / Magazine / DigitalResource
# ======================================================================
class LibraryItem():
    def __init__(self, title, item_id, category, status):
        self.title = title
        self.item_id = item_id
        self.category = category
        self.status = status

    def display_info(self):
        print(f'title: {self.title}')
        print(f'item_id: {self.item_id}')
        print(f'category: {self.category}')
        print(f'status: {self.status}')

    def borrow_rule(self):
        raise NotImplementedError("Subclass must implement borrow_rule")

    def is_available(self):
        return self.status == "available"

    def mark_borrowed(self):
        self.status = "borrowed"

    def mark_returned(self):
        self.status = "available"

    def __str__(self):
        return f"[{self.item_id}] {self.title} | {self.category} | {self.status}"


# ___________ هنا ي شباب كلاس الكتب اللي بيورث من الكلاس الاب _________
class Book(LibraryItem):
    def __init__(self, title, item_id, category, status, author, pages):
        super().__init__(title, item_id, category, status)
        self.author = author
        self.pages = pages

    def display_info(self):
        super().display_info()
        print(f"Author: {self.author}")
        print(f"Pages: {self.pages}")

    def borrow_rule(self):
        return {"max_days": 15, "daily_fee": 2}

# __________ هنا ي شباب كلاس المجله اللي بتورث من كلاس الاب _________
class Magazine(LibraryItem):
    def __init__(self, title, item_id, category, status, publisher):
        super().__init__(title, item_id, category, status)
        self.publisher = publisher

    def display_info(self):
        super().display_info()
        print(f"Publisher: {self.publisher}")

    def borrow_rule(self):
        return {"max_days": 7, "daily_fee": 5}

# ____________ هنا ي شباب كلاس المصادر الرقميه اللي بيرث من كلاس الاب __________
class DigitalResource(LibraryItem):
    def __init__(self, title, item_id, category, status, file_format, download_link):
        super().__init__(title, item_id, category, status)
        self.file_format = file_format
        self.download_link = download_link

    def display_info(self):
        super().display_info()
        print(f"file_format: {self.file_format}")
        print(f"download_link: {self.download_link}")

    def borrow_rule(self):
        return {"max_days": 5, "daily_fee": 1}

# ======================================================================
# PART 2: Habiba - Validators / Member / Register / Add item / JSON
# ======================================================================

def validate_member_id(member_id):
    if not re.fullmatch(r"M\d{3,5}", member_id):
        raise ValueError("Invalid member ID. Example: M001")
    return member_id

def validate_email(email):
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email):
        raise ValueError("Invalid email. Example: name@example.com")
    return email


class Member():
    def __init__(self, name, member_id, email):
        self.name = name
        self.member_id = validate_member_id(member_id)
        self.email = validate_email(email)
        self.borrowed_items = []

    def display(self):
        print(f'name: {self.name}')
        print(f'member_id: {self.member_id}')
        print(f'email: {self.email}')
        print(f'borrowed_items: {self.borrowed_items}')


# ================= Register member (بيطلب من المستخدم) =================
members = {}

def register_member(members=members):
    print("\n--- Register Member ---")
    name = input("Name: ").strip()
    while not name:  # FIX: empty name not allowed
        print("Error: name cannot be empty")
        name = input("Name: ").strip()
    while True:
        try:
            member_id = validate_member_id(input("Member ID (e.g. M001): ").strip())
            if member_id in members:
                raise ValueError("This member ID already exists")
            break
        except ValueError as e:
            print("Error:", e, "- try again")
    while True:
        try:
            email = validate_email(input("Email: ").strip())
            if any(m.email.lower() == email.lower() for m in members.values()):
                raise ValueError("This email already exists")
            break
        except ValueError as e:
            print("Error:", e, "- try again")
    member = Member(name, member_id, email)
    members[member_id] = member
    print("Member registered successfully:")
    member.display()

# ================= Add item (بيطلب من المستخدم، على كلاسات الجزء الأول) =================
items = {}

def add_item(items=items):
    print("\n--- Add Item ---")
    print("1) Book  2) Magazine  3) Digital Resource")
    while True:
        choice = input("Choose type: ").strip()
        if choice in ("1", "2", "3"):
            break
        print("Error: choose 1, 2 or 3")
    title = input("Title: ").strip()
    while not title:
        print("Error: title cannot be empty")
        title = input("Title: ").strip()
    while True:
        item_id = input("Item ID: ").strip()
        if not item_id:
            print("Error: ID cannot be empty")
        elif item_id in items:
            print("Error: This item ID already exists")
        else:
            break
    category = input("Category: ").strip()

    if choice == "1":
        author = input("Author: ").strip()
        while True:
            try:
                pages = int(input("Pages: ").strip())
                if pages <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Error: pages must be a positive number")
        item = Book(title, item_id, category, "available", author, pages)
    elif choice == "2":
        publisher = input("Publisher: ").strip()
        item = Magazine(title, item_id, category, "available", publisher)
    else:
        file_format = input("File format: ").strip()
        download_link = input("Download link: ").strip()
        item = DigitalResource(title, item_id, category, "available", file_format, download_link)
    items[item_id] = item
    print("Item added successfully:")
    item.display_info()


# ================= JSON save / load =================
DATA_FILE = "library_data.json"
ITEM_TYPES = {"Book": Book, "Magazine": Magazine, "DigitalResource": DigitalResource}

def save_data(items=items, members=members, borrow_records=()):
    data = {
        "items": [{"type": type(i).__name__, **vars(i)} for i in items.values()],
        "members": [vars(m) for m in members.values()],
        "borrow_records": [
            {
                "item_id": r.item_id,
                "member_id": r.member_id,
                "borrow_date": r.borrow_date.isoformat(),
                "due_date": r.due_date.isoformat(),
                "return_date": r.return_date.isoformat() if r.return_date else None,
                "late_fee": r.late_fee,
            }
            for r in borrow_records
        ],
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Data saved to {DATA_FILE}")

def load_data(items=items, members=members, borrow_records=None):
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for entry in data["items"]:
            entry = dict(entry)
            cls = ITEM_TYPES[entry.pop("type")]
            items[entry["item_id"]] = cls(**entry)
        for entry in data["members"]:
            m = Member(entry["name"], entry["member_id"], entry["email"])
            m.borrowed_items = entry["borrowed_items"]
            members[m.member_id] = m
        if borrow_records is not None:
            for e in data.get("borrow_records", []):
                rec = BorrowRecord(
                    e["item_id"], e["member_id"],
                    date.fromisoformat(e["borrow_date"]),
                    date.fromisoformat(e["due_date"]),
                )
                if e["return_date"]:
                    rec.return_date = date.fromisoformat(e["return_date"])
                rec.late_fee = e["late_fee"]
                borrow_records.append(rec)
        print(f"Loaded {len(items)} items and {len(members)} members")
    except FileNotFoundError:
        print("No saved data yet, starting fresh")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        print("Saved file is corrupted, starting fresh")
        items.clear()
        members.clear()
        if borrow_records is not None:
            borrow_records.clear()

# ======================================================================
# PART 3: Anas - Exceptions / BorrowRecord / Late fee closure / Mixin
# ======================================================================
class BorrowingError(Exception):
    pass


class MemberNotFoundError(BorrowingError):
    pass


class ItemNotFoundError(BorrowingError):
    pass


class ItemUnavailableError(BorrowingError):
    pass


class ItemNotBorrowedError(BorrowingError):
    pass


class BorrowRecord:
    def __init__(self, item_id, member_id, borrow_date, due_date):
        self.item_id = item_id
        self.member_id = member_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = None
        self.late_fee = 0

    def is_active(self):
        return self.return_date is None

    def is_overdue(self, today=None):
        today = today or date.today()
        return self.is_active() and self.due_date < today


def create_late_fee_calculator(fee_per_day):
    total_fees = 0

    def calculate_late_fee(due_date, return_date, daily_fee=None):
        nonlocal total_fees

        late_days = max((return_date - due_date).days, 0)

        rate = fee_per_day if daily_fee is None else daily_fee
        fee = late_days * rate

        total_fees += fee

        return fee

    def get_total_fees():
        return total_fees

    return calculate_late_fee, get_total_fees


class BorrowingReturningMixin:

    def initialize_borrowing(self, fee_per_day=5):
        self.borrow_records = []

        (
            self.calculate_late_fee,
            self.get_total_late_fees
        ) = create_late_fee_calculator(fee_per_day)

    def borrow_item(self, member_id, item_id):

        if member_id not in self.members:
            raise MemberNotFoundError("Member does not exist.")

        if item_id not in self.items:
            raise ItemNotFoundError("Item does not exist.")

        member = self.members[member_id]
        item = self.items[item_id]

        if not item.is_available():
            raise ItemUnavailableError(
                "This item is currently unavailable."
            )

        borrow_date = date.today()

        borrowing_days = item.borrow_rule()["max_days"]

        due_date = borrow_date + timedelta(days=borrowing_days)

        record = BorrowRecord(
            item_id,
            member_id,
            borrow_date,
            due_date
        )

        item.mark_borrowed()  # FIX: use item method

        member.borrowed_items.append(item_id)

        self.borrow_records.append(record)

        return record

    def return_item(self, member_id, item_id):

        if member_id not in self.members:
            raise MemberNotFoundError("Member does not exist.")

        if item_id not in self.items:
            raise ItemNotFoundError("Item does not exist.")

        member = self.members[member_id]

        if item_id not in member.borrowed_items:
            raise ItemNotBorrowedError(
                "This member has not borrowed this item."
            )

        record = next(
            (
                r for r in reversed(self.borrow_records)
                if r.item_id == item_id
                   and r.member_id == member_id
                   and r.is_active()
            ),
            None
        )

        if record is None:
            raise ItemNotBorrowedError(
                "No active borrowing record found."
            )

        return_date = date.today()

        late_fee = self.calculate_late_fee(
            record.due_date,
            return_date,
            self.items[item_id].borrow_rule()["daily_fee"]
        )

        record.return_date = return_date
        record.late_fee = late_fee

        self.items[item_id].mark_returned()

        member.borrowed_items.remove(item_id)

        return {
            "item_title": self.items[item_id].title,
            "member_name": member.name,
            "borrow_date": record.borrow_date,
            "due_date": record.due_date,
            "return_date": return_date,
            "late_days": max(
                (return_date - record.due_date).days, 0
            ),
            "late_fee": late_fee
        }

    def show_borrowed_items(self, member_id):

        if member_id not in self.members:
            raise MemberNotFoundError("Member does not exist.")

        member = self.members[member_id]

        return [
            self.items[item_id].title
            for item_id in member.borrowed_items
        ]

    def show_borrowing_history(self):

        for record in iter(self.borrow_records):
            print(
                f"Item ID: {record.item_id} | "
                f"Member ID: {record.member_id} | "
                f"Borrow Date: {record.borrow_date} | "
                f"Due Date: {record.due_date} | "
                f"Return Date: {record.return_date} | "
                f"Late Fee: {record.late_fee} EGP"
            )


# ======================================================================
# PART 4: Bilal - LibraryManager / Search / Reports / Menu
# ======================================================================

class DeletionError(BorrowingError):
    """Raised when an item/member cannot be deleted (e.g. still borrowed)."""
    pass


# ---------- Custom iterator over the catalog ----------
class CatalogIterator:
    # بيعدّي على سجلات الكتالوج واحد واحد (مرتبين بالـ ID)
    def __init__(self, items):
        self._items = sorted(items, key=lambda item: item.item_id)
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._items):
            raise StopIteration
        item = self._items[self._index]
        self._index += 1
        return item


# ---------- Manager ----------
class LibraryManager(BorrowingReturningMixin):

    UPDATABLE_FIELDS = ("title", "category")

    def __init__(self):
        self.items = {}
        self.members = {}
        self.initialize_borrowing()

    def catalog(self):
        return CatalogIterator(self.items.values())

    def save(self):
        save_data(self.items, self.members, self.borrow_records)

    def load(self):
        load_data(self.items, self.members, self.borrow_records)

    # ----- Search -----
    @staticmethod
    def _searchable_text(item):
        # كل خصائص العنصر (title, category, author...) ماعدا اللينك
        return " ".join(str(v) for k, v in vars(item).items() if k != "download_link")

    def search_catalog(self, keyword):
        keyword = keyword.strip()
        if not keyword:
            raise ValueError("Search text cannot be empty.")
        try:
            pattern = re.compile(keyword, re.IGNORECASE)
        except re.error:
            raise ValueError("Invalid search pattern.")
        # filter + lambda
        return list(filter(lambda item: pattern.search(self._searchable_text(item)), self.catalog()))


    def get_available_items(self):
        return list(filter(lambda item: item.is_available(), self.catalog()))

    def get_overdue_records(self, today=None):
        return list(filter(lambda record: record.is_overdue(today), self.borrow_records))

    def availability_summary(self):
        total = len(self.items)
        available = len(self.get_available_items())
        return total, available, total - available

    def category_report(self):

        def add_to_category(acc, item):
            total, available = acc.get(item.category, (0, 0))
            acc[item.category] = (total + 1, available + (1 if item.is_available() else 0))
            return acc

        return reduce(add_to_category, self.catalog(), {})

    def overdue_report(self, today=None):
        today = today or date.today()

        def describe(record):
            item = self.items[record.item_id]
            member = self.members.get(record.member_id)
            days_late = (today - record.due_date).days
            return {
                "title": item.title,
                "member": member.name if member else record.member_id,
                "due_date": record.due_date,
                "days_late": days_late,
                "fee": days_late * item.borrow_rule()["daily_fee"],
            }

        return list(map(describe, self.get_overdue_records(today)))

    def total_fees_collected(self):
        return reduce(lambda total, record: total + record.late_fee, self.borrow_records, 0)

    # ----- Update / Delete -----
    def update_item(self, item_id, field, new_value):
        if item_id not in self.items:
            raise ItemNotFoundError("Item does not exist.")
        if field not in self.UPDATABLE_FIELDS:
            raise ValueError("You can only update: " + ", ".join(self.UPDATABLE_FIELDS))
        new_value = new_value.strip()
        if not new_value:
            raise ValueError("New value cannot be empty.")
        setattr(self.items[item_id], field, new_value)
        return self.items[item_id]

    def delete_item(self, item_id):
        if item_id not in self.items:
            raise ItemNotFoundError("Item does not exist.")
        if not self.items[item_id].is_available():
            raise DeletionError("Cannot delete an item that is currently borrowed.")
        del self.items[item_id]

    def delete_member(self, member_id):
        if member_id not in self.members:
            raise MemberNotFoundError("Member does not exist.")
        if self.members[member_id].borrowed_items:
            raise DeletionError("Cannot delete a member who still has borrowed items.")
        del self.members[member_id]

    def load_sample_data(self):
        today = date.today()
        self.items["B001"] = Book("Python Crash Course", "B001", "Programming", "available", "Eric Matthes", 544)
        self.items["B002"] = Book("Clean Code", "B002", "Programming", "available", "Robert Martin", 464)
        self.items["MG001"] = Magazine("National Geographic", "MG001", "Science", "available", "NatGeo Society")
        self.items["D001"] = DigitalResource("Intro to Data Science", "D001", "Science", "available", "PDF",
                                             "https://example.com/ds.pdf")
        self.members["M001"] = Member("Habiba", "M001", "habiba@example.com")
        self.members["M002"] = Member("Anas", "M002", "anas@example.com")

        overdue = BorrowRecord("B002", "M002", today - timedelta(days=20), today - timedelta(days=5))
        self.items["B002"].mark_borrowed()
        self.members["M002"].borrowed_items.append("B002")
        self.borrow_records.append(overdue)
        print("Sample data loaded.")

    # ================= Menu handlers (بيسألوا المستخدم ويطبعوا) =================
    def add_new_item(self):
        add_item(self.items)

    def register_new_member(self):
        register_member(self.members)

    def menu_borrow(self):
        print("\n--- Borrow Item ---")
        member_id = validate_member_id(input("Member ID: ").strip())
        item_id = input("Item ID: ").strip()
        record = self.borrow_item(member_id, item_id)
        item = self.items[item_id]
        rule = item.borrow_rule()
        print(f'Borrowed "{item.title}" ({type(item).__name__}).')
        print(f"Due date: {record.due_date} ({rule['max_days']} days, late fee {rule['daily_fee']} EGP/day)")

    def menu_return(self):
        print("\n--- Return Item ---")
        member_id = validate_member_id(input("Member ID: ").strip())
        item_id = input("Item ID: ").strip()
        result = self.return_item(member_id, item_id)
        print(f'Returned "{result["item_title"]}" by {result["member_name"]}.')
        if result["late_days"] > 0:
            print(f'Late by {result["late_days"]} day(s). Fee: {result["late_fee"]} EGP')
        else:
            print("Returned on time. No fee.")

    def menu_search(self):
        print("\n--- Search Catalog ---")
        results = self.search_catalog(input("Search (title, author, category, status, ID - regex allowed): "))
        if not results:
            print("No matching items.")
            return
        print(f"Found {len(results)} item(s):")
        for item in results:
            print(f"  {item}  ({type(item).__name__})")

    def menu_reports(self):
        print("\n--- Reports ---")
        print("1) Summary report  2) Overdue report  3) Borrowing history  4) Member's borrowed items")
        choice = input("Choose: ").strip()
        if choice == "1":
            self.print_summary_report()
        elif choice == "2":
            self.print_overdue_report()
        elif choice == "3":
            if not self.borrow_records:
                print("No borrowing history yet.")
            else:
                self.show_borrowing_history()
        elif choice == "4":
            member_id = validate_member_id(input("Member ID: ").strip())
            titles = self.show_borrowed_items(member_id)
            print("Borrowed items:", ", ".join(titles) if titles else "none")
        else:
            raise ValueError("Choose 1, 2, 3 or 4.")

    def print_summary_report(self):
        total, available, borrowed = self.availability_summary()
        print("\n===== Library Report =====")
        print(f"Items: {total} total | {available} available | {borrowed} borrowed")
        print("Categories:")
        for category, (count, free) in sorted(self.category_report().items()):
            print(f"  {category}: {count} item(s), {free} available")
        self.print_overdue_report()
        print(f"Late fees collected: {self.total_fees_collected()} EGP "
              f"(this session: {self.get_total_late_fees()} EGP)")

    def print_overdue_report(self):
        overdue = self.overdue_report()
        if not overdue:
            print("Overdue: none")
            return
        print(f"Overdue ({len(overdue)}):")
        for row in overdue:
            print(f'  - "{row["title"]}" | {row["member"]} | due {row["due_date"]} | '
                  f'{row["days_late"]} day(s) late | fee so far: {row["fee"]} EGP')

    def menu_update(self):
        print("\n--- Update Item ---")
        item_id = input("Item ID: ").strip()
        field = input("Field to update (title / category): ").strip().lower()
        new_value = input("New value: ")
        item = self.update_item(item_id, field, new_value)
        print("Updated:", item)

    def menu_delete(self):
        print("\n--- Delete ---")
        print("1) Item  2) Member")
        kind = input("Choose: ").strip()
        if kind == "1":
            target = input("Item ID: ").strip()
        elif kind == "2":
            target = validate_member_id(input("Member ID: ").strip())
        else:
            raise ValueError("Choose 1 or 2.")
        if input(f"Delete {target}? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        if kind == "1":
            self.delete_item(target)
        else:
            self.delete_member(target)
        print(f"{target} deleted.")

    # ================= Main menu loop (يشتغل لحد Quit) =================
    def run(self):
        actions = {
            "1": ("Add item", self.add_new_item),
            "2": ("Register member", self.register_new_member),
            "3": ("Borrow item", self.menu_borrow),
            "4": ("Return item", self.menu_return),
            "5": ("Search catalog", self.menu_search),
            "6": ("Show reports", self.menu_reports),
            "7": ("Update item", self.menu_update),
            "8": ("Delete item/member", self.menu_delete),
        }
        while True:
            print("\n===== Smart Library System =====")
            for key, (label, _) in actions.items():
                print(f"{key}. {label}")
            print("9. Quit")
            try:
                choice = input("Choose: ").strip()
                if choice == "9":
                    print("Goodbye!")
                    break
                if choice not in actions:
                    print("Invalid choice. Please choose 1-9.")
                    continue
                actions[choice][1]()
            except (BorrowingError, ValueError) as e:
                print("Error:", e)
            except (KeyboardInterrupt, EOFError):
                print("\nInput closed. Exiting.")
                break
            except Exception as e:  # آخر حماية عشان البرنامج مايكراشش
                print(f"Unexpected error ({type(e).__name__}): {e}")


def main():
    manager = LibraryManager()
    manager.load()
    if not manager.items and not manager.members:
        if input("No saved data. Load sample data? (y/n): ").strip().lower() == "y":
            manager.load_sample_data()
    manager.run()
    manager.save()


if __name__ == "__main__":
    main()