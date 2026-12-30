
from abc import ABC, abstractmethod
import json


# Custom Exception
class FoodDeliveryError(Exception):
    pass


class InsufficientBalanceError(FoodDeliveryError):
    pass


#user
class User:

    def __init__(self, name, email):
        self.name = name
        self.email = email

    def display(self):
        print(self.name, self.email)


#customer
class Customer(User):

    def __init__(self, name, email, balance):
        super().__init__(name, email)
        self.__balance = balance

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, amount):
        if amount < 0:
            raise ValueError("Invalid balance")
        self.__balance = amount

    def deduct(self, amount):
        if amount > self.__balance:
            raise InsufficientBalanceError("Insufficient balance")
        self.__balance -= amount


#delivery
class DeliveryPartner(User):

    def __init__(self, name, email, vehicle):
        super().__init__(name, email)
        self.vehicle = vehicle

    def display(self):
        super().display()
        print("Vehicle:", self.vehicle)


# Food 
class FoodItem:

    def __init__(self, name, price):
        self.name = name
        self.price = price


class Restaurant:

    def __init__(self, name):
        self.name = name
        self.menu = []

    def add_food(self, food):
        self.menu.append(food)


# Cart
class Cart:

    def __init__(self):
        self.items = []

    def add_item(self, food, quantity=1):
        if quantity <= 0:
            raise ValueError("Invalid quantity")

        self.items.append((food, quantity))

    def total(self):
        return sum(food.price * qty for food, qty in self.items)


# Payment
class PaymentMethod(ABC):

    @abstractmethod
    def pay(self, amount, customer):
        pass

class WalletPayment(PaymentMethod):

    def pay(self, amount, customer):
        customer.deduct(amount)
        print("Paid using Wallet")


class CardPayment(PaymentMethod):

    def pay(self, amount, customer):
        print("Paid using Card")


class CashPayment(PaymentMethod):

    def pay(self, amount, customer):
        print("Cash on Delivery")


# Order
class OrderRepository(ABC):

    @abstractmethod
    def save(self, data):
        pass



class JSONRepository(OrderRepository):

    def save(self, data):
        try:
            with open("orders.json", "r") as file:
                orders = json.load(file)

        except (FileNotFoundError, json.JSONDecodeError):
            orders = []

        orders.append(data)

        with open("orders.json", "w") as file:
            json.dump(orders, file, indent=4)


# Order
class Order:

    counter = 1000

    def __init__(self, customer, restaurant, cart, payment, partner):
        Order.counter += 1
        self.order_id = Order.counter
        self.customer = customer
        self.restaurant = restaurant
        self.cart = cart
        self.payment = payment
        self.partner = partner

    def place_order(self):

        if not self.cart.items:
            raise FoodDeliveryError("Cart is empty")

        total = self.cart.total()
        self.payment.pay(total, self.customer)

        data = {
            "id": self.order_id,
            "customer": self.customer.name,
            "restaurant": self.restaurant.name,
            "total": total,
            "status": "Confirmed"
        }

        return data


# Service
class FoodDeliveryService:

    def __init__(self, repository):
        self.repository = repository

    def checkout(self, order):
        data = order.place_order()
        self.repository.save(data)
        print("Order Confirmed:", data)


# *args 
class Calculator:

    def add(self, *numbers):
        return sum(numbers)


# Main
def main():

    try:
        customer = Customer("Ajay", "ajay@gmail.com", 2000)
        customer.b=2000
        restaurant = Restaurant("Food Palace")

        biryani = FoodItem("Biryani", 250)
        burger = FoodItem("Burger", 150)

        restaurant.add_food(biryani)
        restaurant.add_food(burger)

        cart = Cart()
        cart.add_item(biryani, 2)
        cart.add_item(burger, 1)

        partner = DeliveryPartner("Rahul", "rahul@gmail.com", "Bike")

        payment = WalletPayment()

        order = Order(
            customer, restaurant, cart, payment, partner
        )

        service = FoodDeliveryService(JSONRepository())
        service.checkout(order)
        print("Initial Balance:",customer.b)

        print("Remaining Balance:", customer.balance)

       

    except (FoodDeliveryError, ValueError, OSError) as e:
        print("Error:", e)


if __name__ == "__main__":
    main()