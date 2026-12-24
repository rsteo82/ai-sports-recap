from django.urls import path
from recap.views import recap

urlpatterns = [path("api/recap/", recap)]
