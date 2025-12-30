from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect,HttpResponse
from django.views import View

# HOME PAGE
class HomePage(View):
    def get(self,request):
        return render(request,'home.html')

#ABOUT
class About(View):
    def get(self,request):
        return render(request,'about.html')

# CONTACT
class Contact(View):
    def get(self,request):
        return render(request,'contact.html')

# ------------------------------------- AUTHENTICATION ----------------------------------------
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages

# REGISTER
class Register(View):
    def get(self,request):
        form_instance = UserCreationForm()
        context = {'register_form':form_instance}
        return render(request,'register.html',context)

    def post(self,request):
        form_instance = UserCreationForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            messages.success(request,'Registration Successful.You can now login')
            return redirect('users:loginpage')
        else:
            messages.error(request,'Registration Failed.Please Try Again')
            return render(request,'register.html',{'register_form':form_instance})

# LOGIN
class Login(View):
    def get(self,request):
        form_instance = AuthenticationForm()
        context = {'login_form':form_instance}
        return render(request,'login.html',context)

    def post(self,request):
        form_instance = AuthenticationForm(request.POST,data=request.POST)
        if form_instance.is_valid():
            username = form_instance.cleaned_data['username']
            password = form_instance.cleaned_data['password']
            user = authenticate(username=username,password=password)
            if user:
                login(request, user)
                return redirect('users:landingpage')
            else:
                messages.error(request,'Login Unsuccessful.Try Again')
                return redirect('users:loginpage')

        return render(request,'login.html',{"login_form":form_instance})

# LOGOUT
class Logout(View):
    def get(self,request):
        logout(request)
        return redirect('users:loginpage')


#  --------------DECORATOR(for restricting the access to pages without login)-----------------
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required(login_url='/login/')
def landingpage(request):
    username = request.user
    bike = BikeInfo.objects.filter(user=request.user).first()
    context = {'username':username,'bike':bike,}
    return render(request, 'landingpage.html',context)


# ----------------------------------- FORMS --------------------------------------------------
# BIKE DETAILS FORM
from users.forms import BikeForm
class BikeFormView(View):
    def get(self,request):
        form_instance = BikeForm()
        context = {'form':form_instance}
        return render(request,'bikeform.html',context)

    def post(self,request):
        if BikeInfo.objects.filter(user=request.user).exists():
            return HttpResponse("You already uploaded a bike. Only one allowed.")

        form_instance = BikeForm(request.POST,request.FILES)
        if form_instance.is_valid():
            bike = form_instance.save(commit=False)
            bike.user = request.user
            bike.save()
            return redirect('users:landingpage')
        else:
            return render(request,'bikeform.html',{'form':form_instance})

# BIKE DETAILS FORM EDIT
class EditBikeDetails(View):
    def get(self,request,i):
        bike = BikeInfo.objects.get(id=i)
        form_instance = BikeForm(instance=bike)
        context = {'editform':form_instance}
        return render(request,'editbikedetails.html',context)

    def post(self,request,i):
        bike = BikeInfo.objects.get(id=i)
        form_instance = BikeForm(request.POST,request.FILES, instance=bike)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('users:mybike')
        else:
            context = {'editform':form_instance}
            return render(request,'editbikedetails.html',context)

# BIKE DETAILS FORM UPDATE
class UpdateFuelDetails(View):
    def get(self,request,i):
        bike = BikeInfo.objects.get(id=i)
        form_instance = BikeForm(instance=bike)
        context = {'editform':form_instance}
        return render(request,'editbikedetails.html',context)

    def post(self,request,i):
        bike = BikeInfo.objects.get(id=i)
        form_instance = BikeForm(request.POST,request.FILES,instance=bike)
        if form_instance.is_valid():
            form_instance.save()
            print(form_instance.errors)
            return redirect('users:mybike')
        else:
            return HttpResponse('Operation Unsuccessful ! Try again')


# VIEW BIKE DETAILS
from .models import BikeInfo
class MyBike(View):
    def get(self,request):
        bikes = BikeInfo.objects.filter(user=request.user).first()
        return render(request,'mybike.html',{'bikes':bikes})

# ------------------------------- PREDICTION SECTION -----------------------------------------

from datetime import timedelta, date
from users.models import FuelLog

class ServicePrediction(View):
    def get(self,request,i):
        try:
            bike = BikeInfo.objects.get(id=i, user=request.user)
        except BikeInfo.DoesNotExist:
            return HttpResponse("Bike Details Not Found")

        # BASIC PREDICTION
        next_service_km = bike.last_service_km + bike.service_interval_km
        kms_left = next_service_km - bike.current_km

        # PREDICT NEXT DATE BASED ON INTERVALS
        next_service_date = None
        if bike.last_service_date:
            next_service_date = bike.last_service_date + timedelta(days=bike.service_interval_days)

        # ADVANCED PREDICTION USING FUEL LOGS
        predicted_service_date = None

        fuel_logs = FuelLog.objects.filter(bike=bike).order_by('date')

        if fuel_logs.count() >= 2:
            first = fuel_logs.first()
            last = fuel_logs.last()

            days = (last.date - first.date).days
            distance = last.odo - first.odo

            if days > 0 and distance > 0:
                avg_daily_km = distance / days

                days_left = kms_left / avg_daily_km if avg_daily_km > 0 else None

                if days_left:
                    predicted_service_date = date.today() + timedelta(days=days_left)

        context = {
            'bike': bike,
            'next_service_km': next_service_km,
            'kms_left': kms_left,
            'next_service_date': next_service_date,
            'predicted_service_date': predicted_service_date
        }

        return render(request,'serviceprediction.html',context)


# REST SERVICE
from datetime import date
@login_required(login_url="/login/")
def ResetService(request, i):
    try:
        bike = BikeInfo.objects.get(id=i, user=request.user)
    except BikeInfo.DoesNotExist:
        return redirect("users:landingpage")

    # RESETS VALUES AFTER SERVICE
    bike.last_service_km = bike.current_km
    bike.last_service_date = date.today()
    bike.save()

    return redirect("users:serviceprediction", i=bike.id)


# ------------------------------- AUTOMATED EMAIL ALERT -----------------------------------------

from django.core.management.base import BaseCommand
from users.utils import send_service_reminder_emails

class Command(BaseCommand):
    help = "Send service reminder emails"

    def handle(self, *args, **kwargs):
        send_service_reminder_emails()
        self.stdout.write("Service reminder emails sent")



