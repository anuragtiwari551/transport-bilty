from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Bilty, Consignor, Consignee, Vehicle, Driver

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

import re


# --------------------------------------------------
# LOGIN
# --------------------------------------------------
def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('bilty_list')
        else:
            return render(request, 'bilty/login.html', {
                'error': 'Invalid Username or Password'
            })

    return render(request, 'bilty/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


# --------------------------------------------------
# AUTO BILTY / LR NUMBER
# --------------------------------------------------
def get_next_bilty_no():
    last_bilty = Bilty.objects.order_by('-id').first()
    if not last_bilty:
        return "LR-1"

    numbers = re.findall(r'\d+', last_bilty.bilty_no)
    if numbers:
        return f"LR-{int(numbers[-1]) + 1}"

    return "LR-1"


# --------------------------------------------------
# HOME
# --------------------------------------------------
@login_required(login_url='login')
def home(request):
    return redirect('bilty_list')


# --------------------------------------------------
# BILTY LIST
# --------------------------------------------------
@login_required(login_url='login')
def bilty_list(request):
    data = Bilty.objects.all().order_by('-id')
    return render(request, 'bilty/bilty_list.html', {'data': data})


# --------------------------------------------------
# ADD BILTY
# --------------------------------------------------
@login_required(login_url='login')
def add_bilty(request):
    if request.method == 'POST':
        Bilty.objects.create(
            bilty_no=get_next_bilty_no(),
            date=request.POST.get('date'),
            consignor_id=request.POST.get('consignor'),
            consignee_id=request.POST.get('consignee'),
            vehicle_id=request.POST.get('vehicle'),
            driver_id=request.POST.get('driver'),
            goods=request.POST.get('goods'),
            weight=request.POST.get('weight'),
            freight=request.POST.get('freight')
        )
        return redirect('bilty_list')

    return render(request, 'bilty/add_bilty.html', {
        'consignors': Consignor.objects.all(),
        'consignees': Consignee.objects.all(),
        'vehicles': Vehicle.objects.all(),
        'drivers': Driver.objects.all(),
        'bilty_no': get_next_bilty_no()
    })


# --------------------------------------------------
# EDIT BILTY
# --------------------------------------------------
@login_required(login_url='login')
def edit_bilty(request, id):
    bilty = get_object_or_404(Bilty, id=id)

    if request.method == 'POST':
        bilty.date = request.POST.get('date')
        bilty.consignor_id = request.POST.get('consignor')
        bilty.consignee_id = request.POST.get('consignee')
        bilty.vehicle_id = request.POST.get('vehicle')
        bilty.driver_id = request.POST.get('driver')
        bilty.goods = request.POST.get('goods')
        bilty.weight = request.POST.get('weight')
        bilty.freight = request.POST.get('freight')
        bilty.save()
        return redirect('bilty_list')

    return render(request, 'bilty/edit_bilty.html', {
        'bilty': bilty,
        'consignors': Consignor.objects.all(),
        'consignees': Consignee.objects.all(),
        'vehicles': Vehicle.objects.all(),
        'drivers': Driver.objects.all(),
    })


# --------------------------------------------------
# DELETE BILTY
# --------------------------------------------------
@login_required(login_url='login')
def delete_bilty(request, id):
    bilty = get_object_or_404(Bilty, id=id)
    bilty.delete()
    return redirect('bilty_list')


# --------------------------------------------------
# PRINT BILTY PDF (ADVANCED)
# --------------------------------------------------
@login_required(login_url='login')
def print_bilty_pdf(request, id):
    bilty = get_object_or_404(Bilty, id=id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Bilty_{bilty.bilty_no}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # PAGE BORDER
    p.rect(15, 15, width - 30, height - 30)

    # COMPANY HEADER
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 40, "ABC TRANSPORT COMPANY")

    p.setFont("Helvetica", 10)
    p.drawCentredString(width / 2, height - 60, "Main Road, Kanpur, Uttar Pradesh")
    p.drawCentredString(
        width / 2, height - 75,
        "GSTIN : 09ABCDE1234F1Z5  |  Mob : 9876543210"
    )

    # LR / DATE / VEHICLE / DRIVER BOX
    p.rect(30, height - 155, width - 60, 65)

    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, height - 120, f"LR No : {bilty.bilty_no}")
    p.drawRightString(width - 40, height - 120, f"Date : {bilty.date}")

    vehicle_text = bilty.vehicle.vehicle_no if bilty.vehicle else "-"
    driver_text = bilty.driver.name if bilty.driver else "-"

    p.setFont("Helvetica", 10)
    p.drawString(40, height - 145, f"Vehicle No : {vehicle_text}")
    p.drawRightString(width - 40, height - 145, f"Driver Name : {driver_text}")

    # CONSIGNOR / CONSIGNEE
    p.rect(30, height - 285, width - 60, 120)

    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, height - 180, "Consignor")
    p.drawString(width / 2 + 10, height - 180, "Consignee")

    p.setFont("Helvetica", 10)
    p.drawString(40, height - 200, f"Name : {bilty.consignor}")
    p.drawString(40, height - 220, "Address : _______________________")

    p.drawString(width / 2 + 10, height - 200, f"Name : {bilty.consignee}")
    p.drawString(width / 2 + 10, height - 220, "Address : _______________________")

    # GOODS TABLE
    table_y = height - 360
    p.rect(30, table_y, width - 60, 25)

    p.setFont("Helvetica-Bold", 10)
    p.drawString(40, table_y + 8, "Goods Description")
    p.drawString(width / 2 - 20, table_y + 8, "Weight")
    p.drawString(width - 120, table_y + 8, "Freight")

    p.rect(30, table_y - 25, width - 60, 25)

    p.setFont("Helvetica", 10)
    p.drawString(40, table_y - 17, bilty.goods)
    p.drawString(width / 2 - 20, table_y - 17, str(bilty.weight))
    p.drawString(width - 120, table_y - 17, str(bilty.freight))

    # FOOTER
    p.line(40, 120, 200, 120)
    p.drawString(80, 105, "Sender Signature")

    p.line(width - 200, 120, width - 40, 120)
    p.drawString(width - 170, 105, "Receiver Signature")

    p.setFont("Helvetica-Oblique", 9)
    p.drawCentredString(
        width / 2, 70,
        "Goods carried at owner's risk. Subject to jurisdiction only."
    )

    p.showPage()
    p.save()

    return response
