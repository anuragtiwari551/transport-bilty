
from django.db import models

class Consignor(models.Model):
    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.name


class Consignee(models.Model):
    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.name

class Vehicle(models.Model):
    vehicle_no = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.vehicle_no


class Driver(models.Model):
    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.name        


class Bilty(models.Model):
    bilty_no = models.CharField(max_length=50, unique=True)
    date = models.DateField()
    consignor = models.ForeignKey(Consignor, on_delete=models.CASCADE)
    consignee = models.ForeignKey(Consignee, on_delete=models.CASCADE)

    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True)

    goods = models.CharField(max_length=100)
    weight = models.FloatField()
    freight = models.FloatField()

    def __str__(self):
        return self.bilty_no



