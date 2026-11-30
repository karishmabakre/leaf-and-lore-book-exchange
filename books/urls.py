
from django.urls import path
from . import views

urlpatterns = [

    # Book catalog
    path('', views.catalog, name='catalog'),

    # Book CRUD
    path('book/add/', views.book_create, name='book_create'),
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path('book/<int:pk>/edit/', views.book_update, name='book_update'),
    path('book/<int:pk>/delete/', views.book_delete, name='book_delete'),

    # Borrowing inquiries
    path(
        'book/<int:pk>/inquiry/',
        views.borrow_inquiry,
        name='borrow_inquiry'
    ),

    path(
        'my-inquiries/',
        views.my_inquiries,
        name='my_inquiries'
    ),

    path(
        'received-inquiries/',
        views.received_inquiries,
        name='received_inquiries'
    ),

    path(
        'inquiry/<int:pk>/update/',
        views.update_inquiry_status,
        name='update_inquiry_status'
    ),

    # User account
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
]
