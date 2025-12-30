"""
URL configuration for Bike project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from users import views

app_name = "users"

urlpatterns = [
    # LANDING PAGES
    path("", views.HomePage.as_view(), name="homepage"),
    path("landingpage/", views.landingpage, name="landingpage"),
    path("about/", views.About.as_view(), name="about"),
    path("contact/", views.Contact.as_view(), name="contact"),

    # AUTHENTICATION
    path("register/", views.Register.as_view(), name="registerpage"),
    path("login/", views.Login.as_view(), name="loginpage"),
    path("logout/", views.Logout.as_view(), name="logoutpage"),

    # FORM PAGES
    path("bikeform/", views.BikeFormView.as_view(), name="bikeform"), #Bike Details Form
    path("editbikedetails/<int:i>", views.EditBikeDetails.as_view(), name="editbikedetails"),
    path("updatefueldetails/<int:i>", views.UpdateFuelDetails.as_view(), name="updatefueldetails"),

    # USER PAGES
    path("mybike/",views.MyBike.as_view(),name="mybike"),
    path("serviceprediction/<int:i>", views.ServicePrediction.as_view(), name="serviceprediction"),
    path("resetservice/<int:i>/", views.ResetService, name="resetservice"),
]
