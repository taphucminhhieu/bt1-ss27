from abc import ABC, abstractmethod


class VNPayGateway:
    def execute_pay(self, account, amount: float):
        print(
            f"[He thong VNPay]: Dang ket noi toi tai khoan {account.account_number}...")
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount: float):
        print(
            f"[He thong Viettel Money]: Dang ket noi toi tai khoan {account.account_number}...")
        account.withdraw(amount)


class InvalidGateway:
    pass


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        if not self.validate_account_number(account_number):
            raise ValueError(
                "So tai khoan khong hop le! Phai gom dung 10 chu so.")
        self.account_number = account_number
        self._account_holder = ""
        self.account_holder = account_holder
        self.__balance = float(initial_balance)

    @property
    def balance(self) -> float:
        return self.__balance

    def _update_balance(self, amount: float):
        self.__balance = amount

    @property
    def account_holder(self) -> str:
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        self._account_holder = " ".join(value.strip().upper().split())

    @abstractmethod
    def deposit(self, amount: float):
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, initial_balance: float, interest_rate: float):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount: float):
        if amount <= 0:
            print("Loi: So tien nap phai lon hon 0!")
            return
        self._update_balance(self.balance + amount)

    def withdraw(self, amount: float):
        penalty_fee = amount * 0.02
        total_deduct = amount + penalty_fee
        if total_deduct > self.balance:
            print("Loi: Giao dich that bai: So du khong du!")
            return False
        self._update_balance(self.balance - total_deduct)
        print("Thanh cong: Rut tien tu Tai khoan Tiet kiem thanh cong!")
        print(f"   - So tien rut: {amount:,.0f} VND")
        print(f"   - Phi phat rut truoc han (2%): {penalty_fee:,.0f} VND")
        return True

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._update_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, initial_balance: float, credit_limit: float):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount: float):
        self._update_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vuot qua han muc thau chi cho phep!")
        self._update_balance(self.balance - amount)
        print("Thanh cong: Rut tien tu Tai khoan Tin dung thanh cong!")
        print(f"   - So tien rut: {amount:,.0f} VND")
        return True


class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            cashback = amount * 0.01
            print(
                f"   [Uu dai Premium]: Ban duoc hoan tien 1% ({cashback:,.0f} VND) vao tai khoan!")
            return cashback
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number: str, account_holder: str, initial_balance: float, interest_rate: float):
        super().__init__(account_number, account_holder, initial_balance, interest_rate)

    def deposit(self, amount: float):
        if amount <= 0:
            print("Loi: So tien nap phai lon hon 0!")
            return
        reward = self.cashback_reward(amount)
        total_deposit = amount + reward
        self._update_balance(self.balance + total_deposit)


