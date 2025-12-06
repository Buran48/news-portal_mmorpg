from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.send_code, name='send_code'),
    path('enter-code/', views.enter_code, name='enter_code'),
    path('create/', views.create_ad, name='create_ad'),
    path('ad/<int:ad_id>/response/', views.create_response, name='create_response'),
    path('my-comments/', views.my_responses, name='my_responses'),
    path('accept-comment/<int:response_id>/', views.accept_response, name='accept_response'),
    path('delete-comment/<int:response_id>/', views.delete_response, name='delete_response'),
    path('edit/<int:ad_id>/', views.edit_ad, name='edit_ad'),
    path('logout/', views.logout_view, name='logout'),
    path('newsletter/', views.send_newsletter_view, name='newsletter'),
]