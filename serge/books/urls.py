from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    path('', views.BookstoreView.as_view(), name='bookstore'),

    # Access link system
    path('access/', views.RequestAccessView.as_view(), name='request_access'),
    path('access/<uuid:token>/', views.BookAccessView.as_view(), name='book_access'),
    path('download/<uuid:token>/', views.BookDownloadView.as_view(), name='book_download'),

    # Checkout / payment
    path('checkout/return/', views.CheckoutReturnView.as_view(), name='checkout_return'),
    path('<slug:slug>/checkout/', views.CheckoutView.as_view(), name='checkout'),

    # Must come last (catch-all slug)
    path('<slug:slug>/', views.BookDetailView.as_view(), name='book_detail'),
]