def process_payment(payment_gateway, account, amount: float):
    if not hasattr(payment_gateway, "execute_pay"):
        raise AttributeError(
            "Cong thanh toan khong hop le hoac chua duoc tich hop")
    payment_gateway.execute_pay(account, amount)
    print("Xac thuc thanh toan bang Duck Typing thanh cong!")
    print(f"Tai khoan da thanh toan hoa don gia tri: {amount:,.0f} VND.")


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        if current_account:
            print(
                f"Dang nhap: {current_account.account_holder} ({current_account.account_number})")
        print("1. Mo tai khoan moi (Chon loai tai khoan)")
        print("2. Xem thong tin & Kiem tra thu tu ke thua (MRO)")
        print("3. Giao dich Nap / Rut tien & Tinh diem thuong (Da hinh)")
        print("4. Tich luy / Ap dung lai suat dinh ky")
        print("5. Kiem tra tinh nang gop tai khoan & So sanh (Overloading)")
        print("6. Thanh toan hoa don qua Cong trung gian (Duck Typing)")
        print("7. Thoat chuong trinh")
        print("==============================================")

        choice = input("Chon chuc nang (1-7): ").strip()

        match choice:
            case "1":
                print("\n--- CHON LOAI TAI KHOAN ---")
                print("1. Savings Account (Tai khoan Tiet kiem)")
                print("2. Credit Account (Tai khoan Tin dung)")
                print("3. Hybrid Account (Tai khoan Da nang)")
                type_choice = input("Chon loai tai khoan (1-3): ").strip()

                acc_num = input("Nhap so tai khoan 10 chu so: ").strip()
                if not BaseAccount.validate_account_number(acc_num):
                    print("Loi: So tai khoan khong hop le! Phai gom dung 10 chu so.")
                    continue

                name = input("Nhap ten chu tai khoan: ")

                try:
                    match type_choice:
                        case "1":
                            rate = float(
                                input("Nhap lai suat nam (vi du 0.06): "))
                            new_acc = SavingsAccount(
                                acc_num, name, 10000000.0, rate)
                            print(
                                f"\nMo tai khoan Tiet kiem thanh cong!\nChu tai khoan: {new_acc.account_holder}")
                        case "2":
                            limit = float(
                                input("Nhap han muc tin dung (vi du 20000000): "))
                            new_acc = CreditAccount(acc_num, name, 0.0, limit)
                            print(
                                f"\nMo tai khoan Tin dung thanh cong!\nChu tai khoan: {new_acc.account_holder}")
                        case "3":
                            rate = float(
                                input("Nhap lai suat nam (vi du 0.06): "))
                            new_acc = HybridAccount(
                                acc_num, name, 10000000.0, rate)
                            print(
                                f"\nMo tai khoan Da nang thanh cong!\nChu tai khoan: {new_acc.account_holder}")
                        case _:
                            print("Loi: Lua chon khong hop le.")
                            continue

                    accounts.append(new_acc)
                    current_account = new_acc
                except Exception as e:
                    print(f"Loi: Co loi xay ra khi tao tai khoan: {e}")

            case "2":
                if not current_account:
                    print(
                        "Loi: He thong chua co thong tin tai khoan. Vui long mo tai khoan o Chuc nang 1 truoc.")
                    continue

                print("\n--- THONG TIN TAI KHOAN HIEN TAI ---")
                print(f"Loai tai khoan: {type(current_account).__name__}")
                print(f"Ngan hang: {current_account.bank_name}")
                print(f"So tai khoan: {current_account.account_number}")
                print(f"Chu tai khoan: {current_account.account_holder}")
                print(f"So du: {current_account.balance:,.0f} VND")

                if hasattr(current_account, "interest_rate"):
                    print(
                        f"Lai suat: {current_account.interest_rate * 100}% / nam")
                if hasattr(current_account, "credit_limit"):
                    print(
                        f"Han muc tin dung: {current_account.credit_limit:,.0f} VND")

                print(f"Danh sach MRO:")
                for cls_item in type(current_account).__mro__:
                    print(f"   -> {cls_item}")

            case "3":
                if not current_account:
                    print("Loi: Vui long mo tai khoan truoc!")
                    continue
                print("\n--- GIAO DICH NAP / RUT TIEN ---")
                print("1. Nap tien")
                print("2. Rut tien")
                tx_choice = input("Chon giao dich (1-2): ").strip()

                match tx_choice:
                    case "1":
                        amount = float(input("Nhap so tien nap: "))
                        current_account.deposit(amount)
                        print(
                            f"Nap tien thanh cong! So du moi: {current_account.balance:,.0f} VND")
                    case "2":
                        amount = float(input("Nhap so tien can rut: "))
                        try:
                            current_account.withdraw(amount)
                            print(
                                f"So du hien tai: {current_account.balance:,.0f} VND")
                        except ValueError as e:
                            print(f"Loi: Giao dich bi tu choi: {e}")
                    case _:
                        print("Loi: Lua chon khong hop le.")

            case "4":
                if not current_account:
                    print("Loi: Vui long mo tai khoan truoc!")
                    continue
                if isinstance(current_account, SavingsAccount):
                    print("\n--- TINH LAI DINH KY ---")
                    print(
                        f"So du truoc tinh lai: {current_account.balance:,.0f} VND")
                    interest_earned = current_account.apply_interest()
                    print(
                        f"Lai suat nam: {current_account.interest_rate * 100}%")
                    print(f"Tien lai nhan duoc: +{interest_earned:,.0f} VND")
                    print(
                        f"So du moi sau khi cong lai: {current_account.balance:,.0f} VND")
                else:
                    print("Loi: Tinh nang khong ho tro cho loai tai khoan nay.")

            case "5":
                if not current_account:
                    print("Loi: Vui long mo tai khoan truoc!")
                    continue
                if len(accounts) < 2:
                    print("Loi: He thong can it nhat 2 tai khoan de so sanh/gop.")
                    continue

                print("\n--- DONG BO & SO SANH TAI KHOAN (OPERATOR OVERLOADING) ---")
                print(
                    f"Tai khoan hien tai (A): {current_account.account_holder} (So du: {current_account.balance:,.0f} VND)")
                print("Danh sach tai khoan doi ung trong he thong:")
                for idx, acc in enumerate(accounts):
                    if acc != current_account:
                        print(
                            f"[{idx}] So TK: {acc.account_number} - {acc.account_holder} (So du: {acc.balance:,.0f} VND)")

                target_idx = int(
                    input("Chon so thu tu tai khoan doi ung (B): "))
                other_account = accounts[target_idx]

                if current_account < other_account:
                    print(
                        "[Ket qua So sanh (__lt__)]: So du tai khoan A NHO HON so du tai khoan B.")
                else:
                    print(
                        "[Ket qua So sanh (__lt__)]: So du tai khoan A LON HON HOAC BANG so du tai khoan B.")

                total_sum = current_account + other_account
                print(
                    f"[Ket qua Tong hop (__add__)]: Tong so tien so huu cua ca 2 tai khoan la: {total_sum:,.0f} VND.")

            case "6":
                if not current_account:
                    print("Loi: Vui long mo tai khoan truoc!")
                    continue
                print("\n--- THANH TOAN HOA DON QUA CONG TRUNG GIAN ---")
                print("1. Thanh toan qua VNPay")
                print("2. Thanh toan qua Viettel Money")
                print("3. Test Cong thanh toan loi")
                gateway_choice = input("Chon cong thanh toan (1-3): ").strip()

                match gateway_choice:
                    case "1":
                        gateway = VNPayGateway()
                    case "2":
                        gateway = ViettelMoneyGateway()
                    case "3":
                        gateway = InvalidGateway()
                    case _:
                        print("Loi: Lua chon khong hop le.")
                        continue

                bill_amount = float(input("Nhap so tien hoa don: "))

                try:
                    process_payment(gateway, current_account, bill_amount)
                    print(f"So du moi: {current_account.balance:,.0f} VND.")
                except AttributeError as e:
                    print(f"Loi he thong: {e}")
                except Exception as e:
                    print(f"Loi: Thanh toan that bai: {e}")

            case "7":
                print(
                    "\nCam on da trai nghiem he thong Vietcombank Digibank Pro Simulator!")
                break

            case _:
                print("Loi: Lua chon sai, vui long chon lai so tu 1 den 7.")


try:
    test_abstract = BaseAccount("0123456789", "Test Abstract")
except TypeError:
    pass

if __name__ == "__main__":
    main()
